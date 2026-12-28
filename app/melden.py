"""Benachrichtigungen über einen eigenen ntfy-Server (1.7.89, Entscheidung 28.12.2026), aus, bis du sie einschaltest. Versand: app/ntfy.py.

- Neue Angebote: Wishlist-Titel, noch nicht gekauft, die seit der letzten Runde dazukamen, alle in einer Nachricht. Es gilt das
  Urteil der Wishlist. Dasselbe Angebot kommt erst wieder, wenn es um SENKUNG günstiger wird, den Zielpreis
  erreicht oder zwischendurch vorbei war. Was beim Einschalten schon läuft, gilt als bekannt.
- Störungen: die Probleme der Statuskarte (app/betrieb.py) und Nintendo-Preise oder DekuDeals ohne Erfolg seit QUELLE_ALT, einmal
  je Störung.
- Jede Art der Meldung hat ihren Haken (ab 1.7.90, wie im VR-Navigator): ANGEBOTE und STOERUNGEN.
- Was nicht ankommt, gilt nicht als gemeldet und geht in einer späteren Runde wieder hinaus.

Alles steht in melden.json, nicht in den Einstellungen: Das Token gehört weder in die Sicherung noch an den Browser."""
import re
import threading
import time
import traceback
from datetime import datetime, timedelta, timezone

from . import betrieb, ntfy, planner, sources, store, sync

DATEI = "melden.json"
RUNDE = 1800                          # Sekunden zwischen zwei Runden
NACHT = (22, 8)                       # Uhrzeiten, dazwischen bleibt es still
ZEILEN = 10                           # so viele Angebote nennt eine Nachricht einzeln
SENKUNG = 0.05                        # um diesen Anteil günstiger: dasselbe Angebot noch einmal melden
VERGESSEN = timedelta(hours=48)       # so lange muss ein Angebot oder eine Störung weg sein, um wieder als neu zu gelten
QUELLE_ALT = timedelta(hours=48)      # DekuDeals ruht nach einer Sperre von selbst 24 Stunden
QUELLEN = (("prices", "Nintendo-Preise"), ("deku", "DekuDeals"))
ANGEBOTE = ("ziel", "kauf", "gut")    # Zielpreis erreicht (auch ohne Rabatt), Rabatt mit Urteil „kaufen“, Rabatt mit Urteil „gut“
STOERUNGEN = ("abgleich", "quelle", "speicher", "sicherung")
SCHALTER = {"an": False, **dict.fromkeys(ANGEBOTE + STOERUNGEN, True), "gut": False, "inhalt": True, "nacht": True}
URTEIL = {"buy": "kauf", "good": "gut"}
TEXTE = ("server", "kanal", "token", "adresse")
_lock = threading.Lock()              # eine Runde oder Änderung zur Zeit
_takt = {"next": 0.0}
_nur_hier = {}                        # was sich nicht speichern ließ: Bei voller Platte käme dieselbe Meldung sonst jede Runde wieder


def _lesen():
    d = store.load_json(DATEI, {})
    d = d if isinstance(d, dict) else {}
    if d.get("angebote") in ("kauf", "gut", "ziel", "aus"):         # Auswahl aus 1.7.89 statt der Haken
        w = d["angebote"]
        d = {"ziel": w != "aus", "kauf": w in ("kauf", "gut"), "gut": w == "gut", **dict.fromkeys(STOERUNGEN, d.get("stoerung")), **d}
    d = {**d, **_nur_hier}
    s = {k: d[k] if isinstance(d.get(k), bool) else v for k, v in SCHALTER.items()}
    s.update({k: d[k] if isinstance(d.get(k), str) else "" for k in (*TEXTE, "stand")})
    s.update({k: d[k] if isinstance(d.get(k), dict) else {} for k in ("gemeldet", "probleme", "letzte")})
    return s


def _merken(s, **neu):
    s.update(neu)
    store.save_json(DATEI, s)
    _nur_hier.clear()


def _merken_stand(s, **neu):
    """Stand der Meldungen: Er gilt auch, wenn der Datenordner gerade nicht beschreibbar ist."""
    try:
        _merken(s, **neu)
    except OSError as e:
        _nur_hier.update(neu)
        print(f"Benachrichtigung: Stand nicht gespeichert ({type(e).__name__})", flush=True)


def zeigen():
    """Für die Einstellungen; das Token verlässt den Server nicht mehr."""
    s = _lesen()
    return {**{k: s[k] for k in (*SCHALTER, "server", "kanal", "adresse", "letzte")}, "token": bool(s["token"])}


def einstellen(body):
    """Schalter (SCHALTER), server, kanal, token (leer: bleibt), token_weg, adresse (dieses Tools, zum Antippen)."""
    with _lock:
        s, neu = _lesen(), {}
        for k in SCHALTER:
            if k in body:
                if not isinstance(body[k], bool):
                    raise ValueError(f"{k}: ja oder nein")
                neu[k] = body[k]
        for k, lesen in (("server", ntfy.adresse), ("kanal", ntfy.kanal), ("adresse", ntfy.adresse)):
            if k in body:
                neu[k] = lesen(body[k]) if str(body[k] or "").strip() else ""
        if body.get("token"):
            neu["token"] = ntfy.token(body["token"])
        elif body.get("token_weg") is True:
            neu["token"] = ""
        elif s["token"] and neu.get("server", s["server"]) != s["server"]:
            # Sonst ließe sich das gespeicherte Token mit einer fremden Adresse abgreifen
            raise ValueError("Neue Adresse von ntfy: bitte auch das Token neu eintragen")
        ziel = {**s, **neu}
        if ziel["an"] and not (ziel["server"] and ziel["kanal"]):
            raise ValueError("Zum Einschalten fehlen Server oder Kanal")
        if ziel["an"] and not any(ziel[k] for k in ANGEBOTE + STOERUNGEN):
            raise ValueError("Nichts zum Melden ausgewählt")
        if ziel["an"] and (not s["an"] or any(ziel[k] and not s[k] for k in ANGEBOTE)):
            neu.update(stand="", gemeldet={})             # was jetzt läuft, gilt als bekannt
        if ziel["an"] and not s["an"]:
            neu["probleme"] = {}
        _merken(s, **neu)
        _takt["next"] = 0.0
    return zeigen()


def _senden(s, titel, text, **mehr):
    """Schickt und merkt sich das Ergebnis für die Einstellungen."""
    fehler = None
    try:
        ntfy.senden(s["server"], s["kanal"], s["token"], titel, text, klick=s["adresse"] and s["adresse"] + "/",
                    kennung=f"eshop-kompass/{sources.VERSION}", **mehr)
    except ntfy.Fehler as e:
        fehler = str(e)
    _merken_stand(s, letzte={"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "titel": titel, "fehler": fehler})
    if fehler:
        raise ntfy.Fehler(fehler)


def test():
    with _lock:
        s = _lesen()
        if not (s["server"] and s["kanal"]):
            raise ValueError("Erst Server und Kanal eintragen")
        try:
            _senden(s, "eShop-Kompass: Test", "Die Benachrichtigungen kommen an.", zeichen=("white_check_mark",))
        except ntfy.Fehler as e:
            raise ValueError(str(e)) from None
    return zeigen()


# ------------------------------------------------------------------ Was gemeldet wird

def _frisch(zeit, at, frist):
    try:
        return at - datetime.fromisoformat(zeit) < frist
    except (TypeError, ValueError):
        return False


def _treffer(s, rows, done):
    """{Titel: {eur, ziel, text}} der Angebote, deren Art eingeschaltet ist."""
    out = {}
    for r in rows:
        b = next((b for b in (r["easy"], r["hard"]) if b and r["shown"] and b["code"] == r["shown"]["code"]), None)
        if not b or r["slug"] in done or r["owned"]:
            continue
        ziel = s["ziel"] and r["target"] is not None and b["eur"] <= r["target"] + 0.005
        if ziel or b["sale"] and s.get(URTEIL.get(r["verdict"])):
            out[r["slug"]] = {"eur": b["eur"], "ziel": ziel,
                              "text": f"{r['title'][:80]}: {'ca. ' if b.get('est') else ''}{planner._eur(b['eur'])}, {r['reason']}"}
    return out


def _angebote(s, at):
    data = store.load_data()
    stand = data.get("last_sync") or ""
    if not any(s[k] for k in ANGEBOTE) or not stand or stand == s["stand"]:
        return                                            # neue Preise gibt es nur mit einem Abgleich
    rows = planner.radar(data, store.load_settings(), store.load_ui()["targets"])
    done = {x for p in store.load_purchases() for x in p.get("slugs", [])}
    da, alt, jetzt = _treffer(s, rows, done), s["gemeldet"], at.isoformat(timespec="seconds")
    rabatt = {r["slug"] for r in rows if r["shown"] and r["shown"]["sale"]}
    bleibt = {k: dict(v, zuletzt=jetzt) if k in da or k in rabatt else v for k, v in alt.items()
              if k in da or k in rabatt or _frisch(v.get("zuletzt"), at, VERGESSEN)}
    neu = [k for k, v in da.items() if k not in bleibt or v["eur"] <= bleibt[k]["eur"] * (1 - SENKUNG) or v["ziel"] and not bleibt[k]["ziel"]]
    if neu and s["stand"]:
        n, ziel = len(neu), any(da[k]["ziel"] for k in neu)
        neu.sort(key=lambda k: not da[k]["ziel"])         # Zielpreise zuerst, sonst in der Reihenfolge der Wishlist
        zeilen = [da[k]["text"] for k in neu[:ZEILEN]] + ([f"und {n - ZEILEN} weitere"] if n > ZEILEN else [])
        titel = "1 neues Angebot" if n == 1 else f"{n} neue Angebote"
        _senden(s, f"eShop-Kompass: {titel}", "\n".join(zeilen) if s["inhalt"] else f"{titel} auf deiner Wishlist.",
                prio=4 if ziel else 3, zeichen=("video_game",))
    for k in neu:
        bleibt[k] = {"eur": da[k]["eur"], "ziel": da[k]["ziel"], "zuletzt": jetzt}
    _merken_stand(s, stand=stand, gemeldet=bleibt)


def _probleme(s, at):
    """Texte der eingeschalteten Arten, None während eines Abgleichs."""
    if sync.status["running"]:
        return None                                       # währenddessen gilt der letzte Fehlschlag nicht
    v = betrieb.ansicht(at)
    out, quellen = [p for art, p in zip(v["arten"], v["problems"]) if s[art]], store.load_data().get("sources") or {}
    for k, name in QUELLEN if s["quelle"] else ():
        q = quellen.get(k) or {}
        if q.get("ok") is False and q.get("ok_at") and not _frisch(q["ok_at"], at, QUELLE_ALT):
            out.append(f"{name}: seit über zwei Tagen kein Abruf gelungen")
    return out


def _stoerung(s, at):
    probleme = _probleme(s, at)
    if probleme is None:
        return
    da = {re.sub(r"\d+", "#", p): p for p in probleme}    # „noch 180 MB frei“ und „noch 170 MB frei“ sind dieselbe Störung
    neu = [p for k, p in da.items() if k not in s["probleme"] or not _frisch(s["probleme"][k], at, VERGESSEN)]
    if neu:
        _senden(s, "eShop-Kompass: Störung", "\n".join(neu), prio=4, zeichen=("warning",))
    stand = {k: v for k, v in s["probleme"].items() if _frisch(v, at, VERGESSEN)}
    stand.update(dict.fromkeys(da, at.isoformat(timespec="seconds")))
    if stand != s["probleme"]:
        _merken_stand(s, probleme=stand)


def ortszeit(at):
    """Der Container läuft in UTC und kennt keine Zeitzonen; dann gilt deutsche Zeit nach der Regel der EU."""
    lokal = at.astimezone()
    if lokal.utcoffset():
        return lokal

    def wechsel(monat):                                   # letzter Sonntag, 1 Uhr UTC
        t = datetime(at.year, monat, 31, 1, tzinfo=timezone.utc)
        return t - timedelta(days=(t.weekday() + 1) % 7)
    return at.astimezone(timezone(timedelta(hours=2 if wechsel(3) <= at < wechsel(10) else 1)))


def still(s, at):
    return s["nacht"] and not NACHT[1] <= ortszeit(at).hour < NACHT[0]


def runde(at=None):
    """Alles melden, was ansteht. Nachts bleibt es liegen und kommt am Morgen zusammen."""
    at = at or datetime.now(timezone.utc)
    with _lock:
        s = _lesen()
        if not s["an"] or still(s, at):
            return
        for teil in (_stoerung, _angebote):
            try:
                teil(s, at)
            except ntfy.Fehler as e:                      # steht in den Einstellungen; die nächste Runde versucht es wieder
                print(f"Benachrichtigung: {e}", flush=True)
                return


def takt():
    """Gerufen vom Zeitplan (sync.scheduler), höchstens alle RUNDE Sekunden eine Runde. Ein Fehler hier hält den Zeitplan nicht auf."""
    if time.monotonic() < _takt["next"]:
        return
    _takt["next"] = time.monotonic() + RUNDE
    try:
        runde()
    except Exception:
        traceback.print_exc()
