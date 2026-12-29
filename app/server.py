"""Kleiner Webserver: liefert die Oberfläche und eine JSON-Schnittstelle."""
import gzip
import hashlib
import ipaddress
import json
import math
import re
import os
import sys
import threading
import traceback
import urllib.parse
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import betrieb, bilder, countries, melden, planner, sicherung, sources, store, sync, zugang

STATIC = os.path.join(os.path.dirname(__file__), "static")


_static = {}
_static_lock = threading.Lock()


def static_file(rel):
    """Eine Datei der Oberfläche: (roh, gepackt, Kennung). Einmal gelesen und gepackt, solange sie sich nicht ändert (1.7.85,
    wie in Pokédex und VR-Navigator). Die Kennung ist die Prüfsumme des Inhalts."""
    path = os.path.join(STATIC, rel)
    stt = os.stat(path)
    key = (stt.st_mtime_ns, stt.st_size)
    hit = _static.get(rel)
    if hit and hit[0] == key:
        return hit[1]
    with _static_lock:
        with open(path, "rb") as f:
            raw = f.read()
        got = raw, gzip.compress(raw, compresslevel=9), hashlib.sha256(raw).hexdigest()[:12]
        _static[rel] = (key, got)
        return got


def index_html():
    """index.html mit der Kennung des Inhalts an Stilen und Skripten (1.7.85): Mit dieser Adresse behält der Browser jede Datei,
    nach einem Update lädt er nur die geänderten neu. Vorher holte er bei jedem Öffnen alles neu (no-store)."""
    page = static_file("index.html")[0].decode("utf-8")
    page = re.sub(r'<script src="(js/[a-z-]+\.js)"', lambda m: f'<script src="{m.group(1)}?v={static_file(m.group(1))[2]}"', page)
    return page.replace('<link rel="stylesheet" href="style.css"', f'<link rel="stylesheet" href="style.css?v={static_file("style.css")[2]}"').encode("utf-8")


def _num(x):
    try:
        f = float(x)
    except (TypeError, ValueError):
        return None
    return round(f, 2) if math.isfinite(f) else None    # NaN und unendlich: unbekannt (1.7.32)


def _no_constant(name):
    raise ValueError(f"{name} ist keine gültige Zahl")


# Gast-Modus (app/zugang.py, 1.7.61): Was darf ein Gast? Jeder Weg unter /api/ steht in genau einer Klasse (Test
# GastTest). Was hier fehlt, ist für Gäste gesperrt; ohne Gast-Modus gilt keine dieser Listen.
# - frei: lesen und rechnen, ohne etwas zu speichern (/api/sammlung liest auch der VR-Navigator),
# - admin: Einstellungen, Schlüssel, Käufe, Abgleich, Sicherung, Protokolle.
zugang.einrichten("eShop-Kompass", "eshop_geraet")
GAST_FREI = frozenset("/api/" + w for w in "zugang state neuigkeiten status kaufplan plaene verlauf sammlung".split())
ADMIN_LESEN = frozenset("/api/" + w for w in "fall speicher betrieb melden abgleich export".split())
GAST_FREI_POST = frozenset("/api/" + w for w in "zugang state kaufplan plans plaene".split())
ADMIN_POST = frozenset("/api/" + w for w in (
    "kleinbild settings keys ui import bought bought/undo jp_langs eshop_history eshop_history/pick diag leistung melden/einstellen melden/test sync").split())
ADMIN = zugang.Wer(False, True, "", None)


def gast_darf(schreiben, path):
    """Darf ein Gast diesen Weg? Außerhalb von /api/ liegen nur die Oberfläche, Bilder und das Lebenszeichen."""
    if schreiben:
        return path in GAST_FREI_POST
    return not path.startswith("/api/") or path in GAST_FREI


def settings_for(w):
    """Die Einstellungen, mit denen der Server für diesen Browser rechnet. Für einen Gast ohne Links zu Wishlist und
    Sammlung und ohne das Nintendo-Konto (Land, Guthaben, Ende der Mitgliedschaft)."""
    s = store.load_settings()
    if not w.admin:
        s.update(wishlist_url="", collection_url="", current_country="", nso_until="", nso_until_set="")
        s["countries"] = {c: dict(v, balance=0) for c, v in s["countries"].items()}
    return s


def ui_for(w, new=None):
    """Korb, Zielpreise und Kaufplan: gespeichert oder, wenn ein Gast seine eigene Auswahl mitschickt, diese."""
    ui = store.load_ui()
    return store.merge_ui(ui, new) if not w.admin and isinstance(new, dict) else ui


def purchase_plan(w, ui, data, settings):
    out = planner.purchase_plan(data, settings, ui["targets"], include_good=ui["plan_good"],
                                bought=store.load_purchases(), fill=ui["plan_fill"], skip=ui["plan_skip"],
                                assume=ui["plan_assume"])
    # Gekaufte Titel fehlen auch im Plan eines Gasts; das Protokoll der Käufe mit Beträgen bekommt er nicht
    return out if w.admin else dict(out, bought=[], bought_saving=0)


def status_for(w):
    """Stand des Abgleichs, für einen Gast ohne Protokoll und ohne den Ausgang des letzten Laufs."""
    return sync.status if w.admin else dict(sync.status, log=[], ok=None)


def state(w=ADMIN, ui=None):
    with planner.shared_contexts():
        out = _state(w, ui)
    return out if w.admin else dict(out, **GAST_LEER)


# Was in der Antwort an einen Gast leer bleibt: Schlüssel, Zustand der Quellen, offene Prüfungen und gelesene Käufe
GAST_LEER = {"keys": {}, "sources": [], "checks": None, "fallback": None, "platz_knapp": None, "lang_todo": [], "jp_name_ids": [],
             "eshop": [], "eshop_known": [], "eshop_seit": 0, "eshop_at": 0, "eshop_owned_n": None}


def _state(w, new):
    settings = settings_for(w)
    data = store.load_data()
    ui = ui_for(w, new)
    radar = planner.radar(data, settings, ui["targets"])
    pay = planner.pay_info(data, settings)
    return {
        "zugang": zugang.kurz(w),
        "settings": settings,
        "ui": ui,
        "radar": radar,
        "collection": planner.collection(data, settings, rows=radar),
        "spiele": planner.game_infos(data, settings),
        "nso": planner.membership(data, settings, bought=store.load_purchases() if w.admin else []),
        "nso_items": planner.nso_items(data),
        "extra_offers": planner.extra_offers(data, settings),
        "s2": planner.switch2_paths(data, radar, settings),
        "bundles": planner.bundles(data, radar, settings),
        "levels": planner.price_levels(data, settings),
        "pay": pay,
        "offer_checks": planner.offer_checks(data, settings, pay),
        "card_status": planner.card_status(data, settings),
        "owned_count": len(data.get("owned") or []),
        "keys": store.keys_view(),
        "sources": [dict(data.get("sources", {}).get(k) or {}, key=k, label=label) for k, label, _ in sync.SOURCE_LINES],
        "countries": [dict(countries.BY_CODE[c], family_name=countries.FAMILIES[
            countries.BY_CODE[c]["family"]]) for c in countries.ORDER],
        "status": status_for(w),
        "version": sources.VERSION,
        "last_sync": data.get("last_sync"),
        "checks": data.get("checks"),
        "fallback": sync.fallback_state(data),
        "platz_knapp": bilder.knapp(),
        "fx_updated": data["fx"].get("updated"),
        "item_count": sum(1 for it in data["items"].values() if it.get("active")),
        "matrix": planner.matrix(data, settings),
        "lang_todo": planner.lang_todo(data, settings),
        "jp_name_ids": planner.jp_name_ids(data),
        "dlc_fit": planner.dlc_fit(data),
        "eshop": planner.eshop_matches(data)["rows"],
        "eshop_known": planner.known_titles(data) if (data.get("_eshop") or {}).get("entries") else [],
        "eshop_seit": (data.get("_eshop") or {}).get("seit") or 0,
        "eshop_at": (data.get("_eshop") or {}).get("at") or 0,
        "eshop_owned_n": (data.get("_eshop") or {}).get("owned_n"),
    }


_scheduler = None      # Faden des Zeitplans, wenn er läuft (main)


def health():
    """Für /healthz und den HEALTHCHECK des Containers (1.7.32): billig, ohne data.json zu lesen.
    Ungesund, wenn der Datenordner nicht beschreibbar ist oder der Zeitplan nicht mehr läuft."""
    if not os.path.isdir(store.DATA_DIR) or not os.access(store.DATA_DIR, os.W_OK):
        return False, "Datenordner nicht beschreibbar"
    if _scheduler is not None and not _scheduler.is_alive():
        return False, "Zeitplan läuft nicht mehr"
    return True, ""


# Namen, die nur im eigenen Netz aufgelöst werden (RFC 8375 und üblich): Eine fremde Domain kann
# nicht auf sie zeigen, deshalb gelten sie ohne Eintrag
LOCAL_SUFFIXES = (".home.arpa", ".local", ".lan", ".internal", ".localhost")


def host_allowed(host, extra=None):
    """Schutz gegen DNS-Rebinding (0.99.5): Eine fremde Webseite, deren Domain plötzlich auf den
    Server im Heimnetz zeigt, wäre für den Browser dieselbe Seite und könnte die Sicherung lesen.
    Angenommen werden nur IP-Adressen, localhost, Namen ohne Punkt, Namen im eigenen Netz
    (LOCAL_SUFFIXES) und, was in ALLOWED_HOSTS steht (mit Komma getrennt; „.beispiel.de“ gilt für
    alle Namen darunter)."""
    if not host:
        return True                    # ohne Host-Kopf: kein Browser
    name = host.strip().lower()
    if name.startswith("["):
        name = name[1:].split("]")[0]  # IPv6 mit Port
    elif name.count(":") == 1:
        name = name.split(":")[0]
    try:
        ipaddress.ip_address(name)
        return True
    except ValueError:
        pass
    name = name.rstrip(".")
    if "." not in name or name.endswith(LOCAL_SUFFIXES):
        return True
    extra = os.environ.get("ALLOWED_HOSTS", "") if extra is None else extra
    for e in (x.strip().lower().rstrip(".") for x in extra.split(",")):
        if e and (name == e or (e.startswith(".") and name.endswith(e))):
            return True
    return False


def bought_slugs(w):
    """Was im Kaufplan als gekauft vermerkt ist (1.7.73): Die Länderkarten und der Korb schlagen es nicht
    mehr zum Auffüllen vor, schon vor dem nächsten Abgleich. Ein Gast sieht das Kaufprotokoll nicht."""
    return {s for b in store.load_purchases() for s in b.get("slugs") or []} if w.admin else set()


def plaene(basket=..., overrides=None, w=ADMIN, ui=None):
    """Länderkarten, Korb und Kaufplan. Korb und eigene Änderungen kommen aus der Anfrage, wie bei
    /api/plans, sonst aus der gespeicherten Auswahl."""
    ui = ui_for(w, ui)
    data, settings = store.load_data(), settings_for(w)
    basket = ui.get("basket") if basket is ... else basket
    overrides = (ui.get("overrides") if overrides is None else overrides) or {}
    basket = [str(x) for x in basket] if isinstance(basket, list) else None
    overrides = overrides if isinstance(overrides, dict) else {}
    nofill = bought_slugs(w)
    with planner.shared_contexts():
        res, _ = planner.plans(data, settings, overrides=overrides, with_mix=True, nofill=nofill)
        bres, bmix = planner.plans(data, settings, overrides=overrides, basket=basket,
                                   with_mix=True, nofill=nofill) if basket else ([], None)
        kauf = purchase_plan(w, ui, data, settings)
    return {"plans": res, "bplans": bres, "mix": bmix, "kauf": kauf}


PACKEN_AB = 1_400                   # Bytes: darunter passt die Antwort in ein Paket, Packen spart dann nichts


class Handler(BaseHTTPRequestHandler):
    # 1.7.52 wie im VR-Navigator (0.11.1): HTTP/1.1 hält die Verbindung offen; vorher baute jedes Bild eine neue auf, und
    # bei vielen Bildern warteten sie in der Schlange des Browsers. Jede Antwort hat eine Länge; eine Verbindung ohne
    # Anfrage schließt nach timeout Sekunden
    protocol_version = "HTTP/1.1"
    timeout = 60
    # 1.7.86 wie im Pokédex: Kopfzeilen und Inhalt gehen als zwei Pakete hinaus. Ohne TCP_NODELAY hielt der Kern das zweite zurück,
    # bis der Browser das erste bestätigt hatte: jede Antwort mit Inhalt kam rund 40 ms später an, über eine langsame Leitung mehr
    disable_nagle_algorithm = True
    server_version = "eshop-kompass"
    _cookie = None                   # Set-Cookie für die laufende Antwort (Gast-Modus)

    def log_message(self, fmt, *args):
        pass

    def _send(self, code, body, ctype="application/json; charset=utf-8", cache="no-store", etag=False, gz=None):
        """etag (1.7.85): Kennung aus dem Inhalt. Der Browser fragt jedes Mal nach (no-cache) und bekommt 304 ohne Inhalt, wenn er
        genau diesen Stand schon hat. gz: der Inhalt schon gepackt (Dateien der Oberfläche)."""
        if not isinstance(body, bytes):
            try:
                body = json.dumps(body, ensure_ascii=False, allow_nan=False)
            except ValueError:
                # NaN oder unendlich (1.7.32): JSON.parse im Browser scheiterte an der ganzen Antwort.
                # Sie werden null (unbekannt), das Protokoll des Containers nennt die Stelle
                body, n = store.finite_only(body)
                print(f"Antwort auf {self.path.split('?')[0]}: {n} Zahlen NaN oder unendlich, als null gesendet",
                      file=sys.stderr)
                body = json.dumps(body, ensure_ascii=False, allow_nan=False)
            body = body.encode("utf-8")
        if etag:
            cache, etag = "no-cache", '"' + hashlib.sha256(body).hexdigest()[:20] + '"'
            if etag in [x.strip().removeprefix("W/") for x in (self.headers.get("If-None-Match") or "").split(",")]:
                self.send_response(304)
                self.send_header("ETag", etag)
                self.send_header("Cache-Control", cache)
                if self._cookie:
                    self.send_header("Set-Cookie", self._cookie)
                self.end_headers()
                return
        # Gepackt, wenn der Browser es kann (0.99): Zustand und Pläne sind über 1 MB, gepackt ein Zehntel. Ab 1.7.86 schon ab
        # einem Paket statt ab 20 KB
        packed = len(body) > PACKEN_AB and "gzip" in (self.headers.get("Accept-Encoding") or "")
        if packed:
            body = gz or gzip.compress(body, compresslevel=5)
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        if self.command == "POST" and not getattr(self, "_read", False):
            # Inhalt der Anfrage nicht gelesen (fremde Adresse, falscher Typ, zu groß): die Verbindung endet hier,
            # sonst läse der Server den Rest als nächste Anfrage
            self.close_connection = True
            self.send_header("Connection", "close")
        if packed:
            self.send_header("Content-Encoding", "gzip")
            self.send_header("Vary", "Accept-Encoding")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", cache)
        if etag:
            self.send_header("ETag", etag)
        # Nicht in fremde Seiten einbetten (eigene dürfen: Selbsttest), Typen nicht raten, keine Adresse an verlinkte Seiten (0.99.1)
        self.send_header("X-Frame-Options", "SAMEORIGIN")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        if self._cookie:
            self.send_header("Set-Cookie", self._cookie)
        self.end_headers()
        self.wfile.write(body)

    def _wer(self, path):
        """Wer fragt (zugang.wer)? None: als Gast abgelehnt, die Antwort 403 ist schon hinaus. Bilder, die Dateien der
        Oberfläche und die Versionshinweise stehen jedem offen, dafür liest der Server nichts nach."""
        if not path.startswith("/api/") or path == "/api/neuigkeiten":
            return zugang.Wer(False, False, "", None)
        w = zugang.wer(self.headers.get("Cookie"))
        self._cookie = w.kopf
        schreiben = self.command == "POST"
        if w.admin or gast_darf(schreiben, path):
            return w
        n = int(self.headers.get("Content-Length") or 0)
        if schreiben and 0 < n <= 1_000_000:
            self.rfile.read(n)           # sonst bräche die Verbindung ab, bevor der Browser die Antwort liest
            self._read = True
        self._send(403, {"error": "Das geht nur an einem freigeschalteten Gerät.", "gast": "admin"})
        return None

    def _bild(self):
        """Bild aus dem Datenordner (1.7.39), sonst Weiterleitung an Nintendos Bildserver; andere Adressen und
        bekannte Fehlbilder 404. Gespeicherte Bilder darf der Browser 30 Tage behalten (bis 1.7.85 einen), danach fragt er mit
        dem ETag nach und lädt nur ein geändertes neu."""
        u = (urllib.parse.parse_qs(self.path.partition("?")[2]).get("u") or [""])[0]
        if not bilder.erlaubt(u) or u in bilder.fehlend():
            self._send(404, {"error": "kein Bild"})
            return
        p, typ = bilder.datei(u)
        q = urllib.parse.parse_qs(self.path.partition("?")[2])
        kl = bilder.klein(u) if p and q.get("k") == ["1"] else None
        if kl:
            p, typ = kl, "image/jpeg"
        if p:
            with open(p, "rb") as f:
                body = f.read()
            tag = '"' + hashlib.sha256(body).hexdigest()[:20] + '"'
            if tag in [x.strip().removeprefix("W/") for x in (self.headers.get("If-None-Match") or "").split(",")]:
                body = b""
                self.send_response(304)
            else:
                self.send_response(200)
                self.send_header("Content-Type", typ)
                self.send_header("Content-Length", str(len(body)))
            self.send_header("ETag", tag)
            # 1.7.52: fehlt die verkleinerte Kopie noch, nur kurz behalten, damit der Browser sie bald nimmt
            self.send_header("Cache-Control", "private, max-age=" + ("60" if q.get("k") == ["1"] and not kl else "2592000"))
        else:
            body = b""
            self.send_response(302)
            self.send_header("Location", u)
            self.send_header("Content-Length", "0")
            self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        self.wfile.write(body)

    def _kleinbild(self):
        """Verkleinerte Kopie eines gespeicherten Bilds aus dem Browser (1.7.52), nur als image/jpeg: Das kann ein
        Formular einer fremden Seite nicht schicken (wie bei JSON fragt der Browser vorher nach)."""
        ctype = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
        n = int(self.headers.get("Content-Length") or 0)
        if ctype != "image/jpeg" or n <= 0 or n > bilder.KLEIN_MAX:
            self._send(400, {"error": "nur JPEG bis 400 KB"})
            return
        body = self.rfile.read(n)
        self._read = True
        u = (urllib.parse.parse_qs(self.path.partition("?")[2]).get("u") or [""])[0]
        self._send(200, {"ok": bool(bilder.klein_speichern(u, body))})

    def _body(self, limit=1_000_000):
        # Nur JSON annehmen: Ein einfaches Formular einer fremden Seite im
        # Browser kann so keine Einstellungen ändern oder Abgleiche starten.
        ctype = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
        if ctype != "application/json":
            raise ValueError("nur application/json")
        n = int(self.headers.get("Content-Length") or 0)
        if n < 0 or n > limit:          # negativ hieße: lesen bis zum Ende (0.99.1)
            raise ValueError("zu groß")
        # NaN, Infinity und -Infinity sind kein JSON; Python nähme sie sonst an (1.7.32)
        raw = self.rfile.read(n)
        self._read = True
        body = json.loads(raw or b"{}", parse_constant=_no_constant)
        if not isinstance(body, dict):
            raise ValueError("JSON-Objekt erwartet")
        return body

    def _foreign(self):
        if host_allowed(self.headers.get("Host")):
            return False
        self._send(421, {"error": "Unbekannte Adresse. Erlaubte Namen stehen in ALLOWED_HOSTS (siehe README)."})
        return True

    def do_GET(self):
        path = self.path.split("?")[0]
        self._cookie = None              # die Verbindung bleibt offen: nichts von der vorigen Anfrage
        if self._foreign():
            return
        try:
            w = self._wer(path)
            if w is None:
                return
            if path in ("/", "/index.html"):
                self._send(200, index_html(), "text/html; charset=utf-8", etag=True)
            elif re.fullmatch(r"/(style\.css|js/[a-z-]+\.js)", path) and os.path.isfile(os.path.join(STATIC, path[1:])):
                # Teile der Oberfläche (0.86): nur diese Namen, kein Pfad aus der Anfrage sonst. Ab 1.7.85 mit der Kennung des
                # Inhalts in der Adresse (index_html): die gilt ein Jahr, eine geänderte Datei bekommt eine neue Adresse
                raw, gz, tag = static_file(path[1:])
                fresh = urllib.parse.parse_qs(self.path.partition("?")[2]).get("v") == [tag]
                self._send(200, raw, "text/css; charset=utf-8" if path.endswith(".css") else "text/javascript; charset=utf-8",
                           cache="public, max-age=31536000, immutable" if fresh else "no-cache", gz=gz)
            elif path == "/api/state":
                self._send(200, state(w), etag=True)
            elif path == "/api/zugang":
                self._send(200, zugang.sicht(w))
            elif path == "/bild":
                self._bild()
            elif path == "/api/neuigkeiten":
                # ganze Versionsgeschichte; mit ?version=… nur dieser Eintrag für den Hinweis „Neu in Version …“ (1.7.35)
                v = urllib.parse.parse_qs(self.path.partition("?")[2]).get("version", [None])[0]
                self._send(200, [n for n in sources.NEUIGKEITEN if v is None or n[0] == v], etag=True)
            elif path == "/api/status":
                # ohne data.json zu lesen (1.7.32), siehe store.last_sync
                self._send(200, dict(status_for(w), last_sync=store.last_sync()))
            elif path == "/anmelden":
                self._send(200, zugang.SEITE, "text/html; charset=utf-8")
            elif path == "/healthz":
                ok, why = health()
                self._send(200 if ok else 503, {"ok": ok, "why": why, "version": sources.VERSION})
            elif path == "/api/kaufplan":
                with planner.shared_contexts():
                    out = purchase_plan(w, store.load_ui(), store.load_data(), settings_for(w))
                self._send(200, out, etag=True)
            elif path == "/api/plaene":
                # 1.7.86: mit der gespeicherten Auswahl, ohne etwas zu speichern. Beim Öffnen der Seite fragt die Oberfläche so
                # und bekommt 304, solange sich nichts geändert hat; auf POST kann der Browser nicht nachfragen
                self._send(200, plaene(w=w), etag=True)
            elif path == "/api/verlauf":
                q = urllib.parse.parse_qs(self.path.partition("?")[2])
                slug = (q.get("slug") or [""])[0]
                out = planner.price_history(store.load_data(), settings_for(w),
                                            store.load_history(), slug)
                out["target"] = store.load_ui()["targets"].get(slug)
                self._send(200, out)
            elif path == "/api/fall":
                q = urllib.parse.parse_qs(self.path.partition("?")[2])
                slug = (q.get("slug") or [""])[0]
                out = planner.case_export(store.load_data(), store.load_settings(),
                                          store.load_history(), slug)
                out["version"] = sources.VERSION
                self._send(200, out)
            elif path == "/api/speicher":
                # 1.7.49: Speicherplatz des Datenordners (Einstellungen, Status), erst beim Aufklappen geladen
                q = urllib.parse.parse_qs(self.path.partition("?")[2])
                self._send(200, bilder.speicherplatz(store.load_data, force=q.get("neu") == ["1"]))
            elif path == "/api/abgleich":
                # Abgleichsdaten und Protokoll zum Nachprüfen; keine Einstellungen, also auch
                # kein Wishlist- oder Sammlungslink, und ab 0.99.1 ohne Kaufverlauf (steht in der Sicherung)
                self._send(200, {"app": "eshop-kompass", "version": sources.VERSION,
                                 "data": {k: v for k, v in store.load_data().items() if k != "_eshop"},
                                 "log": [re.sub(r"/(wishlist|collection)/[^/?\s]+", r"/\1/…", line)
                                         for line in sync.status["log"]]})
            elif path == "/api/sammlung":
                # Für andere Tools im eigenen Netz (1.7.16): nur Spiele mit ihren Angaben, keine Preise,
                # Links oder Einstellungen; dieselbe Host-Prüfung wie überall
                with planner.shared_contexts():
                    games = planner.games_export(store.load_data(), store.load_settings())
                self._send(200, {"app": "eshop-kompass", "version": sources.VERSION, "games": games})
            elif path == "/api/export":
                datei = (urllib.parse.parse_qs(self.path.partition("?")[2]).get("datei") or [""])[0]
                self._send(200, sicherung.lesen(datei) if datei else sicherung.inhalt())
            elif path == "/api/betrieb":
                self._send(200, betrieb.ansicht())
            elif path == "/api/melden":
                self._send(200, melden.zeigen())
            else:
                self._send(404, {"error": "nicht gefunden"})
        except Exception as e:
            self._fail(path, e)

    def do_POST(self):
        self._read = False
        self._cookie = None
        path = self.path.split("?")[0]
        if self._foreign():
            return
        try:
            w = self._wer(path)
            if w is None:
                return
            if path == "/api/kleinbild":
                self._kleinbild()
                return
            # Eine Sicherung wächst mit Preisaufzeichnung und Kaufverlauf über 1 MB (0.99.2)
            body = self._body(50_000_000 if path == "/api/import" else 1_000_000)
            if path == "/api/zugang":
                antwort, self._cookie = zugang.anfrage(body, w, self.client_address[0], self.headers.get("Host") or "")
                self._send(200, antwort)
            elif path in ("/api/state", "/api/kaufplan"):
                # Für einen Gast (1.7.61): dieselbe Antwort wie beim Lesen, gerechnet mit seiner eigenen Auswahl (`ui`)
                if path == "/api/state":
                    self._send(200, state(w, body.get("ui")))
                else:
                    with planner.shared_contexts():
                        self._send(200, purchase_plan(w, ui_for(w, body.get("ui")), store.load_data(), settings_for(w)))
            elif path == "/api/plans":
                with planner.shared_contexts():
                    res, split = planner.plans(store.load_data(), settings_for(w),
                                               overrides=body.get("overrides") or {},
                                               must=body.get("must") or [],
                                               basket=body.get("basket") or [], with_mix=True,
                                               nofill=bought_slugs(w), only=[c for c in body.get("only") or [] if isinstance(c, str)] or None)
                self._send(200, {"plans": res, "mix": split})
            elif path == "/api/plaene":
                # Länderkarten, Korb und Kaufplan in einer Anfrage (0.99): ein Datenstand, ein
                # gemeinsamer Zwischenspeicher, und die Oberfläche speichert vorher mit (`ui`), statt
                # parallel zu speichern und zu rechnen. Für einen Gast wird nur gerechnet (1.7.61)
                if isinstance(body.get("ui"), dict) and w.admin:
                    store.save_ui(body["ui"])
                self._send(200, plaene(body.get("basket", ...), body.get("overrides"), w, body.get("ui")))
            elif path == "/api/settings":
                self._send(200, {"settings": store.save_settings(body)})
            elif path == "/api/keys":
                from . import sgdb
                if body.get("sgdb_key") and not sgdb.key_ok(str(body["sgdb_key"]).strip()):
                    self._send(400, {"error": "SteamGridDB: den API-Schlüssel aus den Einstellungen bei steamgriddb.com einfügen (Buchstaben und Ziffern)"})
                    return
                self._send(200, {"keys": store.keys_view(store.save_keys(body))})
            elif path == "/api/ui":
                self._send(200, {"ui": store.save_ui(body)})
            elif path == "/api/import":
                # Erst den heutigen Stand sichern (1.7.65), dann übernehmen
                sicherung.machen("vor-einlesen")
                sicherung.einlesen(body)
                self._send(200, {"ok": True})
            elif path == "/api/bought":
                slugs = [str(x) for x in (body.get("slugs") or [])][:200]
                entry = {"at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                         "code": str(body.get("code") or ""), "slugs": slugs,
                         "titles": [str(x) for x in (body.get("titles") or [])][:200],
                         "cost": _num(body.get("cost")), "de": _num(body.get("de")),
                         "games": _num(body.get("games")),
                         "rest": _num(body.get("rest")), "currency": str(body.get("currency") or "")}
                self._send(200, {"purchases": store.record_purchase(entry)})
            elif path == "/api/bought/undo":
                self._send(200, {"purchases": store.undo_purchase()})
            elif path == "/api/jp_langs":
                try:
                    res = sync.import_jp_langs(str(body.get("text") or ""))
                except RuntimeError as e:
                    self._send(409, {"error": str(e)})
                    return
                d = store.load_data()
                self._send(200, dict(res, lang_todo=planner.lang_todo(d, store.load_settings()), jp_name_ids=planner.jp_name_ids(d)))
            elif path == "/api/eshop_history":
                res = sync.import_eshop_history(str(body.get("text") or ""))
                self._send(200, dict(res, eshop=planner.eshop_matches(store.load_data())["rows"]))
            elif path == "/api/eshop_history/pick":
                store.pick_eshop_history(str(body.get("key") or ""), str(body.get("slug") or ""))
                self._send(200, {"eshop": planner.eshop_matches(store.load_data())["rows"]})
            elif path == "/api/leistung":
                betrieb.starten(self.server.server_port)
                self._send(200, betrieb.ansicht())
            elif path == "/api/melden/einstellen":
                self._send(200, melden.einstellen(body, bool(w.geraet)))
            elif path == "/api/melden/test":
                self._send(200, melden.test())
            elif path == "/api/diag":
                # POST (0.99.1): Der Verbindungstest fragt Quellen ab; eine fremde Seite soll ihn
                # nicht über ein Bild auslösen können
                self._send(200, {"lines": sync.diagnose()})
            elif path == "/api/sync":
                self._send(200, {"started": sync.start_sync(by_hand=True)})
            else:
                self._send(404, {"error": "nicht gefunden"})
        except ValueError as e:
            self._send(400, {"error": str(e)})      # Eingabefehler: Text für dich gedacht
        except Exception as e:
            self._fail(path, e)

    def _fail(self, path, e):
        """Unerwarteter Fehler (0.82): Einzelheiten ins Protokoll des Containers, an den Browser
        nur die Art des Fehlers, keine Pfade oder Innereien des Servers."""
        print(f"Fehler bei {path}:", file=sys.stderr)
        traceback.print_exception(e, file=sys.stderr)
        self._send(500, {"error": f"Interner Fehler ({type(e).__name__}), Einzelheiten im Protokoll des Containers"})


def main():
    port = int(os.environ.get("PORT", "8787"))
    global _scheduler
    if os.environ.get("NO_SCHEDULER") != "1":
        _scheduler = threading.Thread(target=sync.scheduler, daemon=True)
        _scheduler.start()
    srv = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print(zugang.start_text(), flush=True)
    melden.beim_start()                 # nach dem Verbinden mit dem gemeinsamen Ordner
    print(f"eShop-Kompass läuft auf Port {port}", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
