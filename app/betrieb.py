"""Statuskarte der Einstellungen (1.7.65, wie im VR-Navigator und im Pokédex): Zustand auf einen Blick, ohne Netz.

- `ansicht`: Gesamtstatus (ok, Hinweis, Problem mit Gründen), Größe der Daten, freier Platz, Arbeitsspeicher, letzte Sicherung,
  letzter Wiederherstellungstest und die Ergebnisse des Leistungstests.
- `messen`: Leistungstest nur auf Klick, nie während eines Abgleichs: fragt den laufenden Dienst über 127.0.0.1 mit deinen
  Daten, ohne Netz nach außen und ohne deine Dateien zu ändern. Die letzten Ergebnisse stehen mit Version in leistung.json.
"""
import http.client
import os
import resource
import shutil
import statistics
import threading
import time
from datetime import datetime, timedelta, timezone

from . import bilder, sicherung, sources, store, sync, zugang

DATEI = "leistung.json"
BEHALTEN = 10
WIEDERHOLUNGEN = 3
ZEITLIMIT_S = 120
PLATZ_LEER_MB = 1024        # darunter ein Problem; bis 1.7.90 500, so bleibt noch Zeit, bevor etwas ausfällt
SICHERUNG_ALT_H = 72
PRUEFUNG_ALT_TAGE = 45
WEGE = (("Alle Daten der Oberfläche", "GET", "/api/state"), ("Kaufplan und Körbe", "POST", "/api/plaene"),
        ("Sammlung für den VR-Navigator", "GET", "/api/sammlung"))
_lauf = {"running": False}
_lock = threading.Lock()


def _alter(iso, at):
    try:
        return at - datetime.fromisoformat(iso)
    except (TypeError, ValueError):
        return None


def _speicher_mb():
    """Arbeitsspeicher des Dienstes jetzt (Linux), sonst None."""
    try:
        with open("/proc/self/status", encoding="ascii") as f:
            return next((round(int(z.split()[1]) / 1024, 1) for z in f if z.startswith("VmRSS:")), None)
    except (OSError, ValueError):
        return None


def daten_bytes():
    summe = 0
    for root, _, files in os.walk(store.DATA_DIR):
        for f in files:
            try:
                summe += os.path.getsize(os.path.join(root, f))
            except OSError:
                pass
    return summe


def gesamt(v, st, data, at):
    """(Stufe, Probleme, Hinweise). Stufe „ok“, „hinweis“ oder „problem“. v["arten"]: je Problem seine Art (melden.STOERUNGEN)."""
    schlecht, hinweise, arten = [], [], []

    def problem(art, text):
        schlecht.append(text)
        arten.append(art)
    if not v["data_ok"]:
        problem("speicher", "Datenordner nicht beschreibbar")
    frei = v["disk"].get("free_mb")
    if frei is not None and frei < bilder.PLATZ_KNAPP_MB:
        text = f"nur noch {frei} MB frei, neue Bilder warten"
        problem("speicher", text) if frei < PLATZ_LEER_MB else hinweise.append(text)
    if v["has_data"]:
        alter, test = _alter(v["backup"]["last"].get("at"), at), v["backup"]["check"]
        if alter is None:
            hinweise.append("noch keine Sicherung")          # frisch gestartet; die erste kommt nach wenigen Sekunden
        elif alter > timedelta(hours=SICHERUNG_ALT_H):
            problem("sicherung", "letzte Sicherung älter als drei Tage")
        if test and not test.get("ok"):
            problem("sicherung", "Wiederherstellungstest fehlgeschlagen")
        elif test and (_alter(test.get("at"), at) or timedelta()) > timedelta(days=PRUEFUNG_ALT_TAGE):
            hinweise.append(f"Wiederherstellungstest älter als {PRUEFUNG_ALT_TAGE} Tage")
    if st.get("ok") is False and not st.get("running"):
        problem("abgleich", "letzter Abgleich fehlgeschlagen")
    bis = sync.fallback_state(data) if v["has_data"] else None
    if bis:
        hinweise.append("DekuDeals ruht nach einer Sperre" if bis.get("until") else "DekuDeals gerade nicht lesbar")
    quellen = [label for k, label, _ in sync.SOURCE_LINES if ((data.get("sources") or {}).get(k) or {}).get("ok") is False]
    if quellen:
        hinweise.append("Problem bei " + ", ".join(quellen))
    v["arten"] = arten
    return "problem" if schlecht else "hinweis" if hinweise else "ok", schlecht, hinweise


def ansicht(at=None):
    at = at or datetime.now(timezone.utc)
    data, sich = store.load_data(), sicherung.stand()
    try:
        du = shutil.disk_usage(store.DATA_DIR)
        platz = {"free_mb": du.free >> 20, "total_mb": du.total >> 20}
    except OSError:
        platz = {}
    jetzt = _speicher_mb()
    v = {"version": sources.VERSION, "data_ok": os.path.isdir(store.DATA_DIR) and os.access(store.DATA_DIR, os.W_OK),
         "has_data": bool(data.get("last_sync")), "disk": platz, "data_bytes": daten_bytes(),
         "memory": {"rss_mb": jetzt, "peak_mb": max(jetzt or 0, round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1))},
         "backup": {"last": sich.get("last") or {}, "check": sich.get("check") or {}, "files": sicherung.dateien()},
         "leistung": {"running": _lauf["running"], "results": ergebnisse()}}
    v["level"], v["problems"], v["hints"] = gesamt(v, sync.status, data, at)
    return v


def ergebnisse():
    """Die gespeicherten Ergebnisse, das jüngste zuerst."""
    return [r for r in store.load_json(DATEI, []) if isinstance(r, dict)]


def _abruf(port, art, weg):
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=ZEITLIMIT_S)
    try:
        t = time.perf_counter()
        kopf = {"Accept-Encoding": "gzip", **zugang.intern_kopf()}
        if art == "POST":
            c.request("POST", weg, body=b"{}", headers={"Content-Type": "application/json", **kopf})
        else:
            c.request("GET", weg, headers=kopf)
        r = c.getresponse()
        n = len(r.read())
        return round((time.perf_counter() - t) * 1000), r.status, n
    finally:
        c.close()


def messen(port):
    """Einmal messen (je Weg die erste Antwort und der Median weiterer) und das Ergebnis ablegen."""
    wege = []
    for name, art, weg in WEGE:
        try:
            erste, code, n = _abruf(port, art, weg)
            weitere = [_abruf(port, art, weg)[0] for _ in range(WIEDERHOLUNGEN)]
            wege.append({"name": name, "status": code, "erste_ms": erste, "ms": round(statistics.median(weitere)), "bytes": n})
        except (OSError, http.client.HTTPException) as e:
            wege.append({"name": name, "status": 0, "fehler": f"{type(e).__name__}: {e}"[:120]})
    res = {"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "version": sources.VERSION, "wege": wege, "rss_mb": _speicher_mb()}
    with store.lock:
        store.save_json(DATEI, ([res] + ergebnisse())[:BEHALTEN])
    return res


def starten(port):
    """Leistungstest im Hintergrund. ValueError, wenn ein Abgleich oder schon ein Test läuft."""
    if sync.status["running"]:
        raise ValueError("Während eines Abgleichs nicht; der Test mäße sonst den Abgleich mit")
    with _lock:
        if _lauf["running"]:
            raise ValueError("Der Leistungstest läuft schon")
        _lauf["running"] = True

    def lauf():
        try:
            messen(port)
        finally:
            _lauf["running"] = False
    threading.Thread(target=lauf, daemon=True).start()
