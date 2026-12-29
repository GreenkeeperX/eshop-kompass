# eShop-Kompass

Vergleicht die Titel deiner DekuDeals-Wishlist über mehrere Nintendo-eShops,
rechnet in Euro um und schnürt je Land das günstigste Paket inklusive
Guthabenkarten, Rest und Füllartikeln.

**Neu in 1.7.61 bis 1.7.64:** Gast-Modus. Eingeschaltet ändern nur noch freigeschaltete Geräte etwas, alle anderen sehen und
rechnen ([Gast-Modus](#gast-modus)). Weitere Geräte schaltest du per QR-Code, Link oder Kurzcode frei.
Bricht beim Laden die Verbindung ab, lädt die Seite sich selbst neu, statt leer zu bleiben.

**Neu in 1.7.40 bis 1.7.60:** Wishlist und Sammlung · Spiele zeigen Bilder: Rechts in der Leiste wählst du
zwischen Liste, Vorschau, Kacheln und Plakat. Fährst du mit der Maus über einen Namen, zeigt eine Karte
Bild, Preis, Spieler, Genres und Beschreibung, auch in Tabelle, Korb, Kaufplan und bei den DLC. Die Karte
hebt sich mit leicht getöntem Hintergrund und grauem Rahmen ab. Bilder in anderem Format als 2:1 erscheinen ganz. Die Flächen haben dieselben Farben wie im VR-Navigator.
In den Einzelheiten blätterst du durch die Szenen des eShops (aus titledb), mit Großansicht und „Trailer suchen“.
Kacheln, Plakat und Hoverkarte laden verkleinerte Kopien der großen Bilder, die der Browser einmal selbst rechnet (ab 1.7.52).
In Kacheln und Plakat der Spiele stehen Zusatzangaben oben rechts im Bild (ab 1.7.56), Metacritic im Plakat unten rechts und in den Kacheln unter dem Bild.
Im Zustand der Quellen steht bei einem Problem, wann die Quelle zuletzt erfolgreich war (ab 1.7.53).

![Reiter Jetzt: Kaufplan mit einem Schritt je Land](docs/bilder/jetzt.jpg)

<details>
<summary>Weitere Ansichten (Version 1.1.15, Darkmode)</summary>

Die Bilder zeigen echte Preise und eine echte Wishlist; Konto, Guthaben, Käufe und eigene
Angebote sind neutralisiert.

**Wishlist** mit DLC beim Spiel, Urteil und Alternative:

![Reiter Wishlist als Liste](docs/bilder/wishlist.jpg)

**Einzelheiten** eines Titels mit Rechnung, Preis in allen Ländern und Angebotsrhythmus:

![Einzelheiten eines Titels](docs/bilder/wishlist-einzelheiten.jpg)

**Tabelle** aller Länder, nach Wechselstufe geordnet:

![Wishlist als Tabelle aller Länder](docs/bilder/wishlist-tabelle.jpg)

**Sammlung** mit fehlenden DLC, Preis und Urteil:

![Reiter Sammlung](docs/bilder/sammlung.jpg)

**Am Handy:**

<img src="docs/bilder/handy.jpg" alt="Reiter Jetzt am Handy" width="390">

</details>

Diese Anleitung hat drei Teile: die **Kurzanleitung** für den Alltag, **Begriffe und
Regeln**, nach denen das Tool rechnet, und **Nachschlagen** je Reiter. Am Ende stehen
Betrieb, Abrufe und Prüfung. Was wann dazukam, steht in der Git-Geschichte, Geplantes in
der [ROADMAP](ROADMAP.md).

**Version 1.0** (20.10.2026) bringt keine neuen Funktionen, sondern heißt: geprüft, robust,
vollständig beschrieben. Vor 1.0 liefen Prüfungen zu Rechnung, Daten, Abrufen, Sicherheit,
Oberfläche und Doku. Seither gilt:

- Jede Rechenregel dieser Anleitung ist durch einen Test belegt, die Zeilen eines Schritts ergeben
  auf den Cent die Summe, und Schätzwerte tragen „≈“ oder „ca.“.
- Ein leerer Datenordner und alte Datenstände starten ohne Fehler. Kaputte Dateien bleiben als
  `<name>.kaputt-<Zeit>` liegen und werden gemeldet, und eine Sicherung lässt sich vollständig
  zurückspielen.
- Fremde Texte können in der Oberfläche keinen Code ausführen. Der Server nimmt nur begrenzte
  JSON-Anfragen an und antwortet nur unter bekannten Adressen (siehe Betrieb). Der Container
  bleibt gehärtet.
- Fällt eine Quelle aus, rechnet das Tool mit dem Letzten weiter und sagt es. Es fragt dann nie
  häufiger nach, und ein Fehler in einem Schritt des Abgleichs hält die anderen nicht auf.
- Jede Ansicht folgt der Checkliste in [docs/oberflaeche.md](docs/oberflaeche.md) und ist am
  Handy ohne Seitwärtsrollen bedienbar. Schriftgrößen folgen ab 1.7.79 denselben Stufen wie im
  VR-Navigator.

## Kurzanleitung

### Starten

Jeder Push auf `main` lässt die Tests laufen und baut danach das Image. Es liegt unter
`ghcr.io/OWNER/eshop-kompass:latest`, zusätzlich mit der Versionsnummer (etwa `:0.66.0`) und
dem kurzen Commit als Tag. Die `docker-compose.yml` zeigt den Betrieb als unprivilegierter
Benutzer mit schreibgeschütztem Dateisystem.

    docker compose up -d

Danach `http://<server>:8787` öffnen. Ohne Docker: `python3 -m app.server` (Python 3.10+,
keine Zusatzpakete, Daten in `./data/`).

Ob der Dienst läuft, sagt `/healthz` (ab 1.7.32): 200 mit `"ok": true`, sonst 503 mit dem Grund
(Datenordner nicht beschreibbar, Zeitplan steht). Das Image prüft es jede Minute selbst
(`HEALTHCHECK`), Docker und Portainer zeigen den Container dann als „healthy“ oder „unhealthy“.

### Einrichten in fünf Schritten

1. **Wishlist:** Unter Einstellungen, Abgleich, DekuDeals, den Link deiner öffentlichen
   DekuDeals-Wishlist eintragen, auf Wunsch auch den deiner Sammlung.
2. **Länder:** Unter Einstellungen, Länder, die Länder einschalten, in denen du kaufen
   würdest, und je Land den Zahlweg wählen (Karte, Guthabenkarte oder das Günstigere).
3. **Guthabenkarten:** Für Länder ohne Kartenzahlung die Karten eintragen, die du kaufen
   kannst, mit Preis oder Link zum Shop (Format unter [Guthabenkarten](#guthabenkarten)).
4. **Gebühr:** Die Fremdwährungsgebühr deiner Kreditkarte eintragen (0 bei Karten ohne
   Auslandseinsatzentgelt).
5. **Konto:** Oben im Reiter Jetzt einstellen, in welchem Land dein Konto gerade steht und
   wie viel Guthaben dort liegt.

Der erste Abgleich startet von selbst. Er sucht je Titel die Nintendo-IDs, liest Sprachen und
Tiefstpreise und braucht dafür einige Minuten; was in einem Lauf nicht fertig wird, folgt beim
nächsten. Danach gleicht das Tool im eingestellten Abstand ab (Vorgabe 6 Stunden; ab 1.7.4 abschaltbar mit
dem Häkchen „automatisch alle … Stunden“, dann nur noch von Hand) und
zusätzlich fünf Minuten nach jedem Start, etwa nach einem Update. Lief der letzte Abgleich
vor weniger als 30 Minuten, entfällt der beim Start.

„Aktualisieren“ startet einen Abgleich von Hand. Der wartet nicht auf Ruhezeiten, die nur sagen,
dass vermutlich nichts Neues da ist (titledb einmal die Woche, Kartenpreise einmal am Tag; von
Hand liest er Karten neu, die älter als sechs Stunden sind; nach einer Sperre ruht ein Kartenshop sechs Stunden und bekommt danach nur so viele Seiten je Abgleich, wie zuletzt durchgingen). Was die Quellen schont, gilt immer:
die Pause nach einer Sperre, der Warteraum von Japan und die Zahl der Seiten je Abgleich. Das
Protokoll nennt am Ende, was übergangen wurde.

### Der tägliche Blick

1. **Jetzt** öffnen. Oben steht „Zu erledigen“: Sprachen, die du prüfen solltest, Karten
   ohne Preis, kostenlose DLC, die Verlängerung der Online-Mitgliedschaft. Jede Zeile
   springt an die richtige Stelle.
2. **Kaufplan** darunter lesen: welche Titel du jetzt in welchem Land kaufst, in welcher
   Reihenfolge, was es kostet und was als Rest bleibt.
3. Kaufen und am Land **„gekauft“** drücken. Das Tool stellt danach Konto und Guthaben selbst
   um und nimmt die Titel aus dem Plan.

Alles Weitere ist Nachschlagen: „Andere Länder“ an jedem Schritt, die Wishlist für Einzelheiten
und Verlauf, ihr Korb und die Länderkarten zum Durchspielen eigener Zusammenstellungen,
Sammlung für fehlende DLC.

## Begriffe und Regeln

### Preise

- **Einkaufspreis:** was du zahlst, in Euro, mit Steuer, Kurs, Guthabenkarten und Gebühr.
  Der Tooltip am Preis zeigt die Rechnung samt Stand des Wechselkurses.
- **Bestpreis:** der niedrigste Einkaufspreis der letzten 24 Monate in einem zählenden Land,
  mit deinem heutigen Einkaufsweg gerechnet. Normalpreise zählen mit.
- **Landestief:** der niedrigste Preis eines Landes in denselben 24 Monaten. Nur Auskunft,
  immer grau; entschieden wird am Bestpreis.
- **Am Bestpreis:** bis 2 % darüber. Eine Summe (ein Schritt, ein Land, der Kaufplan) heißt
  nur „am Bestpreis“, wenn jeder Titel darin es ist.
- **Typischer Angebotspreis:** der Median der Tiefstwerte vergangener Angebote, nur zur
  Information (siehe [Verlauf](#verlauf-und-typischer-angebotspreis)).
- Eurobeträge tragen immer das €-Zeichen. Beträge in Landeswährung stehen ohne Zeichen in
  Spalten mit der Währung im Kopf oder mit Kürzel daneben.

### Urteil

Das Urteil misst nur die Preisgüte des günstigsten zählenden Preises jetzt, mit oder ohne
Rabatt, mit denselben Grenzen für jedes Land:

- **kaufen:** Zielpreis erreicht, am Bestpreis (bis 2 % darüber) oder höchstens 0,50 € darüber,
- **gut:** bis 15 % oder höchstens 2 € darüber,
- **warten:** weiter weg.

**Kleinkram** (Bestpreis unter 2 €, unter Einstellungen, Regeln änderbar, 0 schaltet es ab): Für
ihn gilt die Euro-Grenze bei „kaufen“ nicht, nur die 2 %; 0,50 € wären bei 1 € schon 50 %. Im
Kaufplan macht er keine Guthabenkarte größer und kommt auch nie von selbst in einen Schritt
(ab 0.98): Er steht unter „Passt in den Rest“ zur Auswahl, sobald ein Schritt Rest lässt, und
unter „Wartet“ mit dem Grund „Kleinkram unter 2 €: kommt über „Passt in den Rest“ dazu“. Füllt er
in einem Land zusammen eine Karte bis auf höchstens 10 %, steht dort oben „reicht für eine
eigene Karte“ mit einem Knopf, der ihn in den Schritt nimmt. Mit Kreditkarte bezahlt, ändert sich nichts.

Ein dauerhaft günstiger Normalpreis am Bestpreis ist also „kaufen“ wie ein Angebot (der Grund
nennt dann „Normalpreis“), und ein teureres Angebot in einem anderen Land macht daraus kein
„warten“. Rabatt und Angebotsende stehen nur daneben. Die beiden Euro-Grenzen sind unter
Einstellungen, Regeln, änderbar.

„kein Urteil“ heißt: nirgends kaufbar, wo es zählt, oder der Bestpreis ist noch nicht
bekannt. Der Grund sagt, was Nintendo meldet: „noch nicht erschienen“, „nicht mehr im
Verkauf“, „im eShop nicht einzeln kaufbar“ (etwa nur im Abo wie N64-Spiele oder nur in einem
Paket), „nicht im eShop gefunden“ (keine Nintendo-Kennung) oder „kostenlos“.

„ohne Verlauf“ neben „kaufen“ oder „gut“ heißt: DekuDeals hat für den Titel noch keinen
Tiefstpreis geliefert, der Bestpreis stützt sich nur auf heutige Preise und die eigene
Aufzeichnung. Das Urteil gilt, ist aber weniger sicher. Nennt DekuDeals einen Tiefstpreis über
dem Normalpreis (etwa einer anderen Fassung), verwirft der Abgleich ihn und schreibt es ins
Protokoll. Als Tiefstpreis zählt nur ein Betrag mit Währung; andere Zahlen auf der Seite
nimmt das Tool nicht dafür (ab 1.0.5). Der Verbindungstest zeigt den gelesenen Abschnitt.

### Was zählt

Ein Angebot zählt für Bestpreis, Urteil und Kaufplan nur, wenn es dort wirklich zu bekommen
ist:

- **Sprache:** Gibt es in Deutschland eine deutsche Fassung, fallen Regionen ohne sie weg.
  Ist für eine Region unbekannt, ob es Deutsch gibt, bleibt das Angebot sichtbar
  („Sprache?“), zählt aber nicht. Mit der Sprachregel „nur warnen“ zählen solche Angebote mit.
- **Guthaben:** Ein Guthabenland ohne Karte mit Preis (weder eingetragen noch gelesen) zählt
  nicht: Dort ist Guthaben nicht zu bekommen, der Europreis wäre geraten. Die Angebote bleiben
  sichtbar („ohne Karte“).
- **Geschätzt:** Ein ≈ vor dem Preis heißt geschätzt. Geschätzte Werte entscheiden nichts.

### Wechsel und Stufen

Ob sich der Weg in ein Land lohnt, sagt getrennt vom Urteil die Zeile **Wechsel**. Jedes
Land hat eine Stufe:

- **leicht:** Kartenzahlung, kein Rest,
- **mittel:** Guthabenkarten, ein Rest verfällt beim Wechsel,
- **schwer:** Guthabenkarten, ein Wechsel mit Guthaben geht nur über den Support (Amerika:
  Guthaben muss vor dem Wechsel 0 sein).

**Wechselgewinn** ist, was dieselben Titel ohne diesen Wechsel kosten („sonst“: das
günstigste zählende Land gleicher oder leichterer Stufe oder das Land, in dem dein Konto
steht), minus was sie hier kosten. Ein Land lohnt sich, wenn der Gewinn die
Mindestersparnis seiner Stufe schafft (Einstellungen, Regeln). Das gilt auch für den Weg
zurück nach Deutschland, wenn dein Konto woanders steht. Ohne eingetragenes Kontoland gilt
Deutschland als Konto.

„Sonst“ rechnet der Plan auf zwei Arten und nimmt die günstigere: je Titel geschätzt und als
ganzes Paket mit Karten, Gebühr und Rest in einem anderen Land, wie „Andere Länder“ unter dem
Schritt. Ist ein Schritt als Paket in einem Land gleicher oder leichterer Stufe günstiger, das
noch kein Schritt ist, kommen seine Titel dorthin. So werfen sich fast gleich teure Länder nicht
gegenseitig aus dem Plan, bis ein teureres übrig bleibt.

### Rest

Ein Rest ist kein Verlust, solange du im Land bleibst. Folgt im Plan noch ein Wechsel,
verfällt er (Nintendo nimmt Guthaben nicht mit) und zählt dort als Kosten („Rest
verfällt“). Das gilt auch für Guthaben, das im Land deines Kontos liegt, wenn der Plan es
verlässt. Gewinn und Schwelle rechnen deshalb mit dem, was die Spiele selbst kosten
(„Spiele X €“). Vorhandenes Guthaben ist schon bezahlt, zählt aber zum Kurs mit.

Ab Werk blockiert ein Rest nirgends den Wechsel: Er geht auch mit Guthaben, über den
Support, und der Rest verfällt oder wartet auf den nächsten Wechsel dorthin. Wer es anders
will, setzt in den Einstellungen je Land „Rest blockiert“. So ein Land kommt nur als letzter
Schritt, höchstens eins je Plan; das schwächere fällt heraus („nur ein Land mit
blockierendem Rest je Plan“). Steht dein Konto in so einem Land und liegt dort Guthaben,
plant der Plan nur dort, nennt, was hineinpasst, und führt die übrigen Titel unter „Nicht im
Plan“ („Wechsel blockiert“), bis das Guthaben aufgebraucht ist oder der Support es löst.

### Guthabenkarten im Preis

Jeder Europreis eines Guthabenlandes rechnet mit den Karten, die du für genau diesen Betrag
kaufen würdest (die günstigste Kombination, die ihn deckt), anteilig. Für ein Spiel zu
60 MXN zählt also die 100er Karte, nicht der bessere Kurs einer 1000er. Im Paket teilen sich
die Titel die Karten: Die Zeilen eines Schritts zeigen, was du im Paket zahlst, auf den Cent so
verteilt, dass sie zusammen die Spiele des Schritts ergeben, auch wenn „das Günstigere“ das Paket
mit Kreditkarte zahlt (ab 0.99.3). Euro-Guthaben ohne Kartenpreis zählt zum Nennwert. Kaufst du einen Titel allein, brauchst du meist mehr Guthaben, als er
kostet; was das kostet, nennt der Tooltip als „allein gekauft“ mit Karten und Rest.

Den Preis einer Karte nimmt das Tool in dieser Reihenfolge:

1. den gelesenen Preis vom Link (scheitert ein Abruf, gilt der zuletzt gelesene bis zu
   14 Tage weiter, mit Datum),
2. deinen eingetragenen Preis,
3. bei Werten ohne Link Guthaben zum Kurs, bezahlt mit Kreditkarte.

Eine Karte mit Link, deren Preis noch nicht gelesen ist, rechnet nicht mit. Gibt es für keine
Karte einen Preis, ist der Europreis geschätzt (Kurs plus der Wert unter Gebühren, Erweitert):
Er entscheidet nichts, „das Günstigere“ nimmt dann die Kreditkarte, und „Zu erledigen“ nennt
das Land. Auch Kartenzahlung ist eine Näherung (Mittelkurs plus Fremdwährungsgebühr), die
Bank rechnet mit ihrem eigenen Kurs.

**„Das Günstigere“** vergleicht für den ganzen Korb eines Lands, was du heute zahlst: Kreditkarte
gegen die günstigste Kartenkombination, deren Rest eingerechnet (Entscheidung 20.10.2026). Bleibt
mit Guthabenkarten viel Rest, kann die Kreditkarte gewinnen, obwohl die Spiele mit Karten etwas
günstiger wären; der Rest wäre erst beim nächsten Kauf im selben Land etwas wert.

**Faktor:** Preis einer Guthabenkarte in Euro geteilt durch ihren Wert zum Mittelkurs. 1,00
heißt zum Kurs, 1,08 heißt 8 % teurer, 0,85 heißt: 100 € Guthaben kosten 85 €. „Das
Günstigere“ nimmt Guthabenkarten nur, wenn sie weniger kosten als die Kreditkarte. Bewertet
wird der Faktor je nach Land (Entscheidung 13.10.2026):

- **Kreditkarte möglich** („das Günstigere“, „Karte“): gegen den Faktor der Kreditkarte
  (1 plus Fremdwährungsgebühr): „günstiger als Kreditkarte“ oder „teurer als Kreditkarte,
  nicht genutzt“.
- **Nur Guthaben** (Amerika, Australien): gegen den besten Faktor derselben Karte in den
  letzten 90 Tagen. Am Bestwert Top, bis 2 % darüber gut, bis 5 % okay, darüber teuer. Das
  Tool merkt sich dafür je Karten-Link einen Faktor am Tag (den niedrigsten). Bis der Verlauf
  zwei Wochen umfasst, steht grau „Bewertung ab“ mit dem Tag, ab dem verglichen wird.
- **Euro-Guthaben** („Deutschland (Guthaben)“): feste Stufen, Top bis 0,81, gut bis 0,83, okay
  bis 0,86, darüber teuer; einstellbar unter Gebühren, Erweitert.

Liegt Guthaben in einem reinen Guthabenland gerade über „okay“, zeigt der Schritt im Kaufplan
„Guthaben teuer“: Drängen die Titel nicht, lohnt Warten eher wegen des Guthabens.

**Servicegebühr:** Die Servicegebühr eines Kartenshops (Vorgabe 0,40 € plus 7,75 % je
Bestellung) steckt in jeder gelesenen Karte, denn die Seite zeigt den Preis ohne sie. Besteht
ein Paket aus mehreren Karten, zählt der feste Teil nur einmal. Von Hand eingetragene Preise
bleiben, wie du sie einträgst. Cashback des Shops steht nicht in den Preisen; mit „Mögliches
Cashback“ unter Einstellungen markiert die Titelliste mit ✱, wo es ein Angebot zum Bestpreis
machen könnte.

### Eigene Angebote (Codes)

Angebote außerhalb des eShops, etwa Codes bei Amazon Japan, trägst du bei einem Titel (in
seinen Einzelheiten unter „Eigene Angebote“) oder bei der Online-Mitgliedschaft ein: Land,
Preis in Landeswährung, Quelle und auf Wunsch ein Link. Der Preis gilt als Endpreis, ohne
Steuer obendrauf.

- Bezahlt wird ein Code mit Kreditkarte zum Mittelkurs plus Gebühr, in einem Euro-Land genau
  zum Betrag, nie zum Faktor der Guthabenkarten. Eingelöst wird er im Konto des Landes.
- Ist er günstiger als der eShop dort, tritt er an dessen Stelle: Er zählt für Bestpreis,
  Urteil, Korb und Kaufplan wie jedes Angebot, trägt die Marke der Quelle („Amazon“), und sein
  Preis verlinkt den Händler. Die Sprachregel gilt wie für den eShop des Landes.
- Im Kaufplan läuft er nicht über Guthaben, also ohne Karten und Rest; die Kosten nennen ihn
  eigens. Als Füllartikel für einen Rest erscheint er deshalb nie.
- Mit Link liest der Abgleich den Preis einmal am Tag selbst (bei Amazon das Hauptangebot der
  Produktseite). Zeigt der Shop eine Prüfseite (Captcha), wird sie nicht umgangen; dann gilt
  dein eingetragener Preis.
- **Plausibilität:** Ein gelesener Preis gilt nur in der Währung des Landes und höchstens 40 %
  von deinem eingetragenen entfernt. Sonst gilt dein Preis, und neben dem Angebot steht
  violett, was der Link liefert („Link zeigt 12,34 €“, „Link liest 1.000 ¥, passt nicht“): ein
  Hinweis auf einen falschen Link oder Tippfehler. Amazon zeigt Besuchern aus Deutschland
  umgerechnete Europreise; das Tool wählt deshalb über die Währungswahl der Seite (Cookie) die
  Landeswährung und erkennt die Währung am Preis.

### DLC und Regionen

Ein DLC gilt nur in der Region, in der du das Hauptspiel hast. Ob ein DLC aus Japan oder
Amerika zu deinem Spiel aus Europa passt, hängt an der Programm-ID, nicht am Shop: Die meisten
Spiele haben weltweit eine, dann passt auch der DLC von dort. Der Abgleich vergleicht dafür die
Programm-IDs des DLC in titledb (Europa gegen Japan und Amerika). Nur bei einer eigenen
Fassung in der Region steht das violette „DLC“ hinter dem Land (in Tabellen ein violetter
Strich am linken Zellrand); ungeprüft steht ein gestricheltes „DLC?“. Am Rechnen ändert die
Marke nichts.

### Besitz und Pakete

Was du hast, rechnet das Tool jedes Mal neu aus deiner DekuDeals-Sammlung, dem gelesenen
Kaufverlauf, deinen Haken und den Verbindungen der Pakete. Gekauftes und Vorhandenes fällt aus
dem Kaufplan, auch solange es noch auf der Wishlist steht.

Wer ein Paket hat (Editionen, Season und Expansion Passes, DLC-Bundles), hat seine Teile,
auch über mehrere Stufen (Edition → Pass → DLC), nur abwärts: Ein Teil macht nie das Paket.
Die Verbindungen kommen aus den Abschnitten „Contains“ (Paketseite) und „Included In“ (Seite
eines Teils) bei DekuDeals und werden gespeichert. Neue Verbindungen gelten sofort, eine
Verbindung fällt erst weg, wenn sie zweimal hintereinander fehlt; fehlt ein Abschnitt ganz,
ändert sich nichts. Änderungen nennt das Protokoll.

Ab 1.7.20 erschließt das Tool fehlende Teile einer Edition aus dem Namen (Entscheidung 02.11.2026):
Heißt ein Paket „Spiel: X Edition“, und hat das Spiel einen DLC „X Upgrade Pack“, zählt der als Teil
der Edition, auch wenn DekuDeals auf der Seite der Edition nur das Spiel nennt. Das gilt für den
Vergleich Paket gegen Einzelkauf (dort mit „(vermutlich)“ und Tooltip) und für den Besitz. Stimmt es
nicht, hebt „stimmt nicht“ beim DLC es auf wie jeden anderen Teil.

### Farben und Zeichen

Die Farben haben je eine Bedeutung: Grün fürs Urteil und für Positives (Ersparnis,
vollständig), Gold (★, Umrandung) nur für den Bestpreis, Violett heißt prüfen, Rot heißt nein
oder teurer (Wechsel lohnt nicht, Rest blockiert, Betrag über dem Bestpreis). Rabatte stehen
dezent blau daneben. Das „?“ oben rechts öffnet die Legende mit allen Farben, Marken und
Begriffen; jede Spalte und jedes Feld erklärt sich außerdem im Tooltip. Die verbindlichen
Regeln für die Oberfläche stehen in [`docs/oberflaeche.md`](docs/oberflaeche.md).

## Nachschlagen

In breiten Listen bleiben die Spaltenköpfe unter der Kopfleiste sichtbar. Tabellen mit eigenem
Scrollkasten halten den Kopf beim senkrechten Scrollen im Kasten fest. Auf dem Handy behalten
als Karten dargestellte Listen die Beschriftung je Eintrag.

### Allgemein

Vier Reiter: Jetzt, Wishlist, Sammlung, Einstellungen, erst was ansteht, dann
die Wishlist zum Einkaufen, dann was du hast. Die Wishlist hat drei Ansichten: Liste,
Tabelle und Korb. Die Liste und Sammlung · Spiele zeigen auf Wunsch Bilder (ab 1.7.40, Symbole rechts in
der Leiste, je Seite gemerkt): Liste, Vorschau mit kleinem Bild, Kacheln und Plakat. DLC stehen in Kacheln
und Plakat darunter in der gewohnten Liste. Bilder kommen aus der Nintendo-Europa-Suche, der Abgleich
speichert sie im Datenordner; ohne Bild steht ein gezeichnetes Switch-Zeichen. Switch-2-Spiele haben dort
kein 2:1-Bild, dann nimmt das Tool das breite 16:9-Bild (ab 1.7.76); ein Paket ohne eigenes Bild zeigt das des
enthaltenen Spiels. Mit der Maus über einem
Namen erscheint eine Karte mit Bild und den wichtigsten Angaben. Die Länderkarten öffnen sich aus dem Kaufplan. Ein Klick auf den Namen oben links
lädt die Startseite neu.

- **Hell oder dunkel:** Der runde Knopf rechts vom „?“ zeigt die aktuelle Ansicht (System,
  Hell oder Dunkel); ein Klick öffnet die Auswahl. Vorgabe ist System, also wie das Gerät.
- **Kopfleiste:** Kopf und Reiter blenden sich beim Scrollen nach unten aus und beim
  Hochscrollen wieder ein. Auf dem Handy scrollt die Reiterleiste seitlich und blendet am Rand
  aus, solange weitere Reiter folgen.
- **Handy:** Die Titel im Kaufplan und auf den Länderkarten stehen als kleine Karten
  untereinander, der Einkaufspreis vorn; sortieren lassen sie sich dort nicht.
- **Sortieren:** Ein Klick auf einen Spaltenkopf sortiert aufsteigend, der zweite absteigend,
  der dritte stellt die gewohnte Reihenfolge wieder her; leere Werte stehen am Ende. Das geht in
  Titel-Liste und -Tabelle, in den Warenkörben von Kaufplan, Korb und Ländern, im Verlauf, in
  der Länderliste der Einstellungen, in der Sprachliste und bei der Online-Mitgliedschaft.
  Neu zeichnen lässt jede Tabelle dort stehen, wohin du gescrollt hast.
- **Tastatur:** Spaltenköpfe erreichst du mit Tab und sortierst mit Enter oder Leertaste. Legende
  und Preisverlauf öffnen mit dem Fokus auf „Schließen“, Esc schließt sie. Knöpfe, die nur ein
  Zeichen zeigen (+, ✓, ×, ↺, ✎), lesen Bildschirmleser mit ihrem Tooltip vor.
- **Suchen:** Jedes Suchfeld hat ein ×, Esc leert es ebenso. Gesucht wird ohne Akzente und
  Satzzeichen: „pokemon“ findet „Pokémon“.
- **Merken:** Die Ansicht (Reiter, Liste, Tabelle oder Korb, Raster oder Liste der Länder und deren
  Reihenfolge, Filter, aufgeklappte Kästen, Hell oder Dunkel) merkt sich der Browser. Korb,
  Auswahl, Zielpreise und Einstellungen speichert der Server.
- **Zahlen eingeben:** Beträge und Prozente nehmen Komma und Punkt.
- **Lesezeichen** (Käufe lesen, JP-Sprachen lesen): Webseiten dürfen selbst keine Lesezeichen
  anlegen. Den Knopf zieht man deshalb in die Lesezeichenleiste; „Code kopieren“ ist der Weg
  ohne Ziehen, auch am Handy (Lesezeichen anlegen, Code als Adresse einfügen). Beide geben ihr
  Ergebnis mit „Im eShop-Kompass übernehmen“ direkt ans Tool; die Textfelder zum Kopieren
  stehen eingeklappt unter „Geht das nicht?“. Ist ein angelegtes Lesezeichen älter als nötig,
  meldet das Tool es beim Übernehmen und am Knopf.

### Jetzt

**Konto:** oben, in welchem Land dein Konto steht und mit wie viel Guthaben, direkt änderbar.
Zur Wahl stehen Länder mit eigenem Shop; „Deutschland (Guthaben)“ ist dasselbe deutsche Konto
und steht deshalb nicht zur Wahl.

**Zu erledigen**, je Aufgabe eine kurze Zeile mit Sprung an die richtige Stelle (ab 1.7.30 klappbar,
zugeklappt nennt der Kopf die Zahl):

- ungeprüfte Sprachen, die etwas ändern würden (die Fassung wäre günstiger; alle offenen
  stehen unter Einstellungen, „Sprachen prüfen“),
- Länder ohne Guthabenkarte mit Preis, nach Ursache (keine eingetragen, keine vorrätig, keine
  mit Preis), und Kartenpreise, die älter als 30 Tage sind (ab 1.7.31 nur, wenn eine Karte von Hand eingetragene
  Werte nutzt, weil ihr Shop-Link seit 14 Tagen keinen Preis lieferte; ab 1.7.36 nie für Karten nur mit
  Wert, ohne Preis und ohne Link: Die rechnet das Tool bei jedem Abgleich zum Tageskurs plus Gebühr der eigenen Karte;
  ab 1.7.75 steht der Grund dabei, etwa „5 USD: noch kein Shop-Preis“ oder „seit 31 Tagen auffällig teuer“),
- fehlende DLC deiner Spiele, die gerade kostenlos sind (eingeklappt unter „welche“),
- ein Pass, der günstiger ist als seine fehlenden Teile, wenn Teile davon auf der Wishlist
  stehen, er selbst aber nicht (auf die Wishlist gesetzt, plant der Kaufplan ihn statt der
  Teile),
- „Käufe lesen“, wenn der letzte Lauf älter als 30 Tage ist und du seitdem gekauft hast
  (vermerkter Kauf oder größere DekuDeals-Sammlung),
- Käufe zuordnen, die einem Wishlist-Titel oder fehlenden DLC nur ähneln, und gekaufte Titel, die
  bei DekuDeals noch nachzutragen sind (siehe Einstellungen, Käufe aus dem eShop),
- 30 Tage vor Ablauf die Verlängerung der Online-Mitgliedschaft mit dem günstigsten Land; „Online-Mitgliedschaft“ und „ansehen“ springen zum Kasten. Nach einem vermerkten Kauf mit Mitgliedschaft steht dort stattdessen das neue Ablaufdatum zum Übernehmen. Im Kasten Online-Mitgliedschaft sind die verbleibenden Tage farbig: grün über 60 Tage, violett ab 60 und rot ab 14 Tagen.

**Kaufplan:** ein Gesamtvorschlag, welche Titel du jetzt in welchem Land kaufst. Kandidaten
sind die Titel mit dem Urteil „kaufen“, per Schalter auch „gut“. Jeder Titel geht ins Land, wo
er am wenigsten kostet. Ein Land bleibt nur im Plan, wenn sich der Wechsel lohnt (siehe
[Wechsel und Stufen](#wechsel-und-stufen)); sonst wandern seine Titel ins nächstbeste Land.
Sind sie dort kein Kauf mehr, stehen sie unter „Wartet“ (zugeklappt, direkt unter den
Schritten; bis 1.3 „Nicht im Plan“): jeder Titel genau einmal, nach Spiel, mit Urteil, günstigstem
Preis jetzt, Abstand zum Bestpreis und Angebotsende. Der Grund steht klein am Titel, etwa „Wechsel
nach Mexiko lohnt nicht: spart 1,52 €, lohnt ab 20,00 €“ mit Link zur Länderkarte, „Kleinkram unter
2 €“, „Lieber warten: …“, „von dir aus Brasilien genommen“ mit „zurück“, „nur ein Weg zur Switch 2“,
„steckt in …“ oder „nirgends kaufbar“. Oben filtern Knöpfe nach Grund, mit Zahl. „dazunehmen …“
nimmt einen Titel mit dem Preis dort in einen Schritt; geht das nirgends, steht dort „in keinem
Schritt“. Was der Plan in einem anderen Land kauft, steht hier nicht; dass ein anderes Land
günstiger wäre, sagt der Titel im Schritt und „Andere Länder“.
Nimmst du Titel in ein Land, in dem gerade kein Schritt kauft (etwa mit „In „Jetzt“ übernehmen“
im Korb), bekommt es einen Schritt, auch wenn sich der Wechsel nicht lohnt; die Karte sagt dann
„lohnt nicht“. Geht das nicht, etwa weil ein blockierender Rest den Plan in deinem Kontoland
hält, stehen die Titel als „übernommen, gerade nicht im Plan“ mit ×.
**Hinweise** stehen oben unter der Zusammenfassung, nur wenn es etwas gibt: „2 Angebote enden
bald“ für Angebote im Plan oder mit Urteil „kaufen“ oder „gut“, die in weniger als einer Woche
enden, und „Neu im Angebot“ für Wishlist-Titel, deren günstigstes Angebot vor höchstens drei Tagen
begann. Jede Zeile nennt die ersten drei Titel und „und n weitere“; ein Klick klappt sie auf und
zeigt alle im Raster von „Wartet“: Urteil, Einkaufspreis, Rabatt, Land, Abstand zum Bestpreis,
Ende, und „im Plan“ mit Schritt oder „dazunehmen …“. Unter „enden bald“ zeigt „Alle Angebote zeigen“
auf Wunsch auch alle übrigen Angebote der Wishlist, nach Enddatum; beim nächsten Aufklappen sind sie
wieder weg.

**Verweise in Schritten, Länderkarten und Korb:** Der Titelname öffnet seine Einzelheiten in der
Wishlist (wie in der Tabelle), „normal“ oder das Angebotsende öffnet den Preisverlauf (das genaue
Ende steht im Tooltip), der Einkaufspreis den eShop. DLC haben im eShop keine eigene feste Seite,
die das Tool kennt; ihr Einkaufspreis öffnet deshalb wie der Landespreis den Verlauf bei DekuDeals.

**Preisverlauf (ab 1.7.26, wie im VR-Navigator):** Das Fenster schließt mit dem ✕ oben rechts, das beim Scrollen
stehen bleibt, mit Esc oder einem Klick daneben. Die Tabelle hat die Spalte „überm Bestpreis“ (grün „am
Bestpreis“, sonst rot der Betrag). Unter „zuletzt“ stehen Rabatt und Preis des letzten Angebots; war es ein guter
Preis (höchstens 5 % über dem Bestpreis oder am Ziel), ist der Preis grün und der Rabatt blau. Das Land führt zum
Verlauf bei DekuDeals, der Preis jetzt in den eShop.
Ab 1.7.27 steht „jetzt“ am Bestpreis (bis 2 % darüber) grün und mit ★ wie in den Tabellen.

**Tooltips und Zeilen (ab 1.7.27, wie im VR-Navigator):** Stern, „überm Bestpreis“ und „am Bestpreis“ nennen im
Tooltip den Bestpreis selbst mit Land, den Preis jetzt und den Abstand. Die Zeile unter der Maus ist leicht
hinterlegt (nur mit Maus). Ein Klick in Mein Stand tauscht nur die Knöpfe und die Zeichen am Namen aus, die Tabelle
zuckt nicht mehr; die Zeichen sind etwas kräftiger und sitzen mittig zum Namen.
Ab 1.7.28 bleibt beim Aufklappen die angeklickte Zeile an ihrer Stelle, auch wenn darüber eine andere zuklappt, und
im Darkmode wird die Zeile unter der Maus dunkler statt heller.
Ab 1.7.29 steht nach einem Klick auf einen Spaltenkopf in „Sortieren“ die Spalte selbst mit Richtung („Jahr ▲“)
statt „nach Spalte“.

**Was wäre, wenn:** Das ✎ hinter einem Einkaufspreis (im Schritt und unter „Wartet“)
fragt nach einem angenommenen Preis in der Landeswährung, wie im Shop; vorgeschlagen ist der
Tiefstpreis dort aus den letzten 24 Monaten. Der Plan rechnet dann so, als gäbe es den Titel dort
zu diesem Preis, samt Urteil, Schritten und „Auf Null“. Angenommene Preise stehen violett mit
„angenommen“, oben nennt eine Zeile alle mit × und „alle verwerfen“. Sie gelten nur im Kaufplan,
bis du sie verwirfst; ein Schritt mit angenommenem Preis lässt sich nicht als gekauft vermerken.
Ein angenommener Preis unter der Grenze für Kleinkram macht den Titel zu Kleinkram, der dann
wie sonst auch auf „Passt in den Rest“ wartet.

Scheiterte der letzte Preisabruf in einem Land, steht oben „Preise nicht aktuell“ und an der
Karte „Preise vom …“; es gelten dann die alten Preise. Reihenfolge: zuerst das Land, in dem dein Konto steht (ohne Angabe
Deutschland), dann leicht, mittel, schwer, innerhalb einer Stufe nach Angebotsende. Ist heute
nichts auf „kaufen“, nennt die Seite die Angebote, die am nächsten am Bestpreis liegen.

Jeder Schritt ist eine Karte wie die Länderkarten (siehe dort) mit Preis, Wechsel, Rest und
der Tabelle der Titel. DLC mit gekürztem Namen tragen das Hauptspiel klein davor.

**Andere Länder:** Zugeklappt unter jedem Schritt steht, was dieselben Titel in den anderen
Ländern kosten, als Betrag über oder unter diesem Schritt, die günstigsten zuerst; Länder, in
denen Titel fehlen, folgen mit „ohne …“ und vergleichen nur die übrigen. Wie bei „Preis“ zählt,
was die Spiele kosten, ein Rest bleibt auf beiden Seiten Guthaben. Grün heißt günstiger: Dann
lohnt der Wechsel dorthin nicht, oder der Plan hat jeden Titel einzeln dem Land gegeben, in dem
er am wenigsten kostet, und im Paket teilen sich die Titel die Karten anders. Ein Klick auf ein
Land klappt die Titel des Schritts dort direkt darunter auf, als Karte mit Preis, Wechsel und
Rechnung; „Länderkarte von … öffnen“ führt zu seinem eigenen Korb.

**Eine Karte überall:** Schritt und Länderkarte haben dieselben Werkzeuge. Das × vor jedem Titel
nimmt ihn heraus: im Kaufplan nur aus diesem Schritt (der Plan rechnet neu, der Titel geht ins
nächstbeste Land oder wartet), auf der Länderkarte aus ihrem Korb. Herausgenommenes steht danach
unter der Tabelle („Herausgenommen: Titel jetzt in Polen zurück“), fällt ein ganzer Schritt weg,
unter „Wartet“; „zurück“ holt es wieder hinein, „zurücksetzen“ verwirft alles, was du an
einem Schritt geändert hast, „Plan zurücksetzen“ oben rechts das an allen Schritten (mit
„Rückgängig“). Darunter drei Zeilen Vorschläge: „Passt in den Rest“, „Passt dazu“
und „Weglassen spart“.

**Füllartikel:** Bleibt in einem Schritt ein Rest, stehen darunter Wishlist-Titel, die
hineinpassen, der kleinste verbleibende Rest zuerst, auch zwei Titel zusammen, wenn sie den
Rest besser füllen als jeder einzelne. Alles andere, was passt, steht im Auswahlfeld „alles, was
passt …“ mit dem, was danach bleibt. Das Urteil zählt dabei nicht; Titel aus der Sammlung,
gekaufte, kostenlose, DLC ohne Hauptspiel und eigene Angebote (die zahlt die Kreditkarte)
fehlen. Ein Klick nimmt den Titel in den Schritt (auf der Länderkarte in ihren Korb), er trägt
dann klein „dazugenommen“, das × nimmt ihn wieder heraus. Bleibt ein Rest und passt nichts, sagt
die Zeile das („nichts von deiner Wishlist …“), statt zu fehlen. Fehlende
DLC deiner Spiele, die nicht auf der Wishlist stehen, erscheinen dahinter: die zwei kleinsten als
Knopf, alle im selben Auswahlfeld „alles, was passt …“ unter „DLC deiner Spiele, nicht auf der
Wishlist“; ein Klick nimmt auch sie in den Schritt. Passt eine Online-Mitgliedschaft (nicht die Familie) in den Rest,
steht sie dort als Hinweis, mit ihrem eShop-Preis. Jeden anderen Wishlist-Titel, den es dort
gibt, nimmt „Titel dazunehmen …“ unter der Karte in den Schritt; steht er schon in einem anderen
Schritt, zieht er um (die Auswahl nennt „jetzt in …“), ebenso fehlende DLC deiner
Spiele, die nicht auf der Wishlist stehen, und jede Variante der Online-Mitgliedschaft (auch im
Korb; von selbst nimmt der Plan beides nie); „als Korb
vergleichen“ übernimmt die Titel des Schritts in den Korb. Nach „gekauft“ sind die
dazugenommenen Titel dieses Landes vergessen. Vor jeder Auswahl „Titel dazunehmen …“ und
„alles, was passt …“ (auch auf Länderkarten und im Korb) steht ein Suchfeld: Tippen zeigt nur die
Treffer als Liste darunter, Enter nimmt den ersten, Esc leert das Feld.

**Auf Null:** Stört ein Rest, weil er beim nächsten Wechsel verfällt, das Land „schwer“ ist (Amerika:
Wechsel nur mit 0) oder „Rest blockiert“ eingestellt ist, stehen darunter zwei klappbare Zeilen
(ab 1.1.0), etwa „Genau Null für 12,00 € mehr (statt 0,50 € Rest)“; aufgeklappt stehen die Titel da:

- **Genau Null:** der günstigste Weg, nach dem kein Cent Guthaben bleibt, auch mit weiteren
  Guthabenkarten, ohne Grenze (Entscheidung 20.10.2026). Die Zeile nennt, was das mehr kostet als der
  Schritt jetzt (Karten mit Karten), was sonst als Rest verfiele, die Titel mit Preis und wie viele davon
  am Bestpreis sind. Gibt es keinen Weg, sagt sie das. Genau 0 klappt oft erst mit einer weiteren Karte,
  weil Preise auf ,99 oder ,95 enden.
- **Fast Null:** höchstens 0,50 € Rest für höchstens 10 € mehr, nur wenn das günstiger ist als genau
  Null und eine Karte dazukommt (ohne Zuzahlung zeigt es „Passt in den Rest“), etwa „Fast Null für
  2,00 € mehr (Rest 0,01 € statt 0,50 €)“; beide Reste in derselben Einheit, der Betrag in
  Landeswährung im Tooltip der Zeile. Beide Grenzen stehen unter Regeln.

In Frage kommen dieselben Titel wie bei den Füllartikeln, das Urteil zählt nicht. Die Karten rechnet
derselbe Zahlweg wie der Schritt: Nach „alle dazunehmen“ steht genau das im Schritt. Bei gleichen
Kosten gewinnt der kleinere Rest, dann die kleinere Summe. Von selbst kommt nichts hinein.

**Passt dazu:** Ein Schritt und jede Länderkarte (der Korb je Land) schlagen bis zu zwei
Wishlist-Titel vor, die zusätzlich am meisten sparen, auch wenn etwas in den Rest passt; was in der Sammlung steht
oder im Plan als gekauft vermerkt ist, nicht (ab 1.7.73 sofort, ohne neuen Abgleich): Der Korb
wird größer und lässt einen neuen Rest (Titel aus „Passt in den Rest“ stehen nicht noch einmal da); **Weglassen spart** nennt bis zu zwei Titel,
ohne die der Kauf hier mehr spart, als sie anderswo kosten. „spart“ ist, was der Titel ohne den
Wechsel hierher kosten würde (im günstigsten zählenden Land gleicher oder leichterer Stufe oder im
Kontoland), minus dem, was der Kauf hier mit ihm mehr kostet. Der Aufpreis ist oft kleiner als der
Shop-Preis, weil die Guthabenkarten und der Rest einen Teil decken. Ein Klick nimmt ihn in den
Schritt. „spart“ rechnet mit heutigen Preisen. Vorgeschlagen werden nur Titel, die hier
höchstens „gut“ über ihrem Bestpreis liegen (bis 15 % oder bis zur Grenze „gut“ unter Regeln);
was heute spart, aber weit darüber liegt, wäre im nächsten Angebot günstiger. Klein hinter
„spart“ steht, ob der Titel am Bestpreis ist oder wie viel darüber („+x € über Bestpreis“).

**Gekauft:** „gekauft“ an einem Land vermerkt den Kauf im Kaufprotokoll
(`data/purchases.json`): Dein Konto steht danach dort, ein Rest bleibt dort als Guthaben,
Guthaben anderer Länder gilt als weg; die Rückfrage nennt es mit Land und Betrag. Gekaufte Titel verschwinden aus dem Plan. Unter
„Gekauft“ stehen die letzten fünf Käufe je in einer Zeile (Datum, Land, „n Titel“ zum Aufklappen,
bezahlt, statt … in DE, Rest); ab 1.7.80 führt jeder aufgeklappte Titel zu seinem Spiel in der
Sammlung (Ansicht „Spiele“, ein Paket zum enthaltenen Spiel, ein DLC zum Hauptspiel), was dort noch
fehlt, trägt grau „noch nicht in der Sammlung“. Die Ersparnis rechnet wie der Plan mit dem, was die Spiele
kosten. Darunter „Noch auf der Wishlist“: Gekauftes, das dort noch steht, mit Quelle (im Kaufplan
vermerkt, in deiner Sammlung, laut eShop-Kaufverlauf oder „steckt in …, das du schon hast“) und
„bei DekuDeals“ zum Entfernen. „letzten Kauf zurücknehmen“ stellt Land und Guthaben wieder her. „als Korb
vergleichen“ übernimmt die Titel in den gemeinsamen Korb.

**Online-Mitgliedschaft** (unter dem Kaufplan, zugeklappt; 30 Tage vor Ablauf offen): sechs
Varianten, 1 Monat, 3 Monate, 12 Monate, Erweiterungspaket, Familie und Erweiterungspaket
Familie (die beiden Familien nur zum Vergleich, kaufen kann, wer die Gruppe verwaltet). Oben
je Variante das beste Land mit Einkaufspreis, Preis je Monat und Shop-Preis; ein Klick wählt
eine Variante aus, sie gilt für Kopfzeile („ausgewählt“), Erinnerung und Länderliste. Die
Länderliste („Alle Länder für …“) ist zugeklappt: je aktivem Land der Einkaufspreis mit deinem Zahlweg wie
bei Spielen, je Monat, der Shop-Preis, Angebote und ob das Land dein Konto ist oder im
Kaufplan steht. Zeichen wie bei Titeln: ★ am Bestpreis der letzten 24 Monate, Preis grün nach
Urteil, Abstand zum Bestpreis rot; der Preis führt in den eShop des Landes, „DekuDeals“ zum
Preisverlauf. 1 Monat und Erweiterungspaket Familie führt DekuDeals nicht; ihren Tiefstpreis
zeichnet das Tool selbst auf, der Tooltip nennt, seit wann. Das Ablaufdatum trägst du im Kasten
ein. Vermerkst du einen Kaufplan-Schritt mit einer Variante als „gekauft“, schlägt „Zu erledigen“
das neue Datum vor (ab Ablauf, sonst ab dem Kauftag; 1 Monat zählt 30 Tage, 3 Monate 90,
12 Monate 365): „übernehmen“ oder „verwerfen“. Käufe aus dem eShop-Kaufverlauf zählen dafür
nicht, dort steht keine Laufzeit. Im Kasten trägst du auch weitere Angebote ein („Weiteres
Angebot eintragen“, siehe [Eigene Angebote](#eigene-angebote-codes)). In den Korb oder in einen
Kaufplan-Schritt kommt eine Variante über „Titel dazunehmen …“; von selbst nimmt der Plan sie
nie auf.

### Wishlist

**Liste:** eine Zeile je Wishlist-Titel mit Urteil, Einkaufspreis samt Land und Stufe,
Abstand zum Bestpreis und, wenn das beste Angebot in einem schweren Land liegt, der
Alternative in einem leichten oder mittleren Land. Steht der Titel im Kaufplan, zeigt die
Zeile den Preis im Land des Plans; ist er anderswo günstiger, steht dieses Land als
Alternative daneben. Unter dem Urteil steht, ob der Titel im Plan ist oder warum nicht.
Filter nach Urteil und Suche stehen oben, dazu eine Sortierung, auch nach Angebotsende. DLC
stehen direkt unter ihrem Spiel, eingerückt und ohne den Namen des Spiels davor; eine Ausgabe
des Spiels („+ Rayman Edition“) gilt dabei als das Spiel. Steht das Spiel nicht auf der Wishlist,
stehen seine DLC unter einer Kopfzeile mit seinem Namen, auch ein einzelner. Sortiert nach Preis, Abstand oder Angebotsende ist die Liste flach; ein DLC zeigt dann oben klein sein Spiel und darunter seinen Namen. In der gruppierten Liste steht unter dem Spielnamen, wie viele DLC es gibt und wie viele davon kaufen oder gut sind; ein Klick darauf klappt die DLC zu. Die beiden Symbole „alle aufklappen“ und „alle zuklappen“ in der Leiste vor Liste, Tabelle und Korb gelten für alle Gruppen (ab 1.7.82, vorher Textlinks im Kopf der Titelspalte).
**ohne DLC** (ab 1.1.8, neben den Urteilsfiltern) zeigt in Liste und Tabelle nur Spiele, für den
Überblick; die Zahlen an den Filtern zählen dann nur Spiele, unter der Liste steht „n DLC
ausgeblendet · zeigen“. Korb, Kaufplan und Sammlung zeigen DLC immer.

Ein Klick auf den Titel klappt die **Einzelheiten** auf:

- die Rechnung und alle Länder mit Preis, Stufe, Rabatt, Angebotsende, Abstand zum
  Bestpreis und Landestief (eine ungeprüfte Sprache lässt sich dort direkt bestätigen),
- Bestpreis, typischer Angebotspreis und die Ersparnis gegenüber dem nächstbesten zählenden
  Land (Deutschland steht nur zur Information daneben),
- Zielpreis (leer heißt: das Urteil misst am Bestpreis; „Bestpreis übernehmen“ setzt ihn),
- Eigene Angebote: grün „zählt“, grau „zählt nicht: der eShop ist dort günstiger“, mit Link
  dahinter der Stand der Prüfung,
- Pakete: Steht eine Komplett-Edition oder ein Paket auf der Wishlist, nennen die
  Einzelheiten die bekannten Teile und vergleichen den Paketpreis mit dem, was die fehlenden
  Teile einzeln jetzt kosten („Paket spart“ oder „einzeln günstiger“). Teile in deiner
  Sammlung zählen nicht („hättest du doppelt“). Ist nur ein Teil bekannt oder fehlt einem Teil
  der Preis, gibt es keinen Vergleich. Bei einem Titel steht außerdem, in welchen Paketen er
  steckt.
- Angebotsrhythmus je Land (siehe [Verlauf](#verlauf-und-typischer-angebotspreis)),
- Links zu DekuDeals, eShop-Prices und zum eigenen Verlauf.

**Switch 2:** Steht eine Nintendo Switch 2 Edition auf der Wishlist und die Switch-1-Fassung
in deiner Sammlung, trägt der Titel die Marke „Upgrade genügt“, und die Einzelheiten nennen
den Preis des Upgrade-Pakets und die Ersparnis gegenüber der Edition (wenn das Paket auf der
Wishlist steht). Ohne die Switch-1-Fassung vergleicht die Zeile „Spiel plus Paket“ mit der
Edition, sofern beides auf der Wishlist steht. Die Edition gehört zum Spiel, dessen Kürzel sie
bei DekuDeals um „nintendo-switch-2-edition“ verlängert; das Paket ist ein DLC dieses Spiels.
Der Kaufplan kauft nur einen Weg zur Switch 2: Hast du das Spiel, lässt er die Edition weg und
plant das Upgrade-Paket wie jeden Wishlist-Titel. Stehen Edition und Switch-1-Fassung beide
zum Kauf an, bleibt der günstigere Weg; ist der Preis des Pakets unbekannt, bleibt die
Edition. Was wegfällt, steht unter „Wartet“.

**Tabelle:** alle Titel mal alle Länder in Euro, Spalten nach Stufe gruppiert und darin nach
der Zahl der Bestpreise (im Spaltenkopf mit ★), wahlweise nur nach Bestpreisen oder nur nach
Stufe; Deutschland bleibt vorn, Länder, in denen gerade nichts zählt, am Ende. Angebote mit
dem Urteil „kaufen“ sind dunkelgrün hinterlegt, „gut“ hellgrün; gold umrandet ist das Land, in
dem es den Bestpreis gab. Jede Zelle hat zwei Zeilen wie im Korb: oben Preis und rot der
Abstand zum Bestpreis, darunter Rabatt und Marken. „Details“ zeigt in jeder Zelle Landestief, Angebotsende und Sprache.
Der Tooltip am roten Abstand nennt das Land mit dem Bestpreis und darunter die Tiefstpreise der Länder
der letzten 24 Monate, günstigste zuerst, mit dem Abstand dieses Preises dazu; die Rechnung des Preises
steht im Tooltip am Preis. Ein DLC steht wie in der Liste zweizeilig: klein das Spiel, darunter der DLC.
Die Tabelle füllt das Fenster und scrollt in sich, Kopfzeile, Titel- und Bestpreisspalte bleiben stehen.
„nur Angebote“ blendet auch Länder ohne Angebot aus. Ist ein Titel überall kostenlos oder
nirgends zu haben, steht statt lauter gleicher Zellen eine Zeile mit dem Grund. Ein Klick auf den
Preis öffnet den eShop des Lands (ab 0.99.4, wie überall), ohne eShop-Seite den Verlauf bei DekuDeals.

### Korb

Der Korb ist eine Ansicht der Wishlist, neben Liste und Tabelle; die Zahl am Knopf „Korb“ nennt
seine Titel. Ein gemeinsamer Korb, verglichen in allen Ländern: Titel als Zeilen, Länder als Spalten,
darunter Einkaufspreis, Preis, Wechsel und Rest wie auf den Länderkarten. Das günstigste Land
ist hervorgehoben, aber nur unter Ländern, die den ganzen Korb anbieten. „+“ in der Liste oder
vor dem Titel in der Tabelle legt einen Titel in den Korb, „✓“ nimmt ihn wieder heraus, „als Korb vergleichen“ auf einer Länderkarte übernimmt deren
Titel (der Kaufplan kauft in mehreren Ländern nacheinander und ist deshalb kein Korb).
„Korb leeren“ löst nur den gemeinsamen Korb auf. Die Länder stehen von leicht nach schwer,
darin vorn, wer mehr Titel anbietet und günstiger ist.

Die Tabelle ist fensterhoch mit fester Kopfzeile wie die Titel-Tabelle: Titel- und Bestpreisspalte
bleiben beim seitlichen Scrollen stehen, DLC stehen zweizeilig,
je Zelle oben Preis und Abstand zum Bestpreis (Tooltip wie in der Tabelle), darunter Rabatt und Marken; Preise grün nach
Urteil, rot nur der Abstand. Der Stern gilt dem Preis im Korb, denn die Titel teilen sich die Karten.
Landeswährung, Zahlweg und Angebotsende stehen im Tooltip. Der Preis öffnet den eShop, bei DLC
den Verlauf bei DekuDeals, weil es für DLC keinen festen eShop-Link gibt.

Am Handy (schmaler als 641 px) steht statt der breiten Tabelle ein Land nach dem anderen: oben die
Auswahl des Landes mit seinem Einkaufspreis, vorgewählt das günstigste, darunter die Titel mit
derselben Preiszelle und die Summen (Preis, Wechsel, Rest, Shop, Karten, Hinweise). Ein Tipp auf
„Einkaufspreis“ klappt die Rechnung auf, die am Rechner im Tooltip steht.

„In „Jetzt“ übernehmen“ unter jeder Länderspalte (am Handy unter den Summen) nimmt die Titel des
Korbs, die es dort gibt, in den Kaufplan, als Schritt dieses Lands, und wechselt zu Jetzt. Dort
gehen „Auf Null“, ×, „Andere Länder“ und alles andere wie an jedem Schritt; Titel aus anderen
Schritten ziehen um.

Unter dem Korb steht, was er kostet, wenn jeder Titel im günstigsten Land mit Kartenzahlung
gekauft wird, sofern das günstiger ist als alles in einem Land. Dort kostet der Wechsel nichts,
und es bleibt kein Rest.

### Länderkarten

Kein eigener Reiter: Die Karten öffnen sich über „Andere Länder“ an einem Schritt oder über
„alle Länderkarten“ unter dem Kaufplan; „← Kaufplan“ führt zurück.
Länderkarten als dichtes Raster oder große Liste. Das Land, in dem dein Konto steht, kommt
zuerst, dann die übrigen nach der gewählten Reihenfolge, Deutschland als Vergleich am Ende.
Jede Karte enthält die Angebote des Landes, die günstiger als in Deutschland sind, und
dauerhaft günstige Normalpreise mit dem Urteil „kaufen“, also dieselben Titel, mit denen auch
der Kaufplan rechnet. Steht das Land im Kaufplan, zeigt die Karte genau dessen Korb („Korb:
wie im Kaufplan“), denn der Einkaufspreis hängt an den Guthabenkarten für den ganzen Korb.
Änderst du die Karte, wird daraus ein eigener Korb; „alle zurücksetzen“ setzt alle auf einmal
zurück.

Die Kopfzahl ist der Einkaufspreis des Pakets. Bezahlst du ganz oder teils aus vorhandenem
Guthaben, steht das darunter. Dann drei Zeilen:

- **Preis:** Abstand der Spiele zur Summe ihrer Bestpreise (rot, grün nur „am Bestpreis“) und
  die Zahl der Urteile,
- **Wechsel:** ob sich der Weg hierher lohnt („✓ lohnt“ oder rot „lohnt nicht“, mit Gewinn
  gegenüber „sonst“ und der Schwelle der Stufe),
- **Rest:** was als Guthaben bleibt und was hineinpasst.

Hürden (Rest blockiert, Karten fehlen, DLC braucht eine andere Region als Europa) stehen
darunter; die betroffenen DLC sind in der Tabelle wie der Hinweis violett markiert. Die Tabelle
zeigt je Titel Einkaufspreis, Abstand zum Bestpreis und den Preis ohne diesen Wechsel
(„sonst“). „sonst“ zählt nur Länder im Plan. Ist ein Land gleicher oder leichterer Stufe günstiger als „sonst“
und als hier, das aber nicht im Plan ist (etwa weil sein Wechsel unter der Schwelle blieb), steht es ab 1.7.19 blau
darunter, der Tooltip sagt, warum es nicht im Plan ist. Ab 1.7.21 hat auch Deutschland die Spalte,
sobald ein Titel dort einen Vergleich hat. Vorschläge zum Dazunehmen (+) oder Weglassen (−) stehen darunter, die ganze
Rechnung unter „Rechnung“.

### Sammlung

Oben rechts schaltet „DLC | Spiele“ zwischen zwei Ansichten um; das Gerät merkt sich die letzte.

Alle Spiele deiner DekuDeals-Sammlung mit ihren Zusatzinhalten (Abschnitt „DLC“ der
DekuDeals-Artikelseite), je DLC „hast du“ oder „fehlt“. Ob du einen DLC hast, sagt deine
Sammlung bei DekuDeals; was sie nicht kennt, etwa einen DLC aus einem Paket, hakst du mit
„habe ich“ ab. „ignorieren“ (je DLC) und „alle DLC ignorieren“ (je Spiel) blenden Inhalte aus,
die dich nicht interessieren: Sie zählen nicht als fehlend und stehen eingeklappt unter dem
Spiel. Die DekuDeals-Sammlung geht vor, die Haken stecken in der Sicherung. Fehlende DLC, die
weder auf der Wishlist stehen noch ignoriert sind, tragen einen violetten Rand und den Hinweis
„nicht auf der Wishlist“: Über sie hast du noch nicht entschieden. Jeder DLC-Name führt zu
DekuDeals, der Preis „x € in Land“ zum Preisverlauf dort für dieses Land.

- **Aufbau:** Spiele mit fehlenden DLC stehen oben, je eines in einem klappbaren Kasten; die
  Zahlen im Kopf sind farbig (vorhanden grün, fehlen violett, ignoriert rot). Im Kasten steht je
  DLC eine Zeile mit Stand, Preis, Rabatt, Land, Angebotsende und Handlungen, erst die
  fehlenden, eingeklappt darunter die vorhandenen, ignorierten und nicht mehr erhältlichen;
  Teile eines Passes stehen eingerückt unter ihm. Darunter
  zugeklappt „Ohne offene DLC“ (alle DLC da, ignoriert oder nicht mehr erhältlich, je eine
  Zeile, die seine DLC aufklappt; „alle aufklappen“ und „alle zuklappen“ stehen in der Erklärung)
  und „Ohne Zusatzinhalte“, A–Z spaltenweise. Die Suche klappt
  Abschnitte mit Treffern auf. Noch nicht gelesene Spiele stehen offen am Ende. Filter und
  Reihenfolge (Name, Zahl, Preis oder Angebote fehlender DLC) stehen über den Spielen, daneben
  zwei Symbole zum Auf- und Zuklappen ihrer Kästen (ab 1.7.77; grau, wenn sie nichts ändern, ab 1.7.78).
- **Preise fehlender DLC:** der günstigste Preis je DLC, je Spiel und insgesamt die Summe, mit
  denselben Zeichen wie die Titelliste (Stern am Bestpreis, grün bei „kaufen“ oder „gut“,
  Rabatt blau), soweit Tiefstpreise bekannt sind. Steht ein fehlender DLC auf deiner Wishlist,
  stehen Urteil, Einkaufspreis und Land dabei (ein Klick aufs Urteil öffnet seine Einzelheiten in
  der Wishlist), sonst ein Link zu DekuDeals, um ihn auf die
  Wishlist zu setzen. Upgrade-Pakete für die Switch 2 sind markiert.
- **Pakete:** Spiele, die du nur über eine Edition hast, stehen mit „über …“, ihre neueren DLC
  als fehlend, enthaltene als „hast du, im Paket …“. Liegt DekuDeals bei einem Teil falsch,
  schaltet „stimmt nicht“ ihn wieder auf „fehlt“ (gilt auch für alles, was darin steckt). Ein
  fehlender Pass steht mit seinen Teilen eingerückt darunter („enthält 3 DLC, 1 schon da“) und
  vergleicht „einzeln … · als Pass …“ für die noch fehlenden Teile; ist ein Teil einzeln nicht
  kaufbar oder noch ohne Preis, steht dort „einzeln nicht alle kaufbar“. „fehlen“ zählt Inhalte,
  nicht Kaufwege; in die Summe geht der günstigere Weg. Stehen ein Pass und seine Teile zum
  Kauf an, kauft der Kaufplan den Pass, die Teile stehen unter „Wartet“ („steckt in …“).
- **Nicht mehr erhältlich:** Findet die ID-Suche einen fehlenden DLC in keiner gesuchten
  Region, jeweils zweimal, gibt es ihn meist nur im Spiel oder nicht mehr im eShop. Er zählt
  nicht als fehlend und steht eingeklappt unter „nicht mehr erhältlich“. Was in einer Region
  gerade nicht kaufbar ist, zählt dort ebenfalls nicht als offen.
- **Spielinfos (ab 1.6.0):** Beim Lesen der DLC nimmt der Abgleich von der
  DekuDeals-Seite jedes Spiels der Sammlung auch Genre, Spieler (offline, lokal drahtlos, online),
  Spielmodi (TV, Tisch, Handheld), Wertung (Metacritic, OpenCritic), Spielzeit (How Long To Beat),
  Erscheinen, Entwickler, Verlag, Altersfreigabe und Größe mit, ohne zusätzlichen Abruf. Die
  Nintendo-Europa-Suche bestätigt Genre, Spielerzahl, Spielmodi, Verlag und Erscheinen, monatlich, 40
  Spiele je Anfrage. Spiele ohne diese Angaben kommen im DLC-Schritt zuerst dran, bei 40 Seiten je
  Abgleich ist eine Sammlung von gut hundert Spielen nach drei Abgleichen vollständig.

**Ansicht „Spiele“** (ab 1.6.1, Tabelle überarbeitet in 1.7.0, 1.7.3 und 1.7.4): jedes Spiel der Sammlung
in einer Zeile: Spieler an einer Konsole, lokal drahtlos und online, Koop, Metacritic, Spielzeit
(HowLongToBeat, Story), Genre und Jahr. Ein Klick auf einen Spaltenkopf sortiert, ein Klick auf den
Namen zeigt die Einzelheiten untereinander, Mein Stand daneben unter den mittleren Spalten: Wertung, Spielzeit je Art, DLC
(grün vorhanden, violett fehlt, rot ignoriert, mit Link in die DLC-Ansicht), Erscheinen (Entwickler
und Verlag im Tooltip) und USK (PEGI im Tooltip), darunter klein Größe, Kaufdatum, Paket und Quelle.
Marken am Namen zeigen Switch 2, Switch-2-Upgrade und Spiele, die nicht alle Spielmodi haben („ohne
Handheld“).

- **Genre:** von Nintendo Europa (23 Genres statt 12 bei DekuDeals, trennt besser), ohne
  Nintendo-Angabe von DekuDeals. Alle Genres als sanft farbige Blasen (verwandte Genres in ähnlichen
  Farben, ab 1.7.3), in fester Reihenfolge: das seltenere, also genauere zuerst, „Sonstiges“ zuletzt.
- **Wertung:** Metacritic, vor Spielzeit und Genre (auch in den Einzelheiten farbig), fein gestuft von Rot (50) über Gelb nach Grün (95). Fehlt
  sie, steht OpenCritic grau und kursiv da; der Tooltip nennt OpenCritic und die Nutzerwertung.
- **Spieler sortieren:** nach der Höchstzahl, bei gleicher die kleinere Mindestzahl zuerst (1–8 vor 4–8).
  Steht online nur „ja“ ohne Zahl, zählt das bei Filter und Sortierung als 2 (ab 1.7.88).
- **Pakete:** Ein Paket steht nicht als eigene Zeile da, sondern seine Spiele, jedes mit „aus: …“.
  Fehlt eine Angabe auf der Seite des Spiels, kommt sie von der Seite des Pakets.
- **Aufklappen:** Ein Klick auf den Namen öffnet die Einzelheiten und schließt die vorigen; „alle
  aufklappen“ öffnet alle Spiele, die die Filter zeigen (ab 1.7.14), einzelne lassen sich dann wieder zuklappen.
- **Kurzbeschreibung** (ab 1.7.11): unter Mein Stand die Beschreibung von Nintendo Europa, auf Deutsch, sonst
  auf Englisch; vier Zeilen, ein Klick zeigt alles. Sie kommt mit der Bestätigung durch Nintendo (monatlich).
- **Mein Stand** (ab 1.7.1): In den Einzelheiten setzt du je Spiel Backlog, angefangen oder
  durchgespielt und einen Favoriten oder, als Gegenstück, „ignorieren“ (ab 1.7.24: nie wieder vorschlagen, das Spiel
  kommt in keiner Mischung und nicht in „Überrasch mich“ vor). Die Zeile zeigt es als ○ (pink), ▷ (blau), ✓ (grün),
  ★ (gelb) und ✕ (rot) hinter dem Namen; ab 1.7.26 als Grafiken, die nicht von der Schrift abhängen. USK 16 steht in
  den Einzelheiten blau, USK 18 rot; der Filter „USK“ zeigt nur Spiele bis zur gewählten Freigabe (ab 1.7.6). Der Filter
  „Mein Stand“ und die Mischung „Aus dem Backlog“ nutzen es, „Überrasch mich“ wählt dann daraus. Der
  Stand liegt in den Einstellungen und damit in der Sicherung.
- **Koop und GameShare** (ab 1.7.2): Mit einem IGDB-Schlüssel (Einstellungen, Abgleich)
  holt der Abgleich je Spiel, ob Koop an einer Konsole, online oder beides geht, mit Höchstzahl im
  Tooltip; 30 Spiele je Abgleich, danach halbjährlich. Ohne Schlüssel bleibt „ja“ als Hinweis von
  HowLongToBeat. GameShare kommt wöchentlich aus Nintendos Liste der hervorgehobenen Spiele (eine
  Seite) und steht als Marke am Namen. Die Liste ist nicht vollständig.
- **Switch-2-Edition** (ab 1.7.4): Hast du das Upgrade-Paket (in der Sammlung oder laut eShop-Käufen),
  liest der Abgleich zusätzlich die DekuDeals-Seite der Switch-2-Edition. Spieler, Spielmodi,
  Wertung, Spielzeit und Größe kommen dann von dort; die Einzelheiten nennen klein „Angaben der Switch-2-Edition“,
  was die Switch-1-Seite anders sagt, steht im Tooltip. Kommt das Paket später dazu, liest der nächste Abgleich die
  Seite, danach monatlich wie die übrigen. Wertung (ab 1.7.9): Metacritic geht immer vor, das der Edition,
  sonst das der Switch-1-Seite; nur ohne Metacritic zählt OpenCritic, das der Edition zuerst.
  Viele Spiele führt DekuDeals auf einer Seite für beide Fassungen (Plattform nennt Switch 2); dann gibt
  es nichts nachzulesen. Ohne eigenen Eintrag leitet DekuDeals auf die Suche um, das gilt als „keine Seite“.
- **Widersprüche** (ab 1.7.2): Unter „Zustand der Quellen“ listet das Tool, wo Nintendo etwas anderes
  nennt als DekuDeals. Jeder Fall wird einmal geklärt und mit Quelle in `app/klarstellungen.json`
  eingetragen; die Klarstellung gilt dann vor beiden Quellen.
- **Sprachen und Mitgliedschaft** (ab 1.7.1): Laut Nintendo Europa ohne Deutsch heißt „ohne Deutsch“
  am Namen. Braucht das Online-Spiel die Mitgliedschaft, sagt es der Tooltip der Spalte Online.
- **Herkunft:** Die Angaben kommen von DekuDeals. Nennt die Nintendo-Suche etwas anderes (Spieler an
  einer Konsole oder online, Jahr, Verlag), ist der Wert violett und der Tooltip nennt beide. Koop gilt
  bis auf Weiteres nur als Hinweis („ja“, wenn HowLongToBeat eine Koop-Spielzeit kennt); genaue
  Koop-Angaben kommen mit IGDB.
- **Zahlen:** Oben steht in beiden Ansichten, wie viele Spiele es sind und woher die Zahl kommt: Die
  DekuDeals-Sammlung führt auch DLC und Pakete als Einträge; gezählt werden die Spiele darin (etwa
  beide Teile von „Super Mario Galaxy + Super Mario Galaxy 2“).
- **Filter:** System (Switch 2 oder nur Switch), Genre (eines davon oder alle), Spielweise (an einer
  Konsole, lokal drahtlos, online, Koop, Handheld, TV; mehrere müssen alle passen), Spieler ab n,
  Wertung ab, Spielzeit. Jeder Eintrag in den Menüs nennt, wie viele Spiele dazu passen.
- **Knopf „Filter“** (ab 1.7.77): Mischungen und Filter klappen unter ihm zu, am Handy zu Beginn zu, am PC offen; jedes
  Gerät merkt sich die Wahl. Die Zahl am Knopf zeigt, wie viele Filter wirken; gewählte stehen auch zugeklappt als Marken darunter.
- **Mischungen:** ein Klick setzt passende Filter: Couch-Abend, Koop zu zweit, Große Runde, Online mit
  Freunden, Kurz und gut, Für unterwegs. „Überrasch mich“ schlägt drei Spiele aus dem vor, was die
  Filter zeigen, gut bewertete öfter.
- **Lesezeichen:** Filter, Sortierung und Mischung stehen in der Adresse (`#spiele?…`), eine Auswahl
  lässt sich so merken und wieder öffnen.

### Einstellungen

Jede Änderung wird sofort gespeichert. Neun Karten: Status, Länder, Regeln und Gebühren, Sprachen, Käufe,
Abgleich, Benachrichtigungen, Sicherung, Gast-Modus (Reihenfolge ab 1.7.65 wie im VR-Navigator und im Pokédex). Jede klappt ganz ein,
nennt auch zugeklappt das Wichtigste und merkt sich ihren Stand. Die Leiste oben springt zu den Karten und zeigt
eine Zahl, wo etwas offen ist: Hinweise im Status, alte Kartenpreise, offene Sprachen, offene Käufe, Quellen mit Problem.

**Status** (ab 1.7.65): „alles in Ordnung“ oder der Grund, warum nicht, dazu belegter und freier Speicherplatz.
Aufgeklappt letzter und nächster Abgleich, letzte Sicherung, Wiederherstellungstest, Arbeitsspeicher, die Belegung
des Datenordners und ein Leistungstest auf Klick (fragt nur den eigenen Server, kein Netz). Unter 2 GB freiem Platz
steht ein Hinweis über allen Ansichten, und neue Bilder warten.

**Zustand der Quellen** (unter Abgleich, eingeklappt): je Quelle (DekuDeals,
Nintendo-Preise, Sprachen Europa, Japan, Amerika, Spielinfos, titledb, Wechselkurse, Kartenshops, eigene
Angebote) „ok“ oder „Problem“ mit Zeit und der Zeile aus dem Protokoll des letzten Abgleichs, der sie
gebraucht hat. Ein Problem ist eine Sperre, ein Warteraum oder ein Fehler. Lange Zeilen zeigen ab
1.7.19 nur das Wesentliche, die Einzelheiten stehen im Tooltip (ⓘ), etwa bei Sprachen Japan
„Store im Warteraum, 2 Seiten warten bis 04.11., 02:01“.

Der Wishlist-Link kommt unter Abgleich, DekuDeals, hinein. `WISHLIST_URL` in der
Umgebung des Containers gilt nur noch als Startwert, solange es keine Einstellungsdatei gibt.

**Käufe aus dem eShop** (eigene Karte): Deine Sammlung pflegst du bei DekuDeals. Der
Kaufverlauf von Nintendo sorgt nur dafür, dass der Plan nichts vorschlägt, was du schon gekauft
hast, und zeigt Käufe, die bei DekuDeals noch fehlen. Das Lesezeichen „Käufe lesen“ liest in
deinem Browser, angemeldet bei Nintendo, deinen Kaufverlauf (laut Nintendo zwei Jahre) auf
dieselbe Weise wie die Seite selbst, mit kurzen Pausen. „Im eShop-Kompass übernehmen“ öffnet das
Tool und gibt die Liste im Adressteil hinter # weiter (geht nicht übers Netz); ersatzweise Text
kopieren und einfügen. Der Kaufverlauf nennt keine Nintendo-ID, nur Titel, Datum, Art und
Betrag. Jeder Kauf landet von selbst in einer Gruppe:

- **Erstattet** und **Mitgliedschaft oder Gutschein** zählen nicht.
- **Bei DekuDeals nachtragen:** Der Titel passt genau auf einen Wishlist-Titel oder fehlenden
  DLC (bei DLC auch als „Spiel: DLC“). Er zählt als Besitz, fällt aus dem Kaufplan und steht
  unter „Zu erledigen“, bis du ihn bei DekuDeals eingetragen hast.
- **In der Sammlung:** Der Titel passt auf ein Spiel oder einen DLC deiner DekuDeals-Sammlung
  (genau oder sehr ähnlich). Nichts zu tun.
- **Offen:** Der Titel ähnelt einem Wishlist-Titel oder fehlenden DLC. Unter „Welcher Titel ist
  das?“ steht je Kauf eine Zeile mit bis zu drei Kandidaten; ein Klick auf einen Namen ordnet ihn
  zu, „keiner“ lässt ihn im Plan. „Zu erledigen“ zeigt, wie viele offen sind.
- **Nicht in der Sammlung:** Nichts passt. Meist kennt DekuDeals den Titel nicht.

Kauftitel aus Japan und anderen Ländern stehen in der Sprache des Shops. Für Käufe, die offen
oder unbekannt bleiben, sucht der Abgleich in titledb den Namen in der Liste des Konto-Landes
(Titel mit japanischen Schriftzeichen immer in der japanischen Liste, auch wenn das Konto beim
Lesen woanders stand; Titel in lateinischer Schrift zusätzlich in der deutschen Liste),
nimmt dessen Programm-ID und daraus den englischen Namen aus der US-Liste (jede Liste höchstens
einmal die Woche, je Kauf frühestens nach 30 Tagen wieder). Mit dem englischen Namen gleicht er dann wie
oben ab; er steht grau hinter dem Kauftitel. Titel nur aus chinesischen Schriftzeichen sucht er in
der Liste von Hongkong.

Ab 1.7.36 liest das Lesezeichen „Käufe lesen“ (Stand 4) auch die Shop-ID eines Kaufs mit, wenn
Nintendo sie in der Kaufhistorie mitliefert; sie passt dann genau zu einem Titel der Sammlung. Nach
dem Update einmal das neue Lesezeichen anlegen und „alles neu lesen“, ältere Einträge bekommen die
ID nachgetragen. Lateinische Kauftitel sucht das Tool zuletzt auch in der englischen Liste (GB.en).
Außerdem gilt als Land eines Kaufs die Währung seines Betrags (Złoty Polen, Real Brasilien, Rand
Südafrika, Yen Japan, Pfund Großbritannien, Franken Schweiz), sonst das Land beim Lesen. Vorher
suchte das Tool nach einem Wechsel des Kontos nach Japan auch polnische oder brasilianische Käufe in
der japanischen Liste. Außerdem findet ein Kauf seinen Titel in der Sammlung jetzt auch so, jeweils
nur bei genau einem Treffer:

- alle Wörter des Kaufs (mindestens zwei) stecken in einem Namen der Sammlung, etwa
  „Bunny Hat + Outfit“ in „Spiel – Bunny Outfit and Hat“,
- der lateinische Name vor einer Klammer, etwa „Sky Race (スカイレース)“,
- die Shop-ID aus titledb gehört zu einem Titel der Sammlung, auch wenn er nicht mehr auf der Wishlist steht,
- Spiel und Rest aus titledb: Der Rest des Namens („DLC de personagem Raposa“) passt zu genau einem
  DLC dieses Spiels in der Sammlung; ist der Rest japanisch, nur wenn die Sammlung genau einen DLC
  des Spiels kennt.

Pässe (Upgrade-Pass für die Switch 2, Erweiterungs- und Kämpfer-Pass) führt titledb oft ohne
Programm-ID. Dann zählt die Shop-ID, wenn ein fehlender DLC dieselbe hat, sonst der Spielname am
Anfang des Kauftitels und die Art des Passes: „Spiel: Upgrade Pack“ findet den DLC dieses Spiels,
auch wenn er als gekauft nicht mehr unter den fehlenden DLC steht (aus der DLC-Liste des Spiels).
Führt DekuDeals ein Spiel nur als „… – Nintendo Switch 2 Edition“, zählen Spiel und Upgrade-Pass
als dieser Eintrag. Käufe „A + B“ bekommen den englischen Namen aus beiden Teilen.

Namen gleichen ohne Akzente ab: „Pokemon“ im Kaufverlauf ist „Pokémon“. Ein DLC in deiner
Sammlung zählt auch, wenn titledb ihn „Spiel: DLC“ nennt und die Sammlung nur „DLC“, und auch
dann, wenn das Tool zu einem Eintrag der Sammlung keinen Namen kennt (dann aus der Kennung bei
DekuDeals). Die Zeile über den
Abschnitten zählt die Käufe je Gruppe, „nicht in der Sammlung“ rot: Diese Käufe kennt das Tool
nicht, der Plan könnte sie vorschlagen; sie stehen ganz oben unter „Nicht in der Sammlung“ zum
Zuweisen. „Nicht in der Sammlung“, „Welcher Titel ist das?“ und „Bei DekuDeals nachtragen“ sind
offen und lassen sich zuklappen, „Alle Käufe“ ist zu und sortiert die Einordnung nach
Dringlichkeit. Ein gekaufter DLC bleibt zugeordnet, auch wenn er nicht mehr unter den fehlenden
DLC steht: Das Tool vergleicht genaue Namen auch mit den DLC-Listen deiner Spiele.

„anderer …“ (in „Alle Käufe“: „zuweisen“, bei einem Kauf, den das Tool schon einem Titel der
Sammlung zugeordnet hat, „neu zuweisen“) öffnet unter dem Kauf eine Zeile mit Suchfeld: Treffer aus allen bekannten Titeln und
DLC erscheinen beim Tippen (ohne Akzente, „pokemon“ findet „Pokémon“), ein Klick ordnet zu; ein
DekuDeals-Link geht immer. „zurücknehmen“ hebt deine Zuordnung sofort auf,
„stimmt nicht“ eine automatische. „Alle Käufe“ zeigt jeden Kauf mit seiner Gruppe, sortierbar.
DLC stehen in der Spalte „Titel“ wie in den Karten (ab 1.1.8): DLC-Marke und Spiel klein, der Name
darunter; nach Titel sortiert stehen sie bei ihrem Spiel.
Zuordnungen bleiben und stecken in der Sicherung. Der Link zur Kaufhistorie im Tool gibt den
Stand des letzten lückenlosen Laufs mit; das Lesezeichen liest dann bis dorthin und zur
Sicherheit eine ganze Seite bereits bekannter Käufe weiter. Bricht ein Lauf ab, übernimmt das
Tool das Gelesene, behält aber den alten Stand, und der nächste Lauf liest wieder ab dort.
„alles neu lesen“ liest den ganzen Verlauf noch einmal: Bekannte Käufe bekommen nur fehlende
Angaben, deine Zuordnungen bleiben, kein Eintrag verschwindet. Der Abgleich läuft bei jedem
Öffnen über alle gespeicherten Käufe, bessere Regeln gelten also auch für alte.

- **Länder:** Die aktiven Länder stehen oben, eingeklappt mit Zahlweg, Steuer, Guthaben und
  Guthabenkarten; das Kontoland steht darüber. Die übrigen stehen unter „weitere Länder“, mit
  Schalter. Die Spalte Preisniveau zeigt für jedes Land, wie es zu deiner Wishlist steht, auch
  wenn es abgeschaltet ist. „Dein Faktor“ nennt je Land, was der Zahlweg ergibt („1,00
  Kreditkarte“, „0,98 Guthaben“); aufgeklappt stehen alle Karten mit Wert, Preis, Faktor und
  Bewertung.
- **Bezahlen:** Karte, Guthabenkarte oder das Günstigere von beiden.
- **Steuer:** Aufschlag in Prozent, wo der Shop Preise ohne Steuer zeigt (USA, Kanada).
- **Regeln:** Urteilsgrenzen, Mindestersparnis je Wechselstufe, die Grenzen für „Fast Null“ und
  die Sprachregel. Ein Satz fasst die aktuellen Werte zusammen, die Felder stehen eingeklappt unter „Grenzen anpassen“.
- **Gebühren:** Fremdwährungsgebühr deiner Kreditkarte, Servicegebühr des Kartenshops,
  mögliches Cashback; unter „Erweitert“ die Schätzung ohne Kartenpreis und die Stufen für
  Euro-Guthaben.
- **Deutschland (Guthaben):** Die Vergleichsbasis ist immer der Preis im deutschen eShop. Wer
  mit günstigen deutschen Guthabenkarten zahlt, schaltet „Deutschland (Guthaben)“ (DG) ein:
  dasselbe Konto und dieselben Preise, gerechnet wie jedes Guthabenland. Ein Rest bleibt auf
  dem Konto und wird ab 5 € gewarnt (Nintendo nimmt Guthaben bei keinem Länderwechsel mit).
- **Sammlung:** Titel aus deiner DekuDeals-Sammlung werden als vorhanden markiert, bei DLC
  steht dabei, ob du das Hauptspiel hast.
- **Sicherung:** Einstellungen, Karten, Zielpreise, Körbe, Kaufprotokoll, Haken und
  Zuordnungen sowie die eigene Preisaufzeichnung als eine Datei. Beim Einlesen wird die
  Aufzeichnung ergänzt, nicht ersetzt; alles andere holt das Tool beim Abgleich neu. Eine
  Sicherung darf bis 50 MB groß sein. Ist eine Datei im Datenordner kaputt (etwa nach einem
  Stromausfall), startet das Tool mit der Vorgabe und hebt die Datei als `…kaputt-<Zeit>` auf.
  Ab 1.7.65 sichert das Tool dieselben Angaben einmal am Tag und vor jedem Einlesen selbst, gepackt im Ordner
  `sicherungen/` des Datenordners; die neuesten 14 bleiben. Die Liste „Automatische
  Sicherungen“ lädt sie herunter oder liest sie wieder ein. Einmal im Monat liest es die jüngste zur Probe in einem temporären Ordner ein; das Ergebnis steht im Status.
  „Abgleichsdaten herunterladen“ lädt die gesamten Abgleichsdaten (IDs, Sprachen, Preise,
  `data.json`) und das Protokoll als Datei, ohne Einstellungen und ab 0.99.1 ohne Kaufverlauf.
- **Protokoll:** läuft während eines Abgleichs mit, nennt oben Start und Version des Laufs und
  zeigt die Uhrzeit deines Browsers. Jeder Schritt schreibt eine Zeile, auch wenn nichts fällig
  ist („nichts fällig“, „alle aktuell“), damit sich Abgleiche vergleichen lassen. „Verbindung
  testen“ schreibt in eine eigene Box darüber. Beides lässt sich kopieren; das Protokollfeld
  ist ab 1.7.65 zugeklappt, außer ein Abgleich läuft oder ist fehlgeschlagen.

#### Guthabenkarten

Eine Karte je Zeile, `Wert = Preis in Euro | Link`. Ein vorangestelltes `x` heißt nicht
vorrätig. Kaufst du Guthaben zum Kurs (etwa Codes bei einem Händler, der in Landeswährung
abrechnet), genügen die Werte ohne Link, zum Beispiel `500 1000 2000 3000 5000 9000`: Dann
rechnet das Tool zum Kurs, bezahlt mit deiner Karte (also plus deiner Fremdwährungsgebühr), und
der Rest zählt mit.

- **Gelesene Preise:** Hat eine Karte einen Link, liest das Tool beim Abgleich höchstens einmal
  am Tag den Preis von der Shopseite (aus den Produktdaten der Seite; nennt sie mehrere
  Angebote, zählt das günstigste). Über dem Eingabefeld steht, was es gelesen hat. Sperrt der
  Shop nach einigen Abrufen, kommen zuerst die Karten der Länder dran, in denen der Kaufplan
  gerade kauft, danach die Links, die am längsten nicht gelesen wurden. So bleiben die Preise
  frisch, die gerade zählen, und kein Link bleibt dauerhaft liegen.
- **Glaubhaft:** Ein gelesener Kartenpreis zählt nur zwischen 70 und 300 % des Nennwerts zum
  Mittelkurs (bis 1.7.72: 160 %). Darunter oder darüber ist es fast sicher ein Lesefehler, etwa ein
  Gebührenhinweis statt des Preises oder eine falsche Währung. Solche Werte stehen mit „unglaubhaft,
  ignoriert“ unter der Kartenliste und im Protokoll, es gilt dein Eintrag.
- **Auffällig teuer:** Über 160 % ist der Preis meist echt, etwa bei kleinen Karten, wenn die
  günstigen Angebote vergriffen sind. Er zählt und steht in der Kartenliste als „teuer“; das Tool
  nimmt dann einfach eine andere Karte. Liegt eine Karte 30 Tage ohne Unterbrechung darüber,
  erinnert „Kartenpreise prüfen“ daran, Link oder Shop zu hinterfragen (ab 1.7.75).
- **Datei einlesen:** Unter `countries.<Land>.cards_add` ergänzt eine Datei Karten, ohne
  vorhandene zu ersetzen. Gibt es den Kartenwert schon, bekommt die Zeile nur den Link.

#### Sprachen prüfen

Das Tool prüft jeden Wishlist-Titel und die fehlenden DLC deiner Spiele einmal je Region und
speichert das Ergebnis dauerhaft, unabhängig vom Preis. Europa gilt als dasselbe Produkt wie
Deutschland. DLC übernimmt die Sprache seines Spiels; für fehlende DLC reicht deshalb eine
Seite je Spiel und Region. Dasselbe gilt für DLC auf der Wishlist, deren Spiel nicht darauf
steht: Das Tool sucht die Seite des Spiels je Region und nimmt dessen Sprachen, denn eigene
Seiten von DLC fehlen in Amerika und Japan oft ganz.

Oben stehen alle offenen Titel, einmal je Region (fehlende DLC als ein Eintrag je Spiel; der
Preis nennt dann den günstigsten fehlenden DLC, „fehlende DLC dort ab“), mit Link in den Store
und „Deutsch ja“/„nein“. Wo die Fassung gerade günstiger wäre, steht „günstiger“ und der Titel
oben; was dort gerade nicht kaufbar ist, steht unten. Aufgeklappt folgen die geprüften,
gruppiert nach Quelle (von Nintendo gelesen, laut titledb, von dir bestätigt). Die Spalte zeigt
„✓ Deutsch“ oder „– ohne Deutsch“, der Tooltip nennt Quelle und gelesene Sprachen; „Deutsch“ ist
grün, wenn Nintendo oder du es bestätigt habt, violett, wenn es nur
laut titledb gilt. ✎ überschreibt eine gelesene Angabe, ↺ stellt sie wieder
her. Von Hand gilt dauerhaft und geht der Angabe von Nintendo vor. Steht ein Titel weder auf
der Wishlist noch in der Sammlung, löscht der Abgleich die gelesenen Angaben wieder; deine
Bestätigungen bleiben (ab 0.95), auch wenn ein Titel nur kurz von der Wishlist verschwindet.

**Japan:** store-jp steht hinter einem Warteraum mit Bot-Schutz, durch kommt nur ein Browser
mit JavaScript. Das Tool erkennt den Warteraum, hört auf und fragt die nächsten sieben Tage
nicht mehr an. Die Sprachen kommen stattdessen aus titledb (siehe [Abrufe](#abrufe)) und vom
Browser-Helfer „JP-Sprachen lesen“: einem Lesezeichen, das in deinem Browser die Shopseiten der
offenen Titel und der Titel mit Angabe aus titledb (zur Bestätigung) liest, die Liste steht
im Kasten, je Seite mit allen Titeln, die sie klärt (DLC ohne eigene Seite stehen auf der ihres
Spiels; deshalb können sechs Einträge zwei Seiten sein; eine Seite alle 2,5 Sekunden; die IDs bekommt es über den Link zu store-jp im
Tool oder, wenn der Store sie unterwegs verliert, über ein kleines Fenster des Tools) und das
Ergebnis ans Tool gibt. Zeigt eine DLC-Seite keine Sprachen, liest es die Seite des Spiels, auf
die sie verweist. Angaben von Nintendo gehen titledb vor. Findet der Helfer unter einer ID keine
Seite, meldet er „keine Seite“, und der nächste Abgleich sucht die ID neu.

Ab 1.7.37 (Lesezeichen Stand 8) liest der Helfer auch den japanischen Namen jeder Seite. Ist ein Kauf
mit japanischem Namen keinem Titel zugeordnet, nimmt er dazu die Titel der Sammlung mit Japan-ID, zu
denen noch kein Kauf passt und deren Name fehlt (höchstens 60). Der Kauf passt dann über den
japanischen Namen, Leerzeichen und Satzzeichen zählen nicht. So ordnen sich auch neue Titel zu,
die titledb noch nicht kennt. Die Namen liegen in `data.jp_names`.

## Betrieb

### Abrufe

Was das Tool woher, wann und wie oft holt und wo es die Daten ablegt, steht ausführlich in
[`docs/abrufe.md`](docs/abrufe.md). Die Grundregeln:

- **Ehrlich und schonend:** Das Tool fragt immer mit seiner eigenen Kennung an
  (`eshop-kompass/<Version>`), macht Pausen zwischen den Abrufen und hört bei einer Sperre
  (HTTP 403 oder 429) oder einer Prüfseite auf, statt sich als Browser auszugeben. Der Rest
  folgt beim nächsten Abgleich; nach einer Sperre von DekuDeals ruht DekuDeals 24 Stunden, und
  kein späterer Schritt desselben Abgleichs fragt dort noch einmal. Jede DekuDeals-Seite kommt
  je Abgleich höchstens einmal.
- **Melden statt raten:** Nennt keine gelesene Seite Amerikas Sprachen, hat sich vermutlich
  die Seite geändert; das Protokoll warnt, und die Versuche zählen nicht.
- **Nie alles auf einmal:** Jeder Schritt hat eine Obergrenze je Abgleich (etwa 40
  Artikelseiten, 40 Sprachseiten je Region); was nicht drankommt, folgt beim nächsten Lauf,
  das Älteste zuerst.
- **Eine Quelle bricht nie den ganzen Abgleich ab:** Ist die Wishlist nicht lesbar, rechnet
  das Tool mit der zuletzt gelesenen weiter.
- **Nichts still löschen:** Liefert eine Seite plötzlich keine Tiefstpreise oder DLC mehr,
  obwohl welche bekannt sind, bleiben die alten, und das Protokoll warnt. Titel, die 180 Tage
  weder auf der Wishlist noch in der Sammlung stehen, verschwinden aus den Abgleichsdaten (die
  eigene Preisaufzeichnung bleibt).
- **Kurse:** Die Wechselkurse erneuert die Quelle einmal am Tag; das Tool holt sie nur, wenn es
  Neues gibt.
- **titledb:** eine offene Titelliste auf GitHub, nicht von Nintendo (in der Oberfläche „laut
  titledb“). Je Region eine Datei von rund 25 MB, Stück für Stück gelesen, nur die eigenen IDs
  behalten. Geladen wird sie nur, wenn neue IDs zu suchen sind oder sich die Datei seit dem
  letzten Laden geändert hat. Sie liefert Sprachen für Japan, die Japan- und Amerika-IDs fehlender DLC über die
  Programm-ID und die Fassung von DLC je Region.

„Verbindung testen“ zeigt je Quelle, was zurückkommt, auch für die erste Guthabenkarte mit Link
(liest die Seite einen Preis?) und für die Online-Mitgliedschaft (DekuDeals und Nintendos
Mitgliedschaftsseiten für Japan, Deutschland und die USA) und für Spielinfos der Sammlung (welche
Felder die Europa-Suche nennt, was die Shopseite, DekuDeals, Nintendos GameShare-Liste, Wikidata
und, mit eigenem Schlüssel, IGDB zu Koop, Online und GameShare sagen). Gespeichert wird dabei
nichts. Den IGDB-Schlüssel gibt es kostenlos als Twitch-Entwickler-App; Client-ID und Secret
kommen unter Einstellungen, Quellen, „IGDB-Schlüssel für Spielinfos“ hinein. Sie liegen in einer
eigenen Datei (`keys.json` im Datenordner), nicht in der Sicherung, und gehen nie zurück an den
Browser. Ohne Schlüssel fragt der Test IGDB nicht an.

### Datenquellen

- Wishlist, Sammlung, Titel-IDs, Tiefstpreise, DLC und Pakete: dekudeals.com (öffentliche
  Wishlist, IDs werden dauerhaft gespeichert)
- Preise und Verfügbarkeit: api.ec.nintendo.com/v1/price (inoffiziell; nach einem kurzen
  Netzfehler ein zweiter Versuch, sonst bleiben die alten Preise des Landes)
- Sprachen: search.nintendo-europe.com (Europa), nintendo.com-Produktseiten über
  ec.nintendo.com (Amerika), store-jp.nintendo.com und titledb
  (raw.githubusercontent.com/blawar/titledb, Japan), sonst deine Bestätigung
- Japan- und Amerika-IDs fehlender DLC: titledb (Programm-ID), sonst DekuDeals
- Online-Mitgliedschaft: Nintendos Mitgliedschaftsseiten je Region und DekuDeals
- Wechselkurse: open.er-api.com, ersatzweise frankfurter.dev (EZB)
- Eigene Käufe: Kaufverlauf bei Nintendo, gelesen nur in deinem Browser über das Lesezeichen
  „Käufe lesen“; der Server meldet sich nie bei Nintendo an

### Verlauf und typischer Angebotspreis

Nach dem Preisabruf lädt das Tool je Titel und Land den digitalen Tiefstpreis von der
DekuDeals-Artikelseite nach (ein Abruf alle 2,5 Sekunden, Angebote zuerst) und führt ihn danach
selbst fort, auch dort, wo DekuDeals keinen Wert hat. Jeder Preiswechsel landet zusätzlich in
`data/history.json`. Für Titel, deren Tiefstpreis schon bekannt ist, holt es die Seite nur
während eines Angebots nach, höchstens 40 je Abgleich und danach einmal im Monat.

Bestpreis und Landestief kommen aus dem digitalen Tagesverlauf der DekuDeals-Artikelseite (das
Tool speichert je Monat den tiefsten Preis) und der eigenen Aufzeichnung, jeweils der letzten
24 Monate; ältere Tiefstwerte zum heutigen Kurs zeigten Preise, die es so nie gab. Nur wo der
Verlauf fehlt oder die Seite Tiefstpreise für Switch und Switch 2 nennt (dann ist offen, zu
welcher Fassung der Verlauf gehört), gilt der Allzeit-Tiefstpreis. Fehlt ein digitaler
Tiefstpreis (manchmal steht dort nur der eines Händlers), gilt der niedrigste Preis aus dem
digitalen Verlauf. Haben Switch und Switch 2 je einen Tiefstpreis, gilt der höchste, den der
Preis jetzt nicht übersteigt, also der der eigenen Fassung.

„Verlauf“ in den Einzelheiten zeigt die Aufzeichnung als Kurve je Land und dazu: Preis jetzt,
Normalpreis, tiefster aufgezeichneter Preis mit Datum, Zahl der Angebote (laut DekuDeals in den
letzten 24 Monaten, sonst aus der eigenen Aufzeichnung), typische Dauer, Anteil der Zeit im
Angebot und das letzte Angebot. Über der Kurve blendet ein Klick auf ein Land seine Linie ein oder
aus, „alle an · alle aus“ (ab 1.7.19) alle auf einmal. Europreise rechnen mit dem heutigen Kurs und Zahlweg, damit
Länder und Zeitpunkte vergleichbar bleiben. Ein Angebot ist jede Strecke unter dem heutigen
Normalpreis. „Fall exportieren“ lädt alle Daten dieses Titels als Datei (Preise, Tiefstwerte,
Verlauf, Karten, Kurse, Einstellungen ohne Wishlist- und Sammlungslink).

**Typischer Angebotspreis:** Aus dem Tagesverlauf liest das Tool die Angebotsphasen der letzten
zwei Jahre (Normalpreis ist der häufigste Preis, ein Angebot jede Strecke mindestens 3 %
darunter) und merkt sich je Phase den tiefsten Preis. Der typische Angebotspreis ist der Median
dieser Tiefstwerte, ab zwei Phasen. War das letzte Angebot tiefer als der Median, gilt dieses:
Nintendo senkt Angebotspreise oft dauerhaft. Je Titel zählt das günstigste Land, in Euro zum
heutigen Kurs.

**Angebotsrhythmus:** Aus denselben Phasen zeigen die Einzelheiten je Land, wie viele Angebote
es gab, in welchen Abständen, wann das letzte lief und in welche Monate sie meist fielen. Eine
Vorhersage ist das nicht. Nur wenn es mindestens vier Angebote gab und alle Abstände höchstens
30 % vom Schnitt abweichen, steht dabei, wann das nächste nach diesem Muster üblich wäre, als
Schätzung gekennzeichnet.

### Selbstprüfung

Nach jedem Abgleich prüft das Tool seine Ergebnisse: unglaubhafte Kartenpreise, ein Preis je
Währungseinheit, der sich seit dem letzten Lauf um mehr als 15 % geändert hat, ein Land, in dem
plötzlich weniger als die Hälfte der Titel kaufbar ist (ab 1.7.19 gemessen am Anteil der
abgefragten Titel: Wer viel kauft und die Wishlist kürzt, löst keinen Alarm aus), und Wechselkurse, die älter als drei
Tage sind. Auffälligkeiten stehen im Protokoll und als Hinweis über den Ansichten.

### Notbetrieb

Sperrt DekuDeals oder ist seine Wishlist nicht lesbar (etwa nach einem Umbau der Seiten), rechnet
das Tool mit der zuletzt gelesenen Wishlist und Sammlung weiter, ebenso mit den bekannten
Tiefstpreisen, DLC und Paketen. Preise, Wechselkurse und Kartenpreise kommen wie immer. Oben steht
dann ein Hinweis „Notbetrieb“ mit dem Grund (Sperre bis wann, oder der Fehler) und dem Datum der
Listen. Er erscheint auch, wenn die Wishlist länger als drei Tage nicht gelesen wurde, und
verschwindet beim ersten Abgleich, der sie wieder liest.

### Sicherheit

Die Oberfläche nimmt Änderungen nur als JSON an; eine fremde Webseite kann so keine
Einstellungen überschreiben. Eine Anmeldung gibt es nicht, nach außen freigeben solltest du das
Tool deshalb nicht. Wer im eigenen Netz ändern darf, regelt der [Gast-Modus](#gast-modus).

Der Server antwortet nur unter Adressen, die er kennt (ab 0.99.5, gegen DNS-Rebinding: Sonst könnte
eine fremde Webseite ihre Domain auf deinen Server zeigen lassen und so die Sicherung lesen): IP-Adressen,
`localhost`, Namen ohne Punkt und Namen im eigenen Netz (`.home.arpa`, `.local`, `.lan`, `.internal`).
Rufst du das Tool über eine andere Domain auf, trag sie in `ALLOWED_HOSTS` ein (mit Komma getrennt,
„.beispiel.de“ gilt für alle Namen darunter); sonst antwortet er mit 421.

Andere Tools im eigenen Netz lesen die Sammlung unter `/api/sammlung` (ab 1.7.16, für den
VR-Navigator): je Spiel Name, System (Switch oder Switch 2), Genres, Spieler, Koop, Wertung,
Spielzeit, Erscheinen, Firmen, USK, Sprachen, Kurzbeschreibung, Kaufdatum und Mein Stand, ab 1.7.17
unter `kv` dazu die Zeile der Ansicht „Spiele“ (Spieler je Art mit Nintendos Gegenprobe, Koop,
Spielmodi, GameShare, Switch 2, Paket, Wertungen, Spielzeit-Teile, Größe), damit der VR-Navigator die
Switch-Spiele genauso zeigt. Ab 1.7.38 dazu `img` {wide, square, src} mit den Bildadressen der
Nintendo-Europa-Suche. Ab 1.7.18 öffnet `#spiele?o=<slug>` ein Spiel der Ansicht „Spiele“
aufgeklappt (Link aus dem VR-Navigator). Preise,
Links und Einstellungen stehen nicht darin; es gilt dieselbe Prüfung der Adresse wie überall.

Eigene Links (Kartenpreise, eigene Angebote) holt der Server nur von öffentlichen Adressen. Zeigt ein Link oder eine Weiterleitung auf eine private, lokale oder Loopback-Adresse, steht im Protokoll „Adresse nicht öffentlich“, und nichts wird abgerufen. Unerwartete Fehler zeigt die Oberfläche nur mit ihrer Art an, die Einzelheiten stehen im Protokoll des Containers (`docker logs`).

### Benachrichtigungen

Ab 1.7.89, aus, bis du sie einrichtest: Das Tool schickt neue Angebote und Störungen an deinen eigenen [ntfy](https://ntfy.sh)-Server, das
Handy holt sie dort ab. Server, Zugänge und Handy beschreibt die
[Anleitung der Kaufzentrale](https://github.com/GreenkeeperX/Bestpreis-Validator/blob/main/docs/benachrichtigungen.md); ein Server reicht für
alle Tools. Abonniere am Handy zusätzlich den Kanal `eshop-kompass`. Dann unter Einstellungen, Benachrichtigungen, Adresse, Kanal und Token
eintragen, einschalten und „Speichern und Testnachricht senden“ drücken. Die Karte sieht ab 1.7.93 in allen Tools gleich aus.

Was gemeldet wird, wählst du dort mit einem Haken je Art (ab 1.7.90, wie im VR-Navigator):

| Art | Wann | Vorgabe |
|---|---|---|
| Zielpreis erreicht | ein Wishlist-Titel kostet höchstens deinen Zielpreis, auch ohne Rabatt | an |
| Neues Angebot, „kaufen“ | ein Wishlist-Titel ist im Rabatt und hat das Urteil „kaufen“; kein Kleinkram (Bestpreis unter 2 €, einstellbar) | an |
| Neues Angebot, „gut“ | ebenso mit dem Urteil „gut“ | aus |
| Abgleich | seit zwei Tagen ist keiner gelungen, obwohl der automatische Abgleich an ist | an |
| Quelle | trotz Abgleich nichts Neues: Nintendo-Preise seit 2 Tagen, die Wishlist bei DekuDeals seit 3, Wechselkurse seit 7 | an |
| Speicher | weniger als 1 GB frei, oder der Datenordner ist nicht beschreibbar. Liegen mehrere Tools auf derselben Platte, reicht der Haken in einem | an |
| Sicherung | die letzte ist älter als drei Tage, oder der Wiederherstellungstest schlug fehl | an |

- Neue Angebote kommen spätestens eine halbe Stunde nach einem Abgleich, alle in einer Nachricht, Störungen ebenso gesammelt.
- Dasselbe Angebot kommt erst wieder, wenn es um weitere 5 % und mindestens 0,50 € günstiger wird, den Zielpreis erreicht oder zwei Tage weg war,
  ein Zielpreis erst, wenn der Preis zwei Tage lang mehr als 3 % darüber lag; dieselbe Störung erst, wenn sie zwei Tage weg war.
- Einzelne Fehlschläge stehen nur in der Statuskarte: Meist gelingt der nächste Versuch.
- Gekaufte Titel und die Sammlung zählen nicht. Was schon läuft, wenn du die Benachrichtigungen oder eine Art von Angeboten einschaltest, gilt als bekannt.
- Von 22 bis 8 Uhr bleibt es still (abschaltbar), nach deutscher Zeit oder der Zeitzone des Containers. Was am Morgen noch gilt, kommt dann.
- Kommt eine Nachricht nicht an, steht der Grund in der Karte, und das Tool versucht es nach einer halben Stunde wieder. Steht das Tool selbst still, kann es nichts melden.
- Das Token bleibt auf dem Server: nicht in der Sicherung, nie zurück an den Browser. Trägst du eine andere Adresse ein, verlangt das Tool es neu.

**Ein Zugang für alle Tools** (ab 1.7.92): Teilen sich die Tools die [Geräteliste](#ein-gerät-alle-tools), liegen Adresse und Token von ntfy
im selben Ordner (`/geraete/ntfy.json`). Du trägst sie einmal ein, und jedes Tool, das diese Ablage kennt, benutzt sie. Am Stack ändert sich nichts,
wenn das Volume `geraete` schon eingehängt ist; ohne das Volume bleibt alles wie bisher.

- Je Tool bleiben: ein und aus, Kanal, Auswahl der Meldungen und die Adresse zum Antippen.
- Mit dem Haken „Eigene Adresse und eigenes Token“ nimmt der eShop-Kompass seinen eigenen Zugang. Er ist von selbst gesetzt, wenn beim ersten
  Start mit 1.7.92 hier schon ein anderer Zugang eingetragen war.
- Den gemeinsamen Zugang ändert nur ein freigeschaltetes Gerät, auch bei ausgeschaltetem Gast-Modus: Sonst könnte jeder im Heimnetz die
  Nachrichten aller Tools umleiten. Eine neue Adresse verlangt auch das Token neu.
- Das Token liegt dort im Klartext, lesbar nur für den Benutzer der Container. Fehlt der Ordner, gilt die letzte Kopie im Datenordner.

### Gast-Modus

Aus, bis du ihn einschaltest: Jeder im Heimnetz darf alles ändern. Eingeschaltet (ab 1.7.61) ändern nur
freigeschaltete Geräte; alle anderen sind Gäste, sehen, suchen, filtern und rechnen wie bisher.

1. Startcode holen: Er steht im Protokoll des Containers in der Zeile „Gast-Modus: Startcode …“ (gilt einmal,
   bei jedem Start neu).
2. Einstellungen, Karte „Gast-Modus“: Code eingeben und einschalten. Dieser Browser ist das erste
   freigeschaltete Gerät.
3. Weitere Geräte: dort „Weiteres Gerät freischalten“, am neuen Gerät den QR-Code mit der Kamera öffnen, oder auf
   „Gast“ in der Kopfzeile klicken und den Kurzcode eingeben (zehn Minuten gültig, einmal). Entfernen geht in derselben Liste.

Ein Gast sieht zuerst deine Auswahl. Ändert er Korb, Zielpreise oder Kaufplan, liegt seine eigene Auswahl nur in
seinem Browser; der Server rechnet mit ihr, speichert sie aber nicht. Links zu Wishlist und Sammlung, Schlüssel,
gelesene Käufe, bezahlte Beträge, Protokoll und das Nintendo-Konto (Land, Guthaben, Ende der Mitgliedschaft)
schickt der Server Gästen nicht. Der Kaufplan eines Gasts rechnet deshalb ohne dein Guthaben.
In seinen Einstellungen sieht er nur seine Auswahl, die Ansicht, das Freischalten, Version und Quellen.

**Was sehen Gäste?** Das Auge in der Kopfzeile, neben der Version, zeigt dir das Tool wie einem Gast (ab 1.7.83; nur an einem freigeschalteten
Gerät, solange der Gast-Modus an ist). Der Server schickt dann auch nur, was Gäste bekommen, und nimmt keine Änderung an. Ein Klick auf
„Gast“ an derselben Stelle führt zurück. Es gilt für diesen Browser und dieses Tool, bis du es beendest oder den Browser schließt.

#### Ein Gerät, alle Tools

Freiwillig: Pokédex, eShopKompass und VR-Navigator können sich eine Geräteliste teilen (ab 1.7.67). Dann schaltest du ein Gerät einmal frei, und
es gilt überall; entfernen ebenso. Wer in einem Tool ändern darf, darf es damit in allen. An und aus ist der Gast-Modus je Tool (ab 1.7.68),
geschaltet von jedem Tool aus. Wo du noch nie geschaltet hast, geht er mit an, sobald er irgendwo an ist.

1. Einmal ein Volume anlegen (Portainer: Volumes, Add volume), Name `geraete`.
2. In jedem Stack zwei Stellen ergänzen, dann mit „Re-pull image“ aktualisieren:

```yaml
    volumes:
      - eshop-daten:/data
      - geraete:/geraete      # neu

volumes:
  eshop-daten:
  geraete:                    # neu
    external: true
```

3. Jedes Tool einmal am freigeschalteten Gerät öffnen, dann in einem davon unter Einstellungen, „Gast-Modus“ auf „Dieses Gerät überall
   anmelden“. Die bisherigen Geräte ziehen von selbst um.

Ein neues Gerät schaltest du danach in irgendeinem Tool frei; der Browser läuft einmal kurz durch die übrigen. Jeder Name und jede
IP-Adresse zählt im Browser für sich: Öffnest du ein Tool unter einer neuen Adresse, klicke auf „Gast“ und dann auf „In einem anderen
Tool schon freigeschaltet“. Von da an ist die Adresse bekannt. Tools über https und ihre IP-Adressen über http dürfen gemischt sein. Das alles steht zum Nachschlagen auch im
Kasten „Gast-Modus“ unter „Wie ging das noch mal?“. Fällt der Ordner weg, gilt in jedem Tool die letzte Kopie der Liste weiter.

Sind alle Geräte verloren, den Container neu starten; im Protokoll steht ein neuer Startcode. Dasselbe hilft, wenn
die Liste der Geräte beschädigt ist: Dann bleibt das Tool gesperrt. Der Schutz gilt gegen
Versehen und Neugier im eigenen Netz: Ohne HTTPS geht die Kennung eines Geräts unverschlüsselt durchs Netz.

### Tests

    python3 -m unittest tests.test_all
    python3 -m tools.repo_check

Beides läuft in GitHub Actions für jeden Pull Request und jeden Zweig (`tests.yml`) und vor dem
Bau des Image auf `main` (`image.yml`). Die Repository-Prüfung (ab 1.7.32) meldet unbekannte
Dateien im Wurzelverzeichnis, Bilder außerhalb von `docs/bilder/`, Momentaufnahmen, Sicherungen,
Dateien aus dem Datenordner, Protokolle und Wishlist-Kennungen; was absichtlich dazukommt, wird in
`tools/repo_check.py` eingetragen.

Zahlen in Eingaben und gespeicherten Dateien sind immer endlich (ab 1.7.32): NaN und unendlich
weist der Server ab (400 bei JSON-Literalen, sonst bleibt der bisherige Wert), und keine Datei und
keine Antwort enthält sie.

Dazu gehören Tests der Oberfläche ohne Zusatzpakete: Ein Vertragstest prüft, dass der Server jedes
Feld liefert, das die Oberfläche liest (die Liste steht in `UiContractTest.CONTRACT`), und dass jede
Adresse unter `/api/` existiert. Ist ein Chromium da (in GitHub Actions immer, sonst über
`CHROME_BIN`), lädt ein weiterer Test die Seite mit Beispieldaten bei 390 px Breite, geht alle
Reiter und alle Ansichten von Wishlist und Ländern durch und schlägt fehl, wenn eine Ansicht seitlich
scrollt oder ein Skriptfehler auftritt. Ohne Chromium wird er übersprungen.

### Aufbau des Codes

Der Server (`app/server.py`) liefert die Oberfläche aus `app/static/`: `index.html`, `style.css`
und die Teile in `js/`, reines JavaScript ohne Build. Gerechnet wird in `app/planner.py` mit
`cards.py` (Guthabenkarten), `titles.py` (Namen, Käufe, Besitz), `kaufplan.py` und
`membership.py`; der Abgleich steht in `app/sync.py`, die Quellen in `app/sources.py`.

### Prüfumgebung

`tools/replay.py` rechnet eine Momentaufnahme ohne Netz durch: Bewertung, Kaufplan, Sprachen
prüfen und Sammlung, so wie die Oberfläche sie zeigt. Eingaben sind die Dateien aus
„Abgleichsdaten herunterladen“ und „Sicherung herunterladen“. Die Abgleichsdaten enthalten auch
die Verbindungen der Pakete und die DLC-Seiten; den Kaufverlauf aus dem eShop liest die Prüfumgebung
aus der Sicherung. Sie enthalten
deine Wishlist und gehören nicht ins Repository.

    python3 -m tools.replay --abgleich abgleich.json --sicherung sicherung.json
    python3 -m tools.replay ... --szenario konto=PL --szenario kurs=JPY*1.1
    python3 -m tools.replay ... --vergleich origin/main

Es prüft Regeln, die nie verletzt sein dürfen (kein Titel doppelt im Plan oder trotz Sammlung,
jede offene Sprachzeile mit Link, Pakete unter bundles, gültige IDs, kein Kauf ohne Preis, jeder
Füllartikel passt in den Rest), und endet mit Fehlercode 1, wenn eine verletzt ist.
`--vergleich` rechnet dieselben Daten zum selben Zeitpunkt mit einem anderen Git-Stand und
listet, was sich an Urteilen, Plan, offenen Sprachen und Sammlung ändert. Szenarien:
`konto=`, `guthaben=BR:20`, `kurs=JPY*1.1`, `land-aus=`/`land-an=`, `ohne-preis=SLUG`,
`angebot-endet=SLUG`.
