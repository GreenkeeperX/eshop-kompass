"""Bilder lokal speichern (1.7.39), ohne Netz.

Die Bilder kommen aus der Nintendo-Europa-Suche (1.7.38, `nin.img`). Die Oberfläche fragt jedes Bild über
`/bild?u=<Adresse>` an. Liegt es im Datenordner unter `bilder/`, kommt es von dort; sonst leitet der Server an die
Quelle weiter, nur an Nintendos Bildserver (`sources.IMG_HOSTS`). Der Abgleich holt die Bilder nach und nach
(`sync.sync_bilder`): je Lauf höchstens `sync.BILDER_MAX`, mit Pause und Abbruch bei 403 oder 429.

Dateiname: die ersten 24 Zeichen von SHA-1 der Adresse und die Endung nach dem Inhalt (JPEG, PNG, WebP). Was kein Bild
ist oder größer als MAX_BYTES, wird nicht gespeichert. Fehlt ein Bild bei der Quelle (404 oder kein Bild), steht die
Adresse in `bilder.json` unter „miss“; die Oberfläche zeigt dafür das Plattform-Zeichen, und erst nach MISS_TAGE
versucht der Abgleich es wieder. Bilder, die kein Titel mehr braucht, löscht `aufraeumen` nach GNADE_TAGE, nie mehr als
die Hälfte auf einmal. Bei rund 100 Spielen und 100 Wünschen sind das etwa 20 MB."""
import hashlib
import json
import os
import re
import shutil
import threading
import urllib.parse
from datetime import datetime, timedelta, timezone

from . import sources, store

ORDNER = "bilder"
FILE = "bilder.json"          # {"miss": {Adresse: Zeitpunkt}, "ungenutzt": {Kennung: seit}}
MAX_BYTES = 4 << 20
MISS_TAGE = 60
GNADE_TAGE = 7
_NAME = re.compile(r"[0-9a-f]{24}\.(?:jpg|png|webp)")
# 1.7.52: verkleinerte Kopie eines gespeicherten Bilds für Kacheln, Plakat und Hoverkarte. Der Browser rechnet sie aus dem
# gespeicherten Bild (die Standardbibliothek kann kein JPEG verkleinern) und schickt sie einmal (POST /api/kleinbild)
_KLEIN = re.compile(r"[0-9a-f]{24}\.k\.jpg")
KLEIN_MAX = 400 << 10
TYPES = {"jpg": "image/jpeg", "png": "image/png", "webp": "image/webp"}


def ordner():
    return os.path.join(store.DATA_DIR, ORDNER)


def _load():
    try:
        with open(os.path.join(store.DATA_DIR, FILE), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def _save(d):
    os.makedirs(store.DATA_DIR, exist_ok=True)
    p = os.path.join(store.DATA_DIR, FILE)
    with open(p + ".tmp", "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    os.replace(p + ".tmp", p)


def erlaubt(url):
    """Nur https-Adressen von Nintendos Bildservern, ohne Zugangsdaten und Port."""
    try:
        u = urllib.parse.urlsplit(str(url or ""))
        port = u.port
    except ValueError:
        return False
    return (u.scheme == "https" and not u.username and not u.password and port is None and len(str(url)) <= 400
            and (u.hostname or "").lower() in sources.IMG_HOSTS)


def kennung(url):
    return hashlib.sha1(str(url).encode("utf-8")).hexdigest()[:24]


def art(body):
    """Endung nach dem Inhalt, "" wenn es kein Bild ist."""
    b = bytes(body[:12])
    if b[:3] == b"\xff\xd8\xff":
        return "jpg"
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        return "png"
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
        return "webp"
    return ""


def datei(url):
    """Pfad und Inhaltstyp des gespeicherten Bilds, sonst (None, None)."""
    k = kennung(url)
    for ext, typ in TYPES.items():
        p = os.path.join(ordner(), f"{k}.{ext}")
        if os.path.isfile(p):
            return p, typ
    return None, None


def klein(url):
    """Pfad der verkleinerten Kopie, sonst None."""
    p = os.path.join(ordner(), f"{kennung(url)}.k.jpg")
    return p if os.path.isfile(p) else None


def klein_speichern(url, body):
    """Verkleinerte Kopie ablegen: nur JPEG, höchstens KLEIN_MAX und nur für ein gespeichertes Bild, das erlaubt ist.
    Gibt die Bytes zurück, 0 wenn nicht."""
    if not erlaubt(url) or art(body) != "jpg" or len(body) > KLEIN_MAX or not datei(url)[0]:
        return 0
    p = os.path.join(ordner(), f"{kennung(url)}.k.jpg")
    with open(p + ".tmp", "wb") as f:
        f.write(body)
    os.replace(p + ".tmp", p)
    return len(body)


_da = [None, frozenset()]


def gespeichert():
    """Kennungen der gespeicherten Bilder (1.7.52), gemerkt, bis sich der Ordner ändert: planner._img fragt je Titel."""
    try:
        key = (os.stat(ordner()).st_mtime_ns, store.DATA_DIR)
    except OSError:
        return frozenset()
    if _da[0] != key:
        _da[:] = [key, frozenset(vorhanden())]
    return _da[1]


def vorhanden():
    """{Kennung: Bytes} aller gespeicherten Bilder."""
    out = {}
    try:
        with os.scandir(ordner()) as it:
            for e in it:
                if _NAME.fullmatch(e.name) and e.is_file():
                    out[e.name[:24]] = e.stat().st_size
    except FileNotFoundError:
        pass
    return out


def speichern(url, body):
    """Bild ablegen (erst in eine Zwischendatei, dann umbenennen). Gibt die Bytes zurück, 0 wenn es kein Bild ist."""
    ext = art(body)
    if not ext or len(body) > MAX_BYTES:
        return 0
    os.makedirs(ordner(), exist_ok=True)
    p = os.path.join(ordner(), f"{kennung(url)}.{ext}")
    with open(p + ".tmp", "wb") as f:
        f.write(body)
    os.replace(p + ".tmp", p)
    return len(body)


SZENEN = 5                    # 1.7.49 (Entscheidung 17.12.2026): je Titel das Titelbild und höchstens 5 Szenen
ARTEN = ("Titelbild titledb", "Titelbild Nintendo", "Titelbild IGDB oder SteamGridDB", "quadratisch (kleine Bilder)", "Szenen")


def wanted(data):
    return [u for part in _teile(data) for u in part]


def _teile(data):
    """Adressen in der Reihenfolge, in der sie geholt werden: zuerst das breite Bild jedes Titels (Kacheln,
    Plakat, Einzelheiten; ab 1.7.47 das Titelbild aus titledb, sonst das von Nintendo), dann die quadratischen,
    zuletzt die Szenen (ab 1.7.49 höchstens SZENEN je Titel). Sammlung (rel) und Wishlist (items)."""
    wide, square, banner, shots, sgdb, seen = [], [], [], [], [], set()
    recs = list((data.get("rel") or {}).values()) + [it for it in (data.get("items") or {}).values() if it.get("active")]
    for r in recs:
        im = ((r or {}).get("nin") or {}).get("img") or {}
        t = (r or {}).get("tdbp") or {}
        # Ab 1.7.47 zuerst das Titelbild aus titledb (schärfer), das breite Bild von Nintendo nur ohne es; dann die
        # quadratischen und zuletzt die Szenen
        nw = None if t.get("banner") else im.get("wide")
        # Ab 1.7.50 ohne Bild von Nintendo und titledb erst IGDB, dann SteamGridDB (wie planner._img)
        sgu = []
        if not (im or t.get("banner") or t.get("shots")):
            from .planner import igdb_pics
            ig = igdb_pics((r or {}).get("igdb"))
            sg = (r or {}).get("sgdb") or {}
            sgp = [p for p in (sg.get("g"), sg.get("h")) if isinstance(p, list) and len(p) == 2]
            if ig:
                sgu = [(sgdb, ig["wide"])] + ([(square, ig["square"])] if ig.get("square") else []) + [(shots, x) for x in ig.get("shots") or []]
            elif sgp:
                sgu = [(sgdb, sgp[0][1]), (square, sgp[0][0])] + ([(shots, sgp[1][1])] if len(sgp) > 1 else [])
        for lst, u in ((banner, t.get("banner")), (wide, nw), *sgu, (square, im.get("square")), *((shots, x) for x in (t.get("shots") or [])[:SZENEN])):
            if u and u not in seen and erlaubt(u):
                seen.add(u)
                lst.append(u)
    return banner, wide, sgdb, square, shots


def offen(data, now=None):
    """Was noch fehlt: Adressen ohne Datei und ohne frischen Fehlversuch."""
    now = now or datetime.now(timezone.utc)
    have = vorhanden()
    miss = _load().get("miss") or {}
    cut = (now - timedelta(days=MISS_TAGE)).isoformat(timespec="seconds")
    return [u for u in wanted(data) if kennung(u) not in have and (miss.get(u) or "") < cut]


def fehlt(urls, stamp, da=()):
    """Bei der Quelle nicht vorhanden: erst nach MISS_TAGE wieder versuchen. da: inzwischen gespeicherte Adressen,
    die nicht mehr als fehlend gelten."""
    d = _load()
    miss = d.get("miss") or {}
    back = [u for u in da if u in miss]
    if not urls and not back:
        return
    for u in urls:
        miss[u] = stamp
    for u in back:
        del miss[u]
    d["miss"] = miss
    _save(d)


_fehlend = [None, frozenset()]


def fehlend():
    """Adressen, die es bei der Quelle nicht gibt: die Oberfläche zeigt dafür das Plattform-Zeichen. Gemerkt, bis
    sich bilder.json ändert (je Zustand wird es für jeden Titel gefragt)."""
    try:
        st = os.stat(os.path.join(store.DATA_DIR, FILE))
        key = (st.st_mtime_ns, st.st_size, store.DATA_DIR)
    except OSError:
        return frozenset()
    if _fehlend[0] != key:
        _fehlend[:] = [key, frozenset((_load().get("miss") or {}).keys())]
    return _fehlend[1]


def aufraeumen(data, now=None):
    """Bilder löschen, die kein Titel mehr braucht, erst nach GNADE_TAGE ohne Verwendung (ein gekaufter Wunsch steht
    erst einen Abgleich später in der Sammlung), je Lauf höchstens die Hälfte der gespeicherten, nie ohne Titel.
    Gibt die Zahl zurück."""
    keep = {kennung(u) for u in wanted(data)}
    if not keep:
        return 0
    now = now or datetime.now(timezone.utc)
    stamp, cut = now.isoformat(timespec="seconds"), (now - timedelta(days=GNADE_TAGE)).isoformat(timespec="seconds")
    have = vorhanden()
    d = _load()
    alt = d.get("ungenutzt") or {}
    seit = {k: alt.get(k) or stamp for k in have if k not in keep}
    weg = set(sorted(k for k, v in seit.items() if v <= cut)[:len(have) // 2])
    n = 0
    if weg:
        for name in os.listdir(ordner()):
            if (_NAME.fullmatch(name) or _KLEIN.fullmatch(name)) and name[:24] in weg:
                try:
                    os.remove(os.path.join(ordner(), name))
                    n += bool(_NAME.fullmatch(name))
                    seit.pop(name[:24], None)
                except OSError:
                    pass
    if seit != alt:
        d["ungenutzt"] = seit
        _save(d)
    return n


def belegung(data):
    """Speicherplatz der Bilder nach Art (1.7.49, Einstellungen, Sicherung): [{titel, bytes, dateien}], in der
    Reihenfolge von ARTEN; Bilder, die kein Titel mehr braucht, zuletzt (aufraeumen löscht sie nach GNADE_TAGE)."""
    have = vorhanden()
    wo = {}
    for i, part in enumerate(_teile(data)):
        for u in part:
            k = kennung(u)
            if k in have and k not in wo:
                wo[k] = ARTEN[i]
    out = {a: {"titel": a, "bytes": 0, "dateien": 0} for a in ARTEN + ("nicht mehr gebraucht",)}
    for k, b in have.items():
        x = out[wo.get(k, "nicht mehr gebraucht")]
        x["bytes"] += b
        x["dateien"] += 1
    kl = {"titel": "verkleinerte Kopien (Kacheln, Plakat)", "bytes": 0, "dateien": 0}
    try:
        with os.scandir(ordner()) as it:
            for e in it:
                if _KLEIN.fullmatch(e.name) and e.is_file():
                    kl["bytes"] += e.stat().st_size
                    kl["dateien"] += 1
    except FileNotFoundError:
        pass
    return [x for x in list(out.values()) + [kl] if x["dateien"]]


PLATZ_KNAPP_MB = 2000       # weniger frei: keine neuen Bilder, Banner und Hinweis in der Statuskarte (1.7.65)


def knapp():
    """Freier Platz in MB, wenn er knapp ist, sonst None. Preise und Sicherungen brauchen wenig, Bilder viel."""
    try:
        frei = shutil.disk_usage(store.DATA_DIR).free >> 20
    except OSError:
        return None
    return frei if frei < PLATZ_KNAPP_MB else None


SPEICHER_S = 300            # so lange gilt eine Zählung des Speicherplatzes (1.7.49)
_sp = {"at": 0.0, "dir": None, "data": None}
_sp_lock = threading.Lock()   # 1.7.51 wie im Pokédex: nur eine Zählung zugleich; wer währenddessen fragt, bekommt ihr Ergebnis
NAMEN = {"data.json": "Abgleichsdaten", "history.json": "Preisaufzeichnung", "eshop_history.json": "Kaufprotokoll",
         "ui.json": "Ansicht, Körbe und Zielpreise", "bilder.json": "Bilder: Fehlversuche, Aufräumen"}


def speicherplatz(data_fn, force=False):
    """Speicherplatz des Datenordners wie im Pokédex und im VR-Navigator (1.7.49): {gesamt, frei, platte, teile:
    [{titel, bytes, dateien, teile?}]}, groß zuerst; Bilder nach Art, Unterordner je Datei, kleine Dateien zusammen.
    Gezählt höchstens alle SPEICHER_S Sekunden. Ab 1.7.51 zählt immer nur einer (Sperre wie im Pokédex 0.99.50, wo
    mehrere Zählungen zugleich den Abgleich bremsten), und data.json liest erst, wer wirklich zählt (data_fn)."""
    import time
    angefragt = time.monotonic()
    with _sp_lock:
        if _sp["data"] and _sp["dir"] == store.DATA_DIR and _sp["at"] >= angefragt:
            return _sp["data"]           # während des Wartens fertig gezählt
        if not force and _sp["data"] and _sp["dir"] == store.DATA_DIR and time.monotonic() - _sp["at"] < SPEICHER_S:
            return _sp["data"]
        return _zaehlen(data_fn() if callable(data_fn) else data_fn)


def _zaehlen(data):
    import time
    teile, klein = [], []
    try:
        names = sorted(os.listdir(store.DATA_DIR))
    except OSError:
        names = []
    for n in names:
        p = os.path.join(store.DATA_DIR, n)
        if n == ORDNER and os.path.isdir(p):
            b = belegung(data)
            teile.append({"titel": "Bilder", "bytes": sum(x["bytes"] for x in b), "dateien": sum(x["dateien"] for x in b), "teile": b})
        elif os.path.isdir(p):
            kids = []
            for root, _, files in os.walk(p):
                for f in files:
                    try:
                        kids.append({"titel": os.path.relpath(os.path.join(root, f), p), "bytes": os.path.getsize(os.path.join(root, f)), "dateien": 1})
                    except OSError:
                        pass
            kids.sort(key=lambda x: -x["bytes"])
            teile.append({"titel": "Sicherungen" if n == "sicherungen" else n + "/", "bytes": sum(x["bytes"] for x in kids), "dateien": len(kids), "teile": kids[:30]})
        elif os.path.isfile(p):
            e = {"titel": f"{NAMEN[n]} ({n})" if n in NAMEN else n, "bytes": os.path.getsize(p), "dateien": 1}
            (teile if e["bytes"] >= 1 << 20 or n in NAMEN else klein).append(e)
    if klein:
        teile.append({"titel": "Sonstiges (Einstellungen, Stand)", "bytes": sum(x["bytes"] for x in klein), "dateien": len(klein),
                      "teile": sorted(klein, key=lambda x: -x["bytes"])})
    teile.sort(key=lambda x: -x["bytes"])
    out = {"gesamt": sum(x["bytes"] for x in teile), "teile": teile}
    try:
        du = shutil.disk_usage(store.DATA_DIR)
        out.update(frei=du.free, platte=du.total)
    except OSError:
        pass
    _sp.update(at=time.monotonic(), dir=store.DATA_DIR, data=out)
    return out


def stand():
    have = vorhanden()
    return {"n": len(have), "mb": round(sum(have.values()) / (1 << 20), 1)}
