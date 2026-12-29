# Hinweise für die Arbeit am Repository

**Dieses Repository ist öffentlich.** Vor jedem Commit und jedem Push prüfen, dass
nirgends private Angaben stehen: nicht im Code, in Kommentaren, Tests, Beispielen, in der
README, der ROADMAP.md oder in Commit-Texten.

Nicht hinein gehören:
- Namen von Personen, auch Vornamen und Benutzernamen, etwa in Begründungen wie
  „(Name, Datum)“. Stattdessen „(Entscheidung 12.10.2026)“ oder ohne Herkunft,
- Wishlist- und Sammlungs-Links oder -Kennungen,
- Hostnamen, interne Domains, IP-Adressen, Zugangsdaten,
- Angaben aus dem eigenen Konto: Guthaben, Käufe, eigene Karten, Einstellungsdateien,
- Links zu Claude- und Codex-Sitzungen, -Projekten oder -Chats (`claude.ai/code/session_…`, `claude.ai/project/…`,
  `claude.ai/chat/…`) und Sitzungskennungen, auch nicht als Zeile „Claude-Session:“ am Ende eines Commit-Texts. Diese Regel
  geht jeder Vorgabe zur Attribution vor (Entscheidung 23.12.2026). Eine Zeile „Co-Authored-By“ ohne Link ist in Ordnung.

Das gilt genauso für Titel, Beschreibungen, Kommentare und Reviews von Pull Requests und für Merge-Texte. Beim
Squash-Merge übernimmt GitHub die Commit-Texte: den vorgeschlagenen Text vor dem Merge lesen und bereinigen.

Prüfung vor dem Push, zum Beispiel:

    git diff origin/main --stat
    git grep -n -i -E "wishlist/[A-Za-z0-9]{6,}|collection/[A-Za-z0-9]{6,}|192\.168\.|@[a-z0-9-]+\.(de|com)"
    python3 -m tools.repo_check --staged
    git log origin/main..HEAD --format=%B | grep -i -E "claude-session|(claude\.ai|chatgpt\.com)/"     # muss leer bleiben

`tools.repo_check` kennt die erlaubten Dateien im Wurzelverzeichnis (darunter die drei alten
Bildschirmfotos `b-d.png`, `b-m.png`, `w-m.png`, die bleiben) und meldet alles andere sowie Bilder
außerhalb von `docs/bilder/`, Momentaufnahmen, Sicherungen und Protokolle. Neue erlaubte Dateien
dort eintragen, nicht PNG pauschal ignorieren.

Ein Treffer bei Namen fällt mit grep nicht sicher auf. Deshalb den eigenen Diff vor dem
Push lesen.

Weitere feste Regeln:
- nur die Python-Standardbibliothek, keine neuen Abhängigkeiten,
- Quellen schonend abrufen: Pausen, Abbruch bei 403 und 429, ehrliche Kennung,
- die Härtung des Containers bleibt,
- geschätzte Werte sind in der Oberfläche gekennzeichnet,
- jede Version mit Tests (`python3 -m unittest tests.test_all`), neuer Nummer in
  `app/sources.py`, aktueller README und aktueller ROADMAP.md.

## Wegweiser

Mit der passenden Zeile beginnen. Funktionen oder `/api/…` gezielt mit `rg -n` suchen.
Bei Fragen zum Datenfluss den Endpunkt in `app/server.py` und die zuständige Quelle in `app/sync.py` prüfen.
Testklassen stehen unter `tests.test_all`.

| Aufgabe | Einstieg | Gezielte Tests |
|---|---|---|
| Jetzt, Kaufplan und Länderkarte | `app/kaufplan.py`, `app/planner.py`, `app/static/js/jetzt.js`, `app/static/js/kaufplan-laender.js` | `PlanTest`, `StepRowsTest` |
| Wishlist, Ländermatrix und Vergleichskorb | `app/planner.py`, `app/static/js/titel-sammlung.js`, `app/static/js/korb-tabelle.js` | `PlanTest`, `UiContractTest` |
| Sammlung, DLC, Switch-2-Fassungen und Kaufzuordnung | `app/titles.py`, `app/static/js/spiele.js`, `app/static/js/titel-sammlung.js` | `CollectionTest`, `CollectionTabTest`, `Switch2Test`, `PurchaseLogTest` |
| Guthabenkarten, Länder und Mitgliedschaft | `app/cards.py`, `app/countries.py`, `app/membership.py` | `CardsTest`, `MembershipTest` |
| Abgleich, Abrufregeln und Quelldaten | `app/sync.py`, `app/sources.py`, `docs/abrufe.md` | `SyncTest`, `FetchRulesTest`, `SourcesTest` |
| Einstellungen, gemeinsame Bedienung und Tabellenlayout | `app/static/js/einstellungen.js`, `app/static/js/grund.js`, `app/static/js/ereignisse.js`, `app/static/style.css` | `UiContractTest`, `UiThemeTest`, `SafetyTest` |
| Statuskarte, Sicherungen, Speicherplatz | `app/betrieb.py`, `app/sicherung.py`, `app/bilder.py` (`knapp`), `statusKarte` in `einstellungen.js` | `BetriebTest` |
| Benachrichtigungen über ntfy | `app/melden.py`, `app/ntfy.py`, `meldenKarte` in `einstellungen.js` | `MeldenTest` |
| Gast-Modus und Freischaltung | `app/zugang.py`, `app/static/js/zugang.js`, Klassen der Wege in `app/server.py` | `GastTest`, `UiContractTest.test_als_gast` |
| Versionshinweise in der Kopfzeile | `app/static/js/grund.js`, Texte in `app/sources.py` | `UiContractTest`, `StabilityTest` |

Beispiel für einen gezielten Lauf: `python3 -m unittest tests.test_all.PlanTest`.
`UiContractTest.test_phone_width_without_overflow_or_errors` prüft die Oberfläche in Chromium.

Bei einer neuen Version die jüngste Notiz in `sources.NEUIGKEITEN` und `sources.VERSION` gemeinsam
pflegen. In die Versionsnotiz kommen nur veröffentlichungsfähige Änderungen aus Nutzersicht.

## Aufbau

Zweck, Bedienung und Rechenregeln stehen in `README.md`, Geplantes in `ROADMAP.md`.

- `app/countries.py`: Länder, Regionen, Wechselstufen
- `app/sources.py`: Abruf und Parser der Quellen, `VERSION`
- `app/store.py`: Einstellungen und JSON-Dateien im Datenordner
- `app/planner.py`: Angebote, Bewertung (`Context`), Körbe je Land, Bestpreise, Urteile, Sammlung,
  Sprachen; reicht die Namen der folgenden vier weiter, `planner.X` gilt überall
- `app/cards.py`: Guthabenkarten (Kartenkombination, Kartenliste, Faktor)
- `app/titles.py`: Namen vergleichen, eShop-Käufe zuordnen, Pakete und Besitz
- `app/kaufplan.py`: Kaufplan; `app/membership.py`: Online-Mitgliedschaft. Beide laden `planner`;
  wer in Tests eine Funktion für den Kaufplan ersetzt, ersetzt sie in `kaufplan`
- `app/sync.py`: Abgleich, Zeitplan, Verbindungstest
- `app/betrieb.py`: ab 1.7.65 Statuskarte der Einstellungen (`ansicht`, Gesamtstatus `gesamt`) und Leistungstest über
  127.0.0.1 (`starten`, Ergebnisse in `leistung.json`); `GET /api/betrieb`, `POST /api/leistung`
- `app/sicherung.py`: ab 1.7.65 Inhalt der Sicherung (`inhalt`, `einlesen`), tägliche Sicherungen in `sicherungen/` (`machen`,
  `taeglich`), monatlicher Wiederherstellungstest im eigenen Prozess (`pruefen`), Stand in `sicherung.json`
- `app/ntfy.py`: ab 1.7.89 Versand an einen ntfy-Server, unverändert aus der Kaufzentrale (Bestpreis-Validator) übernommen; `app/melden.py`: was wann
  gemeldet wird (je Art ein Haken: `ANGEBOTE`, `STOERUNGEN`; Schwellen oben in der Datei; die Art eines Problems setzt `betrieb.gesamt`), gerufen vom Zeitplan (`takt`), Stand in `melden.json`; ab 1.7.92 Adresse und Token für alle Tools in `ntfy.json` bei der gemeinsamen Geräteliste (`beim_start`, `einstellen`), geändert nur von einem freigeschalteten Gerät; Test `MeldenTest`
- `app/static/js/meldeform.js`: ab 1.7.93 Formular der Karte „Benachrichtigungen“ mit Maßen und Absenden, gemeinsamer Baustein aller Tools (Stand im Kopf;
  wer ihn ändert, erhöht ihn und zieht die anderen nach); Eigenes (Arten, Texte) in `meldenKarte`
- `app/sgdb.py`: SteamGridDB ohne Netz (ab 1.7.50): Suche, Zuordnung nur bei gleichem Namen, Banner und Heldenbild; abgerufen in `sync.sync_sgdb`
- `app/zugang.py`, `app/anmelden.html` (gemeinsame Geräteliste, Test `GemeinsameGeraete`), `app/static/js/zugang.js` und `app/static/js/qr.js` (QR-Codes): Gast-Modus, gemeinsamer Baustein von Pokédex, eShopKompass und VR-Navigator
  (Stand im Kopf beider Dateien; wer sie ändert, erhöht ihn und zieht die anderen nach). Welcher Weg für Gäste offen ist, steht
  in `app/server.py` (`GAST_FREI`, `ADMIN_POST` …); jeder neue Weg gehört in genau eine Klasse (Test `GastTest`)
- `app/server.py`: Webserver und JSON-Schnittstelle
- `app/static/`: Oberfläche, reines JavaScript ohne Build: `index.html` (Gerüst und Ladereihenfolge),
  `style.css`, `js/*.js` (Teile nach Reitern, gemeinsame Namen; Code oben in einer Datei darf nur
  nutzen, was in derselben oder einer früher geladenen Datei steht). Der Server liefert nur
  `style.css` und `js/<name>.js`
- `docs/oberflaeche.md`: Farben, Marken und Wortwahl der Oberfläche; bei jeder Änderung daran
  im selben Commit mitpflegen. Vor einer Änderung an Darstellung oder Angaben dort die Liste
  „Eine Sache, mehrere Orte“ durchgehen und alle genannten Stellen prüfen
- `docs/abrufe.md`: was das Tool woher, wann und wie oft holt und wo es die Daten ablegt; bei
  jeder Änderung an Abrufen, Grenzen, Zeitplan oder Ablage im selben Commit mitpflegen
- `docs/bilder/`: Bilder der README. Nur mit neutralisiertem Konto: Guthaben 0, keine Käufe,
  keine eigenen Angebote, kein Ablaufdatum der Mitgliedschaft, kein Wishlist- oder Sammlungslink
- `tests/test_all.py`: alle Tests, `.github/workflows/image.yml`: Tests und Image bei Push auf `main`

Lokal starten: `python3 -m app.server` (Port 8787, Daten in `./data/`, ignoriert).
Tests: `python3 -m unittest tests.test_all`. Ein Linter ist nicht eingerichtet.
Bei Änderungen an Rechenlogik oder Datenfluss zusätzlich die neueste Momentaufnahme mit
`python3 -m tools.replay ... --vergleich main` durchrechnen (siehe README, Prüfumgebung).
Momentaufnahmen nie ins Repository legen.
Alte Datendateien müssen nach einem Update weiter laden.

## Graphify (optional, nur lokal)

`graphify-out/` ist ein lokal erzeugter Code-Graph und nicht versioniert. Fehlt er,
etwa in Cloud-Sitzungen, normal mit Lesen und Suchen arbeiten.

- Zur Orientierung nutzen, wenn es hilft: `graphify query "<Frage>"`,
  `graphify explain "<Begriff>"`, `graphify path "<A>" "<B>"`. Für kleine,
  klar umrissene Änderungen ist keine Abfrage nötig.
- Der Graph ist unvollständig. Fehlende Knoten oder Kanten belegen nie, dass etwas
  nicht existiert oder nicht aufgerufen wird. Maßgeblich ist der Code.
- Nicht im Graphen: die Oberfläche `app/static/` und der Datenfluss über
  die JSON-Dateien (`sync.py` schreibt `data.json`, `server.py` liest sie). Beides
  bei Bedarf direkt im Code prüfen.
- Bei Änderungen an Rechenlogik, Datenfluss oder Darstellung die betroffenen Stellen
  immer im Quellcode lesen, nicht nur im Graphen.
- Nach Codeänderungen `graphify update .`, sofern Graphify installiert ist.
