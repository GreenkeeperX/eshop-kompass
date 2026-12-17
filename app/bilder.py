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
import urllib.parse
from datetime import datetime, timedelta, timezone

from . import sources, store

ORDNER = "bilder"
FILE = "bilder.json"          # {"miss": {Adresse: Zeitpunkt}, "ungenutzt": {Kennung: seit}}
MAX_BYTES = 4 << 20
MISS_TAGE = 60
GNADE_TAGE = 7
_NAME = re.compile(r"[0-9a-f]{24}\.(?:jpg|png|webp)")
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


def wanted(data):
    """Adressen in der Reihenfolge, in der sie geholt werden: zuerst das breite Bild jedes Titels (Kacheln,
    Plakat, Einzelheiten; ab 1.7.47 das Titelbild aus titledb, sonst das von Nintendo), dann die quadratischen,
    zuletzt die Szenen. Sammlung (rel) und Wishlist (items)."""
    wide, square, banner, shots, seen = [], [], [], [], set()
    recs = list((data.get("rel") or {}).values()) + [it for it in (data.get("items") or {}).values() if it.get("active")]
    for r in recs:
        im = ((r or {}).get("nin") or {}).get("img") or {}
        t = (r or {}).get("tdbp") or {}
        # Ab 1.7.47 zuerst das Titelbild aus titledb (schärfer), das breite Bild von Nintendo nur ohne es; dann die
        # quadratischen und zuletzt die Szenen
        nw = None if t.get("banner") else im.get("wide")
        for lst, u in ((banner, t.get("banner")), (wide, nw), (square, im.get("square")), *((shots, x) for x in t.get("shots") or [])):
            if u and u not in seen and erlaubt(u):
                seen.add(u)
                lst.append(u)
    return banner + wide + square + shots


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
            if _NAME.fullmatch(name) and name[:24] in weg:
                try:
                    os.remove(os.path.join(ordner(), name))
                    n += 1
                    seit.pop(name[:24], None)
                except OSError:
                    pass
    if seit != alt:
        d["ungenutzt"] = seit
        _save(d)
    return n


def stand():
    have = vorhanden()
    return {"n": len(have), "mb": round(sum(have.values()) / (1 << 20), 1)}
