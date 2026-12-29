"""Benachrichtigungen über einen eigenen ntfy-Server (1.7.89, Entscheidung 28.12.2026), aus, bis du sie einschaltest. Versand: app/ntfy.py.

Gemeldet wird nur, was du sonst verpassen würdest oder was sich nicht von selbst erledigt (Schwellen ab 1.7.91, Entscheidung 28.12.2026).

- Neue Angebote: Wishlist-Titel, noch nicht gekauft, die seit der letzten Runde dazukamen, alle in einer Nachricht. Es gilt das
  Urteil der Wishlist; Kleinkram (Einstellung deal_eur.mini) zählt nur mit erreichtem Zielpreis. Dasselbe Angebot kommt erst wieder, wenn es
  um SENKUNG und mindestens SENKUNG_EUR günstiger wird oder VERGESSEN lang weg war, ein Zielpreis erst, wenn der Preis so lange mehr als
  LUFT darüber lag; sonst meldete jede Schwankung der Kurse. Was beim Einschalten schon läuft, gilt als bekannt.
- Störungen: Sicherung und Speicher wie in der Statuskarte (app/betrieb.py). Ein einzelner Fehlschlag meldet sich nicht, sondern erst ABGLEICH_ALT
  ohne Abgleich oder eine Quelle, die trotz Abgleich so lange nichts liefert (QUELLEN). Jede einmal.
- Jede Art der Meldung hat ihren Haken (ab 1.7.90, wie im VR-Navigator): ANGEBOTE und STOERUNGEN.
- Was nicht ankommt, gilt nicht als gemeldet und geht in einer späteren Runde wieder hinaus.
- Adresse und Token von ntfy gelten für alle Tools, wenn der Ordner der gemeinsamen Geräteliste eingehängt ist (ab 1.7.92, Regeln in
  app/ntfy.py). Die Werte in melden.json sind dann die Kopie für den Fall, dass der Ordner fehlt. Mit `eigen` gelten nur sie.

Alles steht in melden.json, nicht in den Einstellungen: Das Token gehört weder in die Sicherung noch an den Browser."""
import re
import sys
import threading
import time
import traceback
from datetime import datetime, timedelta, timezone

from . import betrieb, ntfy, planner, sources, store, sync, zugang

DATEI = "melden.json"
RUNDE = 1800                          # Sekunden zwischen zwei Runden
START = 360                           # erste Runde erst nach Sicherung und erstem Abgleich (sync.BOOT_DELAY): Stand der Server länger, wäre beides sonst eine Störung
NACHT = (22, 8)                       # Uhrzeiten, dazwischen bleibt es still
ZEILEN = 10                           # so viele Angebote nennt eine Nachricht einzeln
SENKUNG, SENKUNG_EUR = 0.05, 0.5      # um diesen Anteil und Betrag günstiger: dasselbe Angebot noch einmal melden
LUFT = 0.03                           # so weit über dem Zielpreis gilt er noch als erreicht, wenn er schon gemeldet ist
VERGESSEN = timedelta(hours=48)       # so lange muss ein Angebot oder eine Störung weg sein, um wieder als neu zu gelten
ABGLEICH_ALT = timedelta(days=2)      # nach einem Fehlschlag versucht es der Zeitplan jede Stunde neu
# Ohne Erfolg trotz Abgleich, in Tagen. DekuDeals ruht nach einer Sperre von selbst einen Tag; Kurse ändern sich wenig
QUELLEN = (("Nintendo-Preise", 2), ("DekuDeals-Wishlist", 3), ("Wechselkurse", 7))
ANGEBOTE = ("ziel", "kauf", "gut")    # Zielpreis erreicht (auch ohne Rabatt), Rabatt mit Urteil „kaufen“, Rabatt mit Urteil „gut“
STOERUNGEN = ("abgleich", "quelle", "speicher", "sicherung")
SCHALTER = {"an": False, **dict.fromkeys(ANGEBOTE + STOERUNGEN, True), "gut": False, "inhalt": True, "nacht": True}
URTEIL = {"buy": "kauf", "good": "gut"}
TEXTE = ("server", "kanal", "token", "adresse")
_lock = threading.Lock()              # eine Runde oder Änderung zur Zeit
_takt = {"next": None}
_nur_hier = {}                        # was sich nicht speichern ließ: Bei voller Platte käme dieselbe Meldung sonst jede Runde wieder


def _ordner():
    """Der Ordner der gemeinsamen Geräteliste, "" ohne ihn."""
    return zugang._gem["ordner"]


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
    s["eigen"] = d["eigen"] if isinstance(d.get("eigen"), bool) else None         # None: noch nie mit dem gemeinsamen Ordner abgeglichen
    if s["eigen"] is False and _ordner():
        s.update(ntfy.zugang_lesen(_ordner()) or {})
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


def beim_start():
    """Den Zugang zu ntfy mit dem gemeinsamen Ordner abgleichen, nach `zugang.verbinden`. Beim ersten Mal: Fehlt er dort, kommt der eigene
    hinein; steht dort schon ein anderer, bleibt es beim eigenen, damit keine funktionierende Einrichtung umspringt."""
    with _lock:
        s = _lesen()
        if not _ordner() or s["eigen"]:
            return
        da, hier = ntfy.zugang_lesen(_ordner()), {k: s[k] for k in ("server", "token")}
        if da and s["eigen"] is None and hier["server"] and hier != da:
            return _merken_stand(s, eigen=True)
        if not da and hier["server"]:
            try:
                ntfy.zugang_schreiben(_ordner(), hier["server"], hier["token"])
            except (OSError, ValueError) as e:
                print(f"Zugang zu ntfy nicht in den gemeinsamen Ordner geschrieben ({e})", file=sys.stderr, flush=True)
                return
        _merken_stand(s, eigen=False, **(da or {}))


def zeigen():
    """Für die Einstellungen; das Token verlässt den Server nicht mehr."""
    s = _lesen()
    return {**{k: s[k] for k in (*SCHALTER, "server", "kanal", "adresse", "letzte")}, "token": bool(s["token"]), "eigen": bool(s["eigen"]), "gemeinsam": bool(_ordner())}


def einstellen(body, geraet=False):
    """Schalter (SCHALTER), server, kanal, token (leer: bleibt), token_weg, adresse (dieses Tools, zum Antippen), eigen (Adresse und Token
    nicht mit den anderen Tools teilen). geraet: Fragt ein freigeschaltetes Gerät? Nur das ändert den gemeinsamen Zugang, auch bei
    ausgeschaltetem Gast-Modus; sonst könnte jeder im Heimnetz die Nachrichten aller Tools umleiten."""
    with _lock:
        s, neu, ordner = _lesen(), {}, _ordner()
        eigen = body.get("eigen", bool(s["eigen"]))
        if not isinstance(eigen, bool):
            raise ValueError("eigen: ja oder nein")
        da = ntfy.zugang_lesen(ordner) if ordner and not eigen else None
        if da:
            if s["eigen"] is not False:                   # zurück zum gemeinsamen Zugang: Was im Formular steht, war der eigene
                body = {k: v for k, v in body.items() if k not in ("server", "token", "token_weg")}
            s.update(da)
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
        elif s["token"] and neu.get("server") and neu["server"] != s["server"]:
            # Sonst ließe sich das gespeicherte Token mit einer fremden Adresse abgreifen
            raise ValueError("Neue Adresse von ntfy: bitte auch das Token neu eintragen")
        ziel = {**s, **neu}
        if da and not ziel["server"]:
            raise ValueError("Die Adresse gilt für alle Tools. Zum Abschalten hier den Haken „Benachrichtigungen einschalten“ entfernen")
        if ziel["an"] and not (ziel["server"] and ziel["kanal"]):
            raise ValueError("Zum Einschalten fehlen Server oder Kanal")
        if ziel["an"] and not any(ziel[k] for k in ANGEBOTE + STOERUNGEN):
            raise ValueError("Nichts zum Melden ausgewählt")
        if ziel["an"] and (not s["an"] or any(ziel[k] and not s[k] for k in ANGEBOTE)):
            neu.update(stand="", gemeldet={})             # was jetzt läuft, gilt als bekannt
        if ziel["an"] and not s["an"]:
            neu["probleme"] = {}
        if ordner:
            soll, hier = ({k: x[k] for k in ("server", "token")} for x in (ziel, s))
            if not eigen and soll["server"] and soll != da:
                if geraet:
                    try:
                        ntfy.zugang_schreiben(ordner, soll["server"], soll["token"])
                    except OSError as e:
                        raise ValueError(f"Der gemeinsame Ordner ist nicht beschreibbar ({e.strerror})") from None
                elif soll != hier or s["eigen"]:          # ohne Änderung daran geht der Rest auch von anderen Browsern aus
                    raise ValueError("Adresse und Token gelten für alle Tools und lassen sich nur an einem freigeschalteten Gerät ändern (Karte „Gast-Modus“)")
            neu["eigen"] = eigen
        _merken(s, **neu)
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

def _zeit(iso):
    try:
        return datetime.fromisoformat(iso)
    except (TypeError, ValueError):
        return None


def _frisch(iso, at):
    return bool(_zeit(iso)) and at - _zeit(iso) < VERGESSEN


def _treffer(s, rows, done, mini=0):
    """{Titel: {eur, ziel, text}} der Angebote, deren Art eingeschaltet ist."""
    out = {}
    for r in rows:
        eur = _preis(r)
        if eur is None or r["slug"] in done or r["owned"]:
            continue
        ziel = s["ziel"] and r["target"] is not None and eur <= r["target"] + 0.005
        klein = r["champ"] and r["champ"]["eur"] < mini
        if ziel or r["shown"]["sale"] and not klein and s.get(URTEIL.get(r["verdict"])):
            ca = "ca. " if _zelle(r).get("est") else ""
            out[r["slug"]] = {"eur": eur, "ziel": ziel, "text": f"{r['title'][:80]}: {ca}{planner._eur(eur)}, {r['reason']}"}
    return out


def _zelle(r):
    """Das günstigste zählende Angebot einer Zeile der Wishlist."""
    return next((b for b in (r["easy"], r["hard"]) if b and r["shown"] and b["code"] == r["shown"]["code"]), None)


def _preis(r):
    b = _zelle(r)
    return b and b["eur"]


def _bekannt(alt, rows, da, at):
    """Was von den gemeldeten Angeboten noch als gemeldet gilt: {Titel: {eur, ziel (zuletzt erreicht), wert (Zielpreis), zuletzt}}."""
    jetzt, zeilen, out = at.isoformat(timespec="seconds"), {r["slug"]: r for r in rows}, {}
    for k, v in alt.items():
        v, r = dict(v), zeilen.get(k)
        if v.get("ziel") and r and r["target"] is not None and _preis(r) is not None:
            strenger = r["target"] < (v.get("wert") or 0) - 0.005         # du willst jetzt weniger zahlen: neu erreichen
            if _preis(r) <= r["target"] * (1 if strenger else 1 + LUFT) + 0.005:
                v["ziel"] = jetzt
            elif strenger:
                v["ziel"] = ""
        if v.get("ziel") and not _frisch(v["ziel"], at):
            v["ziel"] = ""
        if k in da or v["ziel"] == jetzt or r and r["shown"] and r["shown"]["sale"]:
            v["zuletzt"] = jetzt
        if _frisch(v.get("zuletzt"), at):
            out[k] = v
    return out


def _angebote(s, at):
    data = store.load_data()
    stand = data.get("last_sync") or ""
    if not any(s[k] for k in ANGEBOTE) or not stand or stand == s["stand"]:
        return                                            # neue Preise gibt es nur mit einem Abgleich
    settings = store.load_settings()
    rows = planner.radar(data, settings, store.load_ui()["targets"])
    done = {x for p in store.load_purchases() for x in p.get("slugs", [])}
    da = _treffer(s, rows, done, settings["deal_eur"]["mini"])
    bleibt, werte = _bekannt(s["gemeldet"], rows, da, at), {r["slug"]: r["target"] for r in rows}

    def noch_einmal(v, b):
        return v["eur"] <= min(b["eur"] * (1 - SENKUNG), b["eur"] - SENKUNG_EUR) or v["ziel"] and not b["ziel"]
    neu = [k for k, v in da.items() if k not in bleibt or noch_einmal(v, bleibt[k])]
    if neu and s["stand"]:
        n, ziel = len(neu), any(da[k]["ziel"] for k in neu)
        neu.sort(key=lambda k: not da[k]["ziel"])         # Zielpreise zuerst, sonst in der Reihenfolge der Wishlist
        zeilen = [da[k]["text"] for k in neu[:ZEILEN]] + ([f"und {n - ZEILEN} weitere"] if n > ZEILEN else [])
        titel = "1 neues Angebot" if n == 1 else f"{n} neue Angebote"
        _senden(s, f"eShop-Kompass: {titel}", "\n".join(zeilen) if s["inhalt"] else f"{titel} auf deiner Wishlist.",
                prio=4 if ziel else 3, zeichen=("video_game",))
    jetzt = at.isoformat(timespec="seconds")
    for k in neu:
        bleibt[k] = {"eur": da[k]["eur"], "ziel": jetzt if da[k]["ziel"] else "", "wert": werte[k], "zuletzt": jetzt}
    _merken_stand(s, stand=stand, gemeldet=bleibt)


def _stille(data, last):
    """[(Name, Tage)] der Quellen ohne Erfolg, gemessen am letzten Abgleich: Stand das Tool selbst still, zählt das nicht."""
    preise = max((p.get("fetched") or "" for land in (data.get("prices") or {}).values() for p in land.values()), default="")
    kurse = (data.get("fx") or {}).get("fetched")
    da = (_zeit(preise), _zeit(data.get("wishlist_at")), datetime.fromtimestamp(kurse, timezone.utc) if kurse else None)
    return [(name, tage) for (name, tage), t in zip(QUELLEN, da) if t and last - t >= timedelta(days=tage)]


def _probleme(s, at):
    """Texte der eingeschalteten Arten, None während eines Abgleichs."""
    if sync.status["running"]:
        return None
    v, data, settings = betrieb.ansicht(at), store.load_data(), store.load_settings()
    out = [p for art, p in zip(v["arten"], v["problems"]) if art != "abgleich" and s[art]]
    last = _zeit(data.get("last_sync"))
    if s["abgleich"] and last and settings["auto_sync"] and settings["wishlist_url"] \
            and at - last >= max(ABGLEICH_ALT, timedelta(hours=2 * settings["refresh_hours"])):
        out.append("seit über zwei Tagen kein Abgleich gelungen")
    if s["quelle"] and last:
        out += [f"{name}: seit mindestens {tage} Tagen nicht lesbar" for name, tage in _stille(data, last)]
    return out


def _stoerung(s, at):
    probleme = _probleme(s, at)
    if probleme is None:
        return
    da = {re.sub(r"\d+", "#", p): p for p in probleme}    # „noch 180 MB frei“ und „noch 170 MB frei“ sind dieselbe Störung
    neu = [p for k, p in da.items() if k not in s["probleme"] or not _frisch(s["probleme"][k], at)]
    if neu:
        _senden(s, "eShop-Kompass: Störung", "\n".join(neu), prio=4, zeichen=("warning",))
    stand = {k: v for k, v in s["probleme"].items() if _frisch(v, at)}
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
    if _takt["next"] is None:
        _takt["next"] = time.monotonic() + START
    if time.monotonic() < _takt["next"]:
        return
    _takt["next"] = time.monotonic() + RUNDE
    try:
        runde()
    except Exception:
        traceback.print_exc()
