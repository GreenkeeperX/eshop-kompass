"""Sicherungen im Datenordner (1.7.65), ohne Netz.

- `inhalt`: was die Sicherung zum Herunterladen enthält (Einstellungen, Ansicht mit Körben und Zielpreisen, Kaufprotokoll,
  Preisaufzeichnung, gelesene eShop-Käufe). Schlüssel und freigeschaltete Geräte gehören nicht hinein.
- `machen`: dasselbe gepackt unter sicherungen/ im Datenordner, einmal am Tag von selbst (`taeglich`, gerufen vom Zeitplan)
  und vor jedem Einlesen. Es bleiben die neuesten BEHALTEN Dateien.
- `einlesen`: eine Sicherung übernehmen, nur bekannte Felder; was fehlt, bleibt wie es ist.
- `pruefen`: Wiederherstellungstest, einmal im Monat von selbst: die jüngste Sicherung in einem temporären Datenordner
  einlesen, vergleichen und damit rechnen. Er läuft in einem eigenen Prozess; die echten Dateien bleiben unberührt.

Der Stand (letzte Sicherung, letzter Test) steht in sicherung.json.
"""
import gzip
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
from datetime import datetime, timedelta, timezone

from . import countries, sources, store

ORDNER = "sicherungen"
STAND = "sicherung.json"
BEHALTEN = 14               # neueste Dateien, die bleiben: bei täglicher Sicherung zwei Wochen
TAEGLICH_H = 20             # nächste Sicherung, wenn die letzte so lange her ist
PRUEFEN_TAGE = 30           # Wiederherstellungstest so oft; nach einem Fehlschlag nach einem Tag oder mit der nächsten Version
PRUEFEN_S = 300             # so lange darf er dauern
WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = re.compile(r"^eshop-kompass-(\d{8}-\d{6})-([a-z-]+)\.json\.gz$")
_lock = threading.RLock()


def _iso(t):
    return t.isoformat(timespec="seconds")


def ordner():
    return os.path.join(store.DATA_DIR, ORDNER)


def stand():
    return store.load_json(STAND, {})


def _merken(**neu):
    with store.lock:
        store.save_json(STAND, {**stand(), **neu})


def inhalt():
    with store.lock:
        return {"app": "eshop-kompass", "version": sources.VERSION, "settings": store.load_settings(), "ui": store.load_ui(),
                "purchases": store.load_purchases(), "history": store.load_history(), "eshop_history": store.load_eshop_history()}


def dateien():
    """Die Sicherungen im Ordner, neueste zuerst: [{file, at, why, bytes}]."""
    try:
        namen = os.listdir(ordner())
    except OSError:
        return []
    out = []
    for n in sorted(namen, reverse=True):
        m = NAME.match(n)
        if not m:
            continue
        try:
            groesse = os.path.getsize(os.path.join(ordner(), n))
        except OSError:
            continue
        at = datetime.strptime(m.group(1), "%Y%m%d-%H%M%S").replace(tzinfo=timezone.utc)
        out.append({"file": n, "at": _iso(at), "why": m.group(2), "bytes": groesse})
    return out


def lesen(name):
    """Inhalt einer Sicherung aus dem Ordner. Nur Namen aus `dateien`, kein Pfad."""
    if name not in [d["file"] for d in dateien()]:
        raise ValueError("Diese Sicherung gibt es nicht mehr")
    with gzip.open(os.path.join(ordner(), name), "rb") as f:
        return json.loads(f.read().decode("utf-8"))


def machen(why="taeglich", now=None):
    """Sicherung schreiben (erst .tmp, dann umbenennen) und die ältesten über BEHALTEN löschen."""
    with store.lock, _lock:
        roh = json.dumps(inhalt(), ensure_ascii=False, allow_nan=False).encode("utf-8")
        os.makedirs(ordner(), exist_ok=True)
        t = now or datetime.now(timezone.utc)
        name = f"eshop-kompass-{t.strftime('%Y%m%d-%H%M%S')}-{why}.json.gz"
        pfad = os.path.join(ordner(), name)
        with open(pfad + ".tmp", "wb") as f:
            f.write(gzip.compress(roh, compresslevel=6))
            f.flush()
            os.fsync(f.fileno())
        os.replace(pfad + ".tmp", pfad)
        for alt in dateien()[BEHALTEN:]:
            os.remove(os.path.join(ordner(), alt["file"]))
        info = {"file": name, "at": _iso(t), "why": why, "bytes": os.path.getsize(pfad)}
        _merken(last=info)
        return info


def _faellig(iso, abstand, now):
    try:
        return now - datetime.fromisoformat(iso) >= abstand
    except (TypeError, ValueError):
        return True


def taeglich(now=None):
    """Vom Zeitplan gerufen: sichern und prüfen, was fällig ist. Ohne Einstellungen (frische Installation) nichts."""
    now = now or datetime.now(timezone.utc)
    if not os.path.exists(os.path.join(store.DATA_DIR, "settings.json")):
        return
    st = stand()
    letzte = (st.get("last") or {}).get("at")
    if _faellig(letzte, timedelta(hours=TAEGLICH_H), now) or not dateien():
        machen(now=now)
    test = st.get("check") or {}
    behoben = bool(test) and not test.get("ok") and test.get("version") != sources.VERSION       # neue Version: gleich noch einmal
    if behoben or _faellig(test.get("at"), timedelta(days=PRUEFEN_TAGE if test.get("ok") else 1), now):
        pruefen(now=now)


def einlesen(body):
    """Eine Sicherung übernehmen: nur bekannte Felder, fehlende bleiben wie sie sind."""
    if isinstance(body.get("settings"), dict):
        store.save_settings(body["settings"])
        if isinstance(body["settings"].get("countries"), dict):
            store.restore_cards_checked(body["settings"]["countries"])
    if isinstance(body.get("ui"), dict):
        store.save_ui(body["ui"])
    if isinstance(body.get("purchases"), list) and not store.load_purchases():
        store.save_purchases([p for p in body["purchases"] if isinstance(p, dict)][-500:])
    if isinstance(body.get("history"), dict):
        store.merge_history(body["history"])
    eh = body.get("eshop_history")
    if isinstance(eh, dict) and isinstance(eh.get("entries"), list):
        store.merge_eshop_history([e for e in eh["entries"] if isinstance(e, dict) and e.get("key")], eh.get("at"), eh.get("seit") or 0)
        for k, v in (eh.get("picks") if isinstance(eh.get("picks"), dict) else {}).items():
            try:
                store.pick_eshop_history(str(k), str(v or ""))
            except ValueError:
                pass          # unbekannter Titel: diese Zuordnung fällt weg, der Rest kommt (0.99.2)


def _zahlen(s):
    return {"purchases": len(s.get("purchases") or []), "eshop_history": len((s.get("eshop_history") or {}).get("entries") or []),
            "history": sum(len(p) for t in (s.get("history") or {}).values() for p in t.values()),
            "targets": len((s.get("ui") or {}).get("targets") or {})}


def _anders(alt, neu):
    """Einstellungen, die nach dem Einlesen anders sind, je Land das Feld (1.7.69). Felder und Länder, die es im Programm nicht mehr
    gibt, zählen nicht: Eine alte Datei schleppt sie mit, benutzt werden sie nirgends."""
    out = [f"settings.{k}" for k in ("wishlist_url", "refresh_hours") if alt.get(k) != neu.get(k)]
    vorgabe, laender = countries.default_country_settings(), alt.get("countries") or {}
    return out + [f"settings.countries.{c}.{k}" for c, felder in vorgabe.items() for k in felder
                  if k in (laender.get(c) or {}) and laender[c][k] != neu["countries"][c].get(k)]


def _probe(pfad):
    """Der Test selbst, im eigenen Prozess mit temporärem DATA_DIR: einlesen, vergleichen, rechnen."""
    from . import planner
    with gzip.open(pfad, "rb") as f:
        alt = json.loads(f.read().decode("utf-8"))
    einlesen(alt)
    neu = inhalt()
    a, b = _zahlen(alt), _zahlen(neu)
    anders = [k for k in a if a[k] != b[k]] + _anders(alt["settings"], neu["settings"])
    if anders:
        raise ValueError("nach dem Einlesen anders: " + ", ".join(anders))
    planner.purchase_plan(store.load_data(), neu["settings"], neu["ui"]["targets"], bought=neu["purchases"])
    return b


def pruefen(now=None):
    """Wiederherstellungstest mit der jüngsten Sicherung; das Ergebnis steht in sicherung.json."""
    da = dateien()
    if not da:
        return None
    res = {"at": _iso(now or datetime.now(timezone.utc)), "file": da[0]["file"], "ok": False, "version": sources.VERSION}
    try:
        with tempfile.TemporaryDirectory(dir=store.DATA_DIR, prefix=".pruefung-") as tmp:
            env = {k: v for k, v in os.environ.items() if k in ("PATH", "LANG", "LC_ALL", "PYTHONPATH", "TZ")}
            p = subprocess.run([sys.executable, "-m", "app.sicherung", os.path.join(ordner(), da[0]["file"])], cwd=WURZEL,
                               env={**env, "DATA_DIR": tmp, "PYTHONDONTWRITEBYTECODE": "1"}, capture_output=True, text=True, timeout=PRUEFEN_S)
        if p.returncode:
            raise RuntimeError((p.stderr.strip().splitlines() or ["ohne Ausgabe"])[-1])
        res.update(ok=True, **json.loads(p.stdout.strip().splitlines()[-1]))
    except (OSError, ValueError, RuntimeError, IndexError, subprocess.TimeoutExpired) as e:
        res["error"] = str(e)[:200]
        print(f"Wiederherstellungstest fehlgeschlagen: {res['error']}", file=sys.stderr, flush=True)
    _merken(check=res)
    return res


if __name__ == "__main__":
    print(json.dumps(_probe(sys.argv[1])))
