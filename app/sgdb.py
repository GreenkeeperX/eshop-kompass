"""SteamGridDB (1.7.50, Entscheidung 17.12.2026, wie im VR-Navigator ab 0.11.47), ohne Netz: Titelbilder für Titel, die
sonst gar kein Bild haben, etwa ohne europäische ID.

SteamGridDB sammelt Bilder, die Nutzer für ihre Spielbibliotheken gestalten, auch für Konsolenspiele. Die Schnittstelle
(`https://www.steamgriddb.com/api/v2`) braucht einen persönlichen Schlüssel (steamgriddb.com, Einstellungen, API), der als
`Authorization: Bearer <Schlüssel>` mitgeht. Zugeordnet nur bei genau gleichem Namen (`pick`): ein falsches Spiel ist
schlimmer als keins.

Je Titel drei Abrufe: Suche (`/search/autocomplete/<Name>`), Banner im Querformat (`/grids/game/<ID>`, 460×215 oder
920×430, ohne Animation, Nacktheit und Scherzbilder) und ein Heldenbild (`/heroes/game/<ID>`). Antwortform aus der
Bibliothek von SteamGridDB (node-steamgriddb): {"success": true, "data": [...]}, je Bild `url` (groß) und `thumb`
(klein). Am Eintrag `sgdb`: {"id", "g": [klein, groß], "h": [klein, groß], "at"} oder {"none", "at"}."""
import json
import re
import urllib.parse
from datetime import datetime, timezone

from .titles import _tnorm

API = "https://www.steamgriddb.com/api/v2"
_KEY = re.compile(r"[A-Za-z0-9]{20,64}")
FILTER = "types=static&nsfw=false&humor=false&epilepsy=false"
HOSTS = ("cdn2.steamgriddb.com", "cdn.steamgriddb.com")


def key_ok(v):
    return bool(_KEY.fullmatch(str(v or "")))


def headers(key):
    return {"Authorization": f"Bearer {key}", "Accept": "application/json"}


def search_url(name):
    return f"{API}/search/autocomplete/{urllib.parse.quote(str(name)[:120], safe='')}"


def grids_url(gid):
    return f"{API}/grids/game/{int(gid)}?dimensions=460x215,920x430&{FILTER}"


def heroes_url(gid):
    return f"{API}/heroes/game/{int(gid)}?{FILTER}"


def _data(text):
    try:
        d = json.loads(text or "{}")
    except ValueError:
        return []
    if not isinstance(d, dict) or not d.get("success"):
        return []
    return [x for x in d.get("data") or [] if isinstance(x, dict)]


def _year(ts):
    try:
        return datetime.fromtimestamp(int(ts), timezone.utc).year
    except (TypeError, ValueError, OverflowError, OSError):
        return None


def pick(text, name, year=""):
    """ID des Treffers mit genau gleichem Namen, sonst None. Mehrere gleichnamige: der mit passendem Jahr (±1), ohne
    Jahr nur, wenn es genau einen gibt."""
    want = _tnorm(name)
    same = [g for g in _data(text) if g.get("id") and _tnorm(str(g.get("name") or "")) == want]
    if len(same) > 1 and str(year or "")[:4].isdigit():
        y = int(str(year)[:4])
        same = [g for g in same if _year(g.get("release_date")) is not None and abs(_year(g["release_date"]) - y) <= 1]
    return int(same[0]["id"]) if len(same) == 1 and str(same[0]["id"]).isdigit() else None


def url_ok(u):
    u = str(u or "").strip()
    try:
        p = urllib.parse.urlsplit(u)
        port = p.port
    except ValueError:
        return ""
    return u[:400] if p.scheme == "https" and (p.hostname or "").lower() in HOSTS and port is None and not p.username else ""


def image(text):
    """[klein, groß] des am besten bewerteten Bilds der Antwort (die Schnittstelle sortiert nach Bewertung), sonst []."""
    for x in _data(text):
        big, small = url_ok(x.get("url")), url_ok(x.get("thumb"))
        if big:
            return [small or big, big]
    return []
