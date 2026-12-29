"""Datenquellen: DekuDeals (Wishlist, Titel-IDs), Nintendo (Preise), Wechselkurse.

Alle Netzabrufe laufen über `fetch(url)`, damit Tests eine Attrappe
einsetzen können.
"""
import codecs
import gzip
import html
import http.cookiejar
import ipaddress
import json
import re
import socket
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import zlib

VERSION = "1.7.94"

# Nur redaktionelle Hinweise zur Bedienung. Keine Laufzeitdaten übernehmen.
NEUIGKEITEN = [
    ("1.7.94", "29.12.2026", [
        "Die Karte „Benachrichtigungen“ steht in den Einstellungen jetzt in allen Tools an derselben Stelle, hinter „Sicherung“.",
    ]),
    ("1.7.93", "29.12.2026", [
        "Die Karte „Benachrichtigungen“ ist jetzt in allen Tools gleich aufgebaut: Adresse, Kanal und Token stehen am PC in einer Reihe, Überschriften und Haken sind überall gleich groß.",
    ]),
    ("1.7.92", "29.12.2026", [
        "Benachrichtigungen: Adresse und Token von ntfy gelten jetzt für alle Tools, die sich die Geräteliste teilen. Einmal eintragen genügt; ändern lassen sie sich nur an einem freigeschalteten Gerät. Wer hier schon einen anderen Zugang eingetragen hat, behält ihn.",
    ]),
    ("1.7.91", "28.12.2026", [
        "Benachrichtigungen kommen seltener: Ein einzelner fehlgeschlagener Abgleich und kleine Preisschwankungen melden sich nicht mehr, Kleinkram nur noch bei erreichtem Zielpreis.",
        "Zu wenig Speicherplatz gilt schon unter 1 GB als Problem, bisher unter 500 MB.",
    ]),
    ("1.7.90", "28.12.2026", [
        "Benachrichtigungen: Jede Art der Meldung hat jetzt ihren eigenen Haken, vom Zielpreis bis zur Sicherung.",
    ]),
    ("1.7.89", "28.12.2026", [
        "Benachrichtigungen aufs Handy: Neue Angebote deiner Wishlist und Störungen kommen über deinen eigenen ntfy-Server. Aus, bis du sie in den Einstellungen unter „Benachrichtigungen“ einrichtest.",
    ]),
    ("1.7.88", "28.12.2026", [
        "Spiele: Ein Spiel mit „1“ an der Konsole und „ja“ online gilt nicht mehr als Einzelspieler. Es bleibt beim Filter „Spieler ab 2“ stehen und sortiert sich bei den Mehrspieler-Spielen ein.",
        "Geklärte Spielerzahlen zählen jetzt auch für Filter und Sortierung.",
    ]),
    ("1.7.87", "23.12.2026", [
        "Einstellungen in der Gast-Ansicht: Der Hinweis heißt jetzt „Du befindest dich in der Gast-Ansicht.“ und steht nicht mehr fett.",
    ]),
    ("1.7.86", "23.12.2026", [
        "Schneller geöffnet: Jede Antwort des Servers kommt rund 40 ms früher an, und Kaufplan und Körbe lädt der Browser nur neu, wenn sich etwas geändert hat.",
        "Gespeicherte Bilder behält der Browser 30 Tage statt einen.",
    ]),
    ("1.7.85", "23.12.2026", [
        "Schneller geöffnet, vor allem über eine langsame Leitung: Der Browser behält die Oberfläche und lädt nach einem Update nur die geänderten Teile. Preise und Listen lädt er nur neu, wenn sich etwas geändert hat; gefragt wird weiter bei jedem Öffnen.",
    ]),
    ("1.7.84", "23.12.2026", [
        "Kopfzeile: Die Knöpfe stehen in Pokédex, eShopKompass und VR-Navigator jetzt gleich: Version, Auge oder „Gast“, dann die übrigen, überall mit demselben Abstand. „?“ steht dafür hinter dem Auge. Am Handy stehen Name und Knöpfe in einer Zeile, der Stand darunter.",
        "Einstellungen in der Gast-Ansicht: „Gast-Ansicht beenden“ steht als eigener Knopf unter dem Hinweis statt am Ende des Satzes.",
    ]),
    ("1.7.83", "23.12.2026", [
        "Neu in der Kopfzeile, neben der Version: das Auge „Als Gast anzeigen“ (nur an freigeschalteten Geräten, solange der Gast-Modus an ist). Ein Klick zeigt das ganze Tool so, wie Gäste es sehen, ein Klick auf „Gast“ an derselben Stelle führt zurück.",
    ]),
    ("1.7.82", "23.12.2026", [
        "Alle auf- und zuklappen: Die Wishlist klappt ihre DLC-Gruppen über die beiden Symbole in der Leiste, auch am Handy. Neu stehen sie auch unter „Wartet“ und „Gekauft“ in Jetzt; in „Ohne offene DLC“ der Sammlung ersetzen sie die Textlinks.",
    ]),
    ("1.7.81", "23.12.2026", [
        "Sammlung: Das Suchfeld heißt wie im VR-Navigator „Name, Entwickler oder Genre suchen“. Gesucht wird wie bisher auch im Publisher.",
    ]),
    ("1.7.80", "23.12.2026", [
        "Gekauft: Die Titel eines Kaufs führen zu ihrem Spiel in der Sammlung, ein DLC zu seinem Hauptspiel. Steht ein Titel dort noch nicht, sagt es „noch nicht in der Sammlung“; er kommt dazu, sobald er in deiner DekuDeals-Sammlung eingetragen und abgeglichen ist.",
    ]),
    ("1.7.79", "23.12.2026", [
        "Schriftgrößen wie im VR-Navigator: Filter der Sammlung, Tabellen im Kaufplan und in den Einstellungen sowie kleine Marken sind etwas größer, halbe Pixelgrößen sind weg.",
    ]),
    ("1.7.78", "23.12.2026", [
        "Die Symbole „alle aufklappen“ und „alle zuklappen“ werden grau, wenn sie nichts ändern würden: aufklappen, wenn schon alles offen ist, zuklappen, wenn nichts offen ist.",
    ]),
    ("1.7.77", "23.12.2026", [
        "Sammlung, Spiele: Mischungen und Filter klappen unter dem neuen Knopf „Filter“ in der Leiste zu. Am Handy starten sie zugeklappt, am PC offen; jedes Gerät merkt sich deine Wahl. Die Zahl am Knopf zeigt, wie viele Filter wirken.",
        "„alle aufklappen“ und „alle zuklappen“ sind in der Sammlung jetzt zwei Symbole vor den Ansichten, wie im VR-Navigator.",
    ]),
    ("1.7.76", "23.12.2026", [
        "Switch-2-Spiele bekommen ihr Titelbild von Nintendo. Die Nintendo-Suche nennt es für sie an anderer Stelle und auf einem anderen Bildserver, deshalb fehlte es bisher. Die Bilder kommen mit dem nächsten Abgleich.",
        "Ein Paket ohne eigenes Bild, etwa eine Deluxe Edition, zeigt das Bild des enthaltenen Spiels.",
    ]),
    ("1.7.75", "23.12.2026", [
        "Guthabenkarten: Ein hoher Shop-Preis bis zum Dreifachen des Werts zählt als echter Preis, die Karte wird dann einfach nicht genutzt. Erst nach 30 Tagen durchgehend auffällig teuer erinnert „Kartenpreise prüfen“.",
        "„Kartenpreise prüfen“ nennt den Grund, etwa einen fehlenden Abruf, statt immer „von Hand eingetragen“.",
    ]),
    ("1.7.74", "23.12.2026", [
        "Online-Mitgliedschaft: Die verbleibenden Tage sind farbig, grün über 60 Tage, violett ab 60 und rot ab 14 Tagen.",
    ]),
    ("1.7.73", "23.12.2026", [
        "Vermerkst du einen Schritt als gekauft, schlagen „Passt dazu“ und „Passt in den Rest“ dessen Titel sofort nicht mehr vor, im Plan, auf den Länderkarten und im Korb. Bisher standen sie dort noch bis zum nächsten Abgleich.",
        "Was schon in deiner Sammlung steht, schlägt „Passt dazu“ ebenfalls nicht mehr vor.",
    ]),
    ("1.7.72", "22.12.2026", [
        "Einstellungen: Der Zustand steht als farbige Marke hinter Status und Abgleich, auch zugeklappt und in allen drei Tools gleich.",
        "Gast-Modus: Geräte und Tools stehen am PC nebeneinander, die Tools heißen dort wie in ihrer eigenen Kopfzeile.",
        "Überschriften der Einstellungen sind so groß wie in den anderen beiden Tools, Tabellen nur noch so breit wie nötig.",
    ]),
    ("1.7.71", "22.12.2026", [
        "Öffnest du die Tools über https, meldet sich ein neues Gerät jetzt auch unter ihren IP-Adressen (http) mit an. Bisher hieß es dort „gerade nicht erreichbar“.",
    ]),
    ("1.7.70", "22.12.2026", [
        "Im Kasten „Gast-Modus“ haben die Listen der Geräte und der Tools jetzt sichtbaren Abstand zueinander, und am Handy sind ihre Knöpfe ganz zu sehen.",
        "„Weiteres Gerät freischalten“ ist dort nicht mehr hell gefüllt; so sehen nur noch Hauptknöpfe aus.",
    ]),
    ("1.7.69", "22.12.2026", [
        "Der Wiederherstellungstest meldet keinen Fehler mehr, wenn Guthabenkarten eingetragen sind: Beim Einlesen einer Sicherung bleibt jetzt auch erhalten, wann du die Kartenpreise zuletzt geprüft hast.",
        "Schlägt der Test doch einmal fehl, nennt er das genaue Feld, und nach einem Update prüft er gleich noch einmal.",
    ]),
    ("1.7.68", "22.12.2026", [
        "Teilen sich die Tools eine Geräteliste, schaltest du den Gast-Modus jetzt für jedes Tool einzeln an und aus, und zwar von jedem Tool aus. Die Geräte gelten weiter überall.",
        "Neu im Kasten „Gast-Modus“: „Wie ging das noch mal?“ erklärt in wenigen Sätzen, was bei einem neuen Gerät, einer neuen Adresse, einem neuen Tool oder ohne freigeschaltetes Gerät zu tun ist.",
    ]),
    ("1.7.67", "22.12.2026", [
        "Gast-Modus: Pokédex, eShopKompass und VR-Navigator können sich jetzt eine Geräteliste teilen. Ein Gerät schaltest du dann einmal frei, und es gilt in allen Tools, auch unter ihrer IP-Adresse; entfernen genauso.",
        "Dafür braucht es einmal einen gemeinsamen Ordner im Stack, die Zeilen stehen in der README unter „Ein Gerät, alle Tools“. Ohne ihn bleibt alles wie bisher.",
    ]),
    ("1.7.66", "22.12.2026", [
        "Die Einstellungen eines Gasts sind jetzt aufgebaut wie deine: Jede Karte klappt ganz ein, sagt auch zugeklappt das Wichtigste und merkt sich ihren Stand.",
        "Ein Klick auf „Gast“ in der Kopfzeile führt direkt zum Feld für den Code. Bei der Ansicht ist markiert, welche Farben gerade gelten.",
        "Verwirft ein Gast seine eigene Auswahl, geht das mit „Rückgängig“ zurück.",
    ]),
    ("1.7.65", "22.12.2026", [
        "Einstellungen neu geordnet, in allen drei Tools gleich: Status, Länder, Regeln, Sprachen, Käufe, Abgleich, Sicherung, Gast-Modus. Jede Karte klappt ganz ein, sagt auch zugeklappt das Wichtigste und merkt sich ihren Stand.",
        "Neue Karte „Status“: ob alles in Ordnung ist und wenn nicht, warum; dazu letzter und nächster Abgleich, Sicherung, Speicherplatz und ein Leistungstest auf Klick.",
        "Das Tool sichert deine Eingaben jeden Tag selbst im Datenordner und vor jedem Einlesen, die letzten 14 bleiben. Einmal im Monat prüft es, ob sich die jüngste Sicherung wieder einlesen lässt.",
        "Wird der Speicherplatz knapp (unter 2 GB frei), steht das über allen Ansichten. Neue Bilder warten dann, Preise laufen weiter.",
    ]),
    ("1.7.64", "22.12.2026", [
        "Bricht beim Laden die Verbindung ab, bleibt die Seite nicht mehr leer: Sie lädt sich bis zu zweimal selbst neu und sagt danach, was fehlt. Bis die Daten da sind, steht „Lädt …“ da.",
    ]),
    ("1.7.63", "22.12.2026", [
        "Gast-Modus: Ist die Liste der freigeschalteten Geräte beschädigt, bleibt das Tool jetzt gesperrt. Vorher durfte dann jeder wieder ändern. Hinein geht es mit dem Startcode.",
    ]),
    ("1.7.62", "22.12.2026", [
        "Gast-Modus: Weitere Geräte lassen sich per QR-Code oder Link freischalten. „Weiteres Gerät freischalten“ zeigt beides neben dem Code; am Handy genügt die Kamera.",
    ]),
    ("1.7.61", "22.12.2026", [
        "Gast-Modus: Eingeschaltet können nur noch freigeschaltete Geräte etwas ändern. Alle anderen sehen Wishlist, Preise und Sammlung, suchen, filtern und rechnen wie bisher.",
        "Korb, Zielpreise und Änderungen am Kaufplan bleiben bei Gästen in ihrem eigenen Browser.",
        "Einschalten: Einstellungen, Kasten „Gast-Modus“, mit dem Startcode aus dem Protokoll des Containers. Ohne Einschalten bleibt alles wie vorher.",
    ]),
    ("1.7.60", "22.12.2026", [
        "Plakat: Der Name steht in einer Zeile und endet bei Bedarf mit „…“. So sind alle Streifen gleich niedrig, und vom Bild bleibt mehr sichtbar.",
    ]),
    ("1.7.59", "22.12.2026", [
        "Plakat: Die Plakate sind höher, so hoch wie im VR-Navigator. Der Streifen verdeckt dadurch deutlich weniger vom Bild.",
    ]),
    ("1.7.58", "22.12.2026", [
        "Sammlung · Spiele: In den Kacheln steht Metacritic wieder unter dem Bild bei den Angaben. Im Plakat bleibt die Wertung unten rechts.",
    ]),
    ("1.7.57", "22.12.2026", [
        "Kacheln und Plakat: Die Zusatzangaben und die Metacritic-Wertung im Bild haben wieder einen dichteren Grund, der Streifen unter dem Namen deckt minimal mehr.",
    ]),
    ("1.7.56", "22.12.2026", [
        "Plakat: Der Streifen unter dem Namen und die Zusatzangaben oben rechts sind durchsichtiger, vom Bild ist mehr zu sehen.",
        "Sammlung · Spiele: Kacheln und Plakat zeigen die Metacritic-Wertung in ihrer Farbe unten rechts, das Plakat zeigte bisher keine.",
        "Kacheln zeigen Zusatzangaben wie Mein Stand, Switch 2 und GameShare oben rechts im Bild statt hinter dem Namen.",
    ]),
    ("1.7.55", "22.12.2026", [
        "Reißt die Verbindung zum Server kurz ab (WLAN, VPN), lädt die Oberfläche ihre Daten bis zu zweimal neu, statt gleich einen Fehler zu zeigen.",
    ]),
    ("1.7.54", "22.12.2026", [
        "Plakat: so groß wie die Kacheln, und der Name steht auf einem festen, dunklen Streifen, auf jedem Bild gut lesbar (höchstens zwei Zeilen, ganz in der Hoverkarte).",
    ]),
    ("1.7.53", "21.12.2026", [
        "Zustand der Quellen: Hat eine Quelle ein Problem, steht unter der Zeit, wann sie zuletzt erfolgreich war. So siehst du, seit wann Daten fehlen.",
    ]),
    ("1.7.52", "21.12.2026", [
        "Bilder laden schneller: Kacheln, Plakat, Vorschau und Hoverkarte nehmen eine verkleinerte Kopie der großen Titelbilder, die dein Browser einmal anlegt; solange ein großes Titelbild noch nicht gespeichert ist, steht das schon gespeicherte von Nintendo da.",
        "Der Abgleich speichert bis zu 200 Bilder je Lauf statt 80, und der Server hält die Verbindung für viele Bilder offen.",
        "Marken und Blasen sitzen auch in Firefox mittig zum Text daneben.",
        "Kacheln und Plakat: Ein Klick auf die Kopfzeile über einem aufgeklappten Titel klappt ihn zu, statt die Ansicht neu zu sortieren. Sortieren geht in Liste und Vorschau.",
        "Plakat: Zusatzangaben wie Switch 2, GameShare oder „ohne Deutsch“ stehen oben rechts im Bild auf fester Fläche statt am Namen.",
    ]),
    ("1.7.51", "17.12.2026", [
        "Alle Marken und Blasen (Urteil, Wechselstufe, DLC, Chips, Filter) sitzen mittig in ihrem Rahmen, Rahmen und Text gehen zusammen.",
        "Rabatt in Blau jetzt auch bei DLC auf der Wishlist in der Sammlung; „nicht im eShop gefunden“ steht in der Tabelle nur noch bei den Preisen.",
        "Zusatzinhalte ohne Hauptspiel-Link bei DekuDeals (etwa „DLC Pack 1“) stehen nicht mehr als Spiel in der Sammlung.",
        "Bilder erscheinen erst, wenn ihr Format feststeht, und springen nicht mehr, auch nicht in der Hoverkarte oder beim Reiterwechsel.",
        "Einstellungen: Abstand unter der Sprungleiste, rechts „alle aufklappen · alle zuklappen“ wie im VR-Navigator; der Speicherplatz zählt nie zweimal zugleich.",
    ]),
    ("1.7.50", "17.12.2026", [
        "Titel ohne Bild von Nintendo bekommen Szenen und Hülle von IGDB, sonst ein Titelbild von SteamGridDB (nur bei genau gleichem Namen).",
        "Die Schlüssel stehen jetzt wie im VR-Navigator zusammen unter Quellen, „Konten und Schlüssel“: IGDB und neu SteamGridDB.",
    ]),
    ("1.7.49", "17.12.2026", [
        "Je Titel höchstens fünf Szenen neben dem Titelbild. Das spart Platz; ältere Szenen darüber räumt der Bildspeicher weg.",
        "Neu unter Einstellungen, Sicherung: der Speicherplatz auf dem Server wie im Pokédex, mit Balken und Stufe für Stufe aufklappbar, die Bilder nach Art.",
    ]),
    ("1.7.48", "17.12.2026", [
        "Die Pfeile zum Blättern in den Einzelheiten bleiben sichtbar, auch bei Bildern mit unscharfem Hintergrund.",
        "Vorschau und Kacheln flackern beim Auf- und Zuklappen nicht mehr.",
        "Die Ansicht-Knöpfe bekommen beim Zeigen einen Rahmen wie im VR-Navigator, Text und Zeichen im Plakat rücken enger zusammen.",
    ]),
    ("1.7.47", "17.12.2026", [
        "Das große Bild ist jetzt das schärfere Titelbild des eShops (titledb), das von Nintendo Europa nur noch, wenn es keins gibt.",
        "Feinschliff: Blasen wie „mittel“ auf Höhe des Texts, „Trailer suchen“ mittig zum Dreieck, Spalten der Sammlung zwischen alter und neuer Breite.",
    ]),
    ("1.7.46", "17.12.2026", [
        "Bilder in anderem Format, etwa quadratische, stehen mittig vor einer unscharfen Fassung desselben Bilds statt zwischen grauen Balken.",
    ]),
    ("1.7.45", "17.12.2026", [
        "Hoverkarten auch am Namen des Spiels über einer DLC-Gruppe der Wishlist und an jedem DLC in Sammlung · DLC.",
        "Sammlung · Spiele: Die Spalten rücken nach links, Genre bekommt mehr Platz.",
        "„Trailer suchen“ mit rotem Dreieck, Platzhalter im Plakat tiefer und mittig, Blasen wie „mittel“ sitzen auf Höhe des Texts.",
    ]),
    ("1.7.44", "17.12.2026", [
        "In den Einzelheiten blätterst du nach dem Titelbild durch die Szenen des eShops: Pfeile, Wischen oder Pfeiltasten, ein Klick öffnet die Großansicht.",
        "Darunter sucht „Trailer suchen“ das Video auf YouTube. Fehlt das Bild von Nintendo, steht das Titelbild des eShops da.",
    ]),
    ("1.7.43", "17.12.2026", [
        "Hintergründe und Flächen haben jetzt dieselben Farben wie im VR-Navigator: hell ein kühles Grau statt Beige, dunkel leicht bläulich.",
    ]),
    ("1.7.42", "17.12.2026", [
        "Bilder, die nicht im Format 2:1 vorliegen, erscheinen ganz statt beschnitten, in Karten, Kacheln, Vorschau und Einzelheiten.",
        "In der Wishlist ist die Suche breiter, rechts daneben stehen Liste, Tabelle, Korb und die Ansichten; Sortieren und Filter folgen darunter.",
    ]),
    ("1.7.41", "17.12.2026", [
        "Die Karten beim Überfahren eines Namens heben sich mit leicht getöntem Hintergrund und ruhigem grauem Rahmen ab.",
    ]),
    ("1.7.40", "17.12.2026", [
        "Wishlist und Sammlung · Spiele zeigen Bilder: Rechts in der Leiste wählst du zwischen Liste, Vorschau, Kacheln und Plakat. Die Wahl merkt sich jede Seite.",
        "Fährst du mit der Maus über einen Namen, zeigt eine Karte Bild, Preis, Spieler, Genres und Beschreibung, auch in Tabelle, Korb, Kaufplan und bei den DLC.",
        "Aufgeklappte Einzelheiten zeigen das Bild links. In Sammlung · Spiele ist die Spalte Genre schmaler, damit die Namen mehr Platz haben.",
    ]),
    ("1.7.39", "17.12.2026", [
        "Die Bilder deiner Spiele und Wünsche speichert das Tool nach und nach im Datenordner, rund 80 je Abgleich. Fehlt ein Bild bei Nintendo, merkt es sich das und fragt erst nach zwei Monaten wieder.",
    ]),
    ("1.7.38", "17.12.2026", [
        "Der Abgleich liest bei Nintendo die Bilder deiner Spiele mit, und für die Titel der Wishlist jetzt auch Genre, Spieler und Kurzbeschreibung. Angezeigt werden sie mit den neuen Ansichten in einer der nächsten Versionen.",
    ]),
    ("1.7.37", "16.12.2026", [
        "Das Lesezeichen „JP-Sprachen lesen“ liest auch die japanischen Namen deiner Sammlung, wenn ein Kauf aus Japan offen ist. So ordnen sich auch neue Switch-2-Titel zu, die titledb noch nicht kennt. Bitte das Lesezeichen einmal neu anlegen.",
    ]),
    ("1.7.36", "16.12.2026", [
        "Käufe aus anderen Ländern ordnet das Tool viel öfter selbst der Sammlung zu: Das Land kommt aus der Währung des Betrags, DLC finden ihr Spiel auch mit anders sortiertem oder übersetztem Namen.",
        "Das Lesezeichen „Käufe lesen“ liest die Shop-ID eines Kaufs mit, wenn Nintendo sie liefert. Bitte einmal neu anlegen und „alles neu lesen“.",
        "Guthabenkarten nur mit Wert, ohne Preis und ohne Link, rechnet das Tool zum Kurs des Tages. Für sie erscheint „Kartenpreise prüfen“ nicht mehr.",
        "Drei Widersprüche bei den Spielerzahlen sind mit Quelle geklärt: Fall Guys online bis 32, Nintendo Switch Sports Resort online bis 16, Stardew Valley an einer Konsole bis 4.",
    ]),
    ("1.7.35", "15.12.2026", [
        "Die Versionsnummer steht als kleine Pille rechts in der Kopfzeile neben dem Knopf für die Ansicht. Nach einem Update ist sie farbig, bis du den Hinweis quittierst.",
        "Der Hinweis „Neu in Version …“ nennt gleich die Punkte der neuen Version, mit „Alle Versionen“ und „Verstanden“.",
        "„Was ist neu?“ zeigt die komplette Versionsgeschichte seit der ersten Veröffentlichung, nicht nur die letzten Versionen.",
    ]),
    ("1.7.34", "14.12.2026", [
        "Ein Klick auf die Versionsnummer in der Kopfzeile öffnet „Was ist neu?“.",
        "Nach einem Update erscheint unter der Kopfleiste ein Hinweis. Mit „Gelesen“ blendest du ihn in diesem Browser aus.",
    ]),
    ("1.7.33", "13.12.2026", [
        "Beim Scrollen bleiben die Spaltenüberschriften unter der Kopfleiste oder oben im eigenen Scrollbereich der Tabelle sichtbar.",
    ]),
    ("1.7.31", "18.11.2026", [
        "„Kartenpreise prüfen“ nur noch, wenn eine Karte von Hand eingetragene Werte nutzt.",
    ]),
    ("1.7.30", "13.11.2026", [
        "„Zu erledigen“ in Jetzt klappbar, zugeklappt mit Zahl der Einträge.",
    ]),
    ("1.7.29", "02.11.2026", [
        "Sortierte Spalte mit Richtung in der Sortieren-Auswahl.",
    ]),
    ("1.7.28", "02.11.2026", [
        "Zeile bleibt beim Aufklappen stehen, Hover im Darkmode dunkler.",
    ]),
    ("1.7.27", "02.11.2026", [
        "Tooltips mit Bestpreis, Zeile unter der Maus, Mein Stand ohne Zucken.",
    ]),
    ("1.7.26", "02.11.2026", [
        "Mein Stand als Grafik, Preisverlauf mit ✕, überm Bestpreis, gutem Preis und Links.",
    ]),
    ("1.7.25", "02.11.2026", [
        "Zeichen von Mein Stand so kräftig wie Favorit und ignorieren.",
    ]),
    ("1.7.24", "02.11.2026", [
        "Mein Stand „ignorieren“, Backlog pink, Stern fett.",
    ]),
    ("1.7.23", "02.11.2026", [
        "Hinweis „günstiger anderswo“ unter „sonst“ nur, wenn das Land auch den Preis hier unterbietet.",
    ]),
    ("1.7.22", "02.11.2026", [
        "Kartenpreise schonender: Pause 6 s, Ruhe nach Sperre je Shop, Seiten je Abgleich aus der letzten Sperre gelernt, von Hand nur Karten älter als 6 Stunden.",
    ]),
    ("1.7.21", "02.11.2026", [
        "„sonst“ auch in Deutschland, sobald ein Titel dort einen Vergleich hat.",
    ]),
    ("1.7.20", "02.11.2026", [
        "Teile einer Edition aus dem Namen erschließen („Spiel: X Edition“ enthält den DLC „X Upgrade Pack“).",
    ]),
    ("1.7.19", "02.11.2026", [
        "„sonst“ nennt ein günstigeres Land außerhalb des Plans, Preisverlauf „alle an · alle aus“, Sprachen Japan kurz mit Einzelheiten im Tooltip, Selbstprüfung misst den Anteil kaufbarer Titel.",
    ]),
    ("1.7.18", "27.10.2026", [
        "Link #spiele?o=<slug> öffnet ein Spiel aufgeklappt.",
    ]),
    ("1.7.17", "27.10.2026", [
        "/api/sammlung gibt die Zeile der Ansicht „Spiele“ mit (kv).",
    ]),
    ("1.7.16", "27.10.2026", [
        "Sammlung für andere Tools im eigenen Netz lesbar (/api/sammlung).",
    ]),
    ("1.7.15", "27.10.2026", [
        "Dunkle Ansicht: Grundschrift gedeckter, hell nur Name, aktiver Reiter, Überschriften und große Summen.",
    ]),
    ("1.7.14", "27.10.2026", [
        "Spiele: alle aufklappen · alle zuklappen.",
    ]),
    ("1.7.13", "27.10.2026", [
        "Hinweis zum IGDB-Schlüssel verlinkt dev.twitch.tv.",
    ]),
    ("1.7.12", "27.10.2026", [
        "Kurzbeschreibung gedeckter und markierbar ohne Umklappen.",
    ]),
    ("1.7.11", "27.10.2026", [
        "Kurzbeschreibung je Spiel von Nintendo Europa (deutsch, sonst englisch) unter Mein Stand.",
        "Angaben der Switch-2-Edition nur noch klein unten mit Tooltip.",
    ]),
    ("1.7.10", "27.10.2026", [
        "Protokollzeile „Switch-2-Editionen“: Spiele mit Upgrade-Paket nach eigener Seite, einer Seite für beide Fassungen, ohne eigenen Eintrag und offen.",
    ]),
    ("1.7.9", "27.10.2026", [
        "Wertung der Switch-2-Edition: Metacritic geht immer vor (Edition, sonst Switch-1-Seite), OpenCritic nur ohne Metacritic, das der Edition zuerst.",
    ]),
    ("1.7.8", "27.10.2026", [
        "Switch-2-Edition nach erstem echten Abgleich: Umleitung auf die Suche gilt als keine Seite, Spiele mit einer Seite für beide Fassungen brauchen keinen Abruf, Wertungen nur zusammen von einer Seite.",
    ]),
    ("1.7.7", "27.10.2026", [
        "Symbole hinter dem Titel in festem Kasten mittig zur Zeile (nichts springt mehr), ✓ und ★ größer, Einzelheiten im Dunkeln auf Seitengrund.",
    ]),
    ("1.7.6", "27.10.2026", [
        "Spiele: Filter USK, Aufklappen rückt nach und bleibt unten, Einzelheiten zwischen Liste und Seitengrund, Mein Stand ruhiger und ohne springende Knöpfe, Symbole kräftiger und höher.",
        "Pfeil der Kopfzeile wieder davor.",
        "Gewählte Filterknöpfe nicht fett.",
    ]),
    ("1.7.5", "27.10.2026", [
        "Wishlist-Tabelle rund viermal schneller (ein Zahlenformat je Währung), Reiter rot unterstrichen, gewählte Knöpfe gleich hell, DLC-Aktionen wieder bündig rechts, Kopfzeile der Sammlung in beiden Ansichten gleich und klappbar, Einzelheiten dunkler abgesetzt mit deutlicherem Mein Stand, USK 16/18 farbig, GameShare-Marke ohne Rand, ○ und ▷ höher.",
    ]),
    ("1.7.4", "27.10.2026", [
        "Switch-2-Edition: mit Upgrade-Paket liest der Abgleich auch die Seite der Edition und nimmt Spieler, Wertung und Spielzeit von dort.",
        "Spiele: Spielzeit vor Genre, GameShare-Marke blau, Einzelheiten abgesetzt mit farbigen Wertungen und Mein Stand unter den mittleren Spalten, farbige Symbole.",
        "DLC-Kopf wieder farbig.",
        "Abgleich automatisch abschaltbar.",
    ]),
    ("1.7.3", "27.10.2026", [
        "Spiele: alle Genres als sanft farbige Blasen nach Verwandtschaft, Metacritic fein gestuft Rot–Gelb–Grün vor dem Genre, breitere Titelspalte, „aus: …“ kurz, Spieler sortieren nach Höchst- dann Mindestzahl, Einzelheiten wieder untereinander mit Mein Stand rechts.",
        "DLC-Ansicht: Zahlen klappbar unter der Kopfzeile.",
    ]),
    ("1.7.2", "27.10.2026", [
        "Koop genau über IGDB (mit Schlüssel, 30 Spiele je Abgleich, halbjährlich), GameShare aus Nintendos Liste als Marke und Spielweise, Liste „Widersprüche“ unter „Zustand der Quellen“ mit Klarstellungen samt Quelle (app/klarstellungen.json), Seitenkennung von Nintendo Europa.",
    ]),
    ("1.7.1", "27.10.2026", [
        "Mein Stand je Spiel (Backlog, angefangen, durchgespielt, Favorit) mit Filter und Mischung „Aus dem Backlog“, Sprachen von Nintendo Europa („ohne Deutsch“ am Namen), Mitgliedschaft im Tooltip von Online.",
    ]),
    ("1.7.0", "27.10.2026", [
        "Spiele als ruhige Tabelle: einzeilig, sortierbare Köpfe, Spieler unter einem Kopf, Genre-Blasen von Nintendo in fester Reihenfolge, Metacritic mit OpenCritic grau-kursiv, Pakete als ihre Spiele mit „aus“, Einzelheiten neu geordnet (USK, Story/insgesamt, DLC-Farben).",
    ]),
    ("1.6.2", "27.10.2026", [
        "Sammlung zählt Spiele statt Einträge, Umschalter fest oben, „Spiele“ ohne ≈ und vollständig, Nintendo prüft Spieler je Spielweise.",
        "Abgleichsdaten-Knopf wieder links.",
    ]),
    ("1.6.1", "26.10.2026", [
        "Sammlung mit Ansicht „Spiele“: Genre, Spieler, Koop, Wertung, Spielzeit und Jahr je Spiel, ≈ je Quelle, Filter, Mischungen, Überrasch mich, Filter in der Adresse.",
    ]),
    ("1.6.0", "26.10.2026", [
        "Spielinfos der Sammlung: DekuDeals beim DLC-Schritt (Genre, Spieler, Modi, Wertung, Spielzeit, Erscheinen), Nintendo-Europa-Suche bestätigt.",
    ]),
    ("1.5.3", "26.10.2026", [
        "„Alle Angebote zeigen“ unter „enden bald“, nur auf Klick und bis zum Zuklappen.",
    ]),
    ("1.5.2", "26.10.2026", [
        "Aktualisieren auch unter Quellen und Abgleich.",
        "Zahl bei „enden bald“ und „Neu“ im Angebots-Blau.",
    ]),
    ("1.5.1", "26.10.2026", [
        "„enden bald“ mit Titeln in Textfarbe und jedem Datum hervorgehoben.",
        "Urteil öffnet den Preisverlauf (Wartet, Hinweise, Am nächsten dran, Wishlist).",
    ]),
    ("1.5.0", "26.10.2026", [
        "Einstellungen nach dem Aufbau des VR-Navigators: Regeln und Gebühren zusammen, Quellen und Abgleich mit Klappen und Zustand der Quellen, offene Punkte als Zahl in der Sprungleiste, WISHLIST_URL nur noch Startwert.",
    ]),
    ("1.4.5", "26.10.2026", [
        "Sprachseiten bestätigen titledb weiter auch für Spiele ohne fehlende DLC, aber nachrangig und im Protokoll getrennt genannt.",
    ]),
    ("1.4.4", "26.10.2026", [
        "Abgleich fragt Japan- und Amerika-Seiten nur für Spiele, deren DLC noch fehlen (wie „Sprachen prüfen“).",
    ]),
    ("1.4.3", "26.10.2026", [
        "IGDB-Schlüssel in den Einstellungen eintragen.",
    ]),
    ("1.4.2", "26.10.2026", [
        "Verbindungstest fragt Spielinfos auch bei DekuDeals, GameShare-Liste, Wikidata und IGDB (optionaler Schlüssel) ab.",
    ]),
    ("1.4.1", "26.10.2026", [
        "Verbindungstest prüft Spielinfos der Sammlung (Europa-Suche, Shopseite).",
    ]),
    ("1.4.0", "26.10.2026", [
        "„Wartet“ statt „Nicht im Plan“, „Gekauft“ als Raster.",
    ]),
    ("1.3.1", "26.10.2026", [
        "Hinweiszeilen selbst klappbar im Raster, Verweise ohne Unterstreichung, DLC-Preis zu DekuDeals.",
    ]),
    ("1.3.0", "26.10.2026", [
        "Korb in Jetzt übernehmen, Was wäre wenn, Hinweise auf endende und neue Angebote, Suche in Auswahlfeldern.",
    ]),
    ("1.2.0", "26.10.2026", [
        "Titel zieht beim Dazunehmen aus einem anderen Schritt um, DLC zweizeilig in Tabelle und Korb, Tooltip am Abstand zum Bestpreis, Bestpreisspalte bleibt stehen.",
    ]),
    ("1.1.15", "20.10.2026", [
        "Eingerückte DLC der Wishlist in normaler Schrift.",
    ]),
    ("1.1.14", "20.10.2026", [
        "Alle DLC-Gruppen der Wishlist auf einmal auf- oder zuklappen.",
    ]),
    ("1.1.13", "20.10.2026", [
        "DLC-Zeile der Wishlist-Gruppen unter dem Spiel, Zahlen farbig.",
    ]),
    ("1.1.12", "20.10.2026", [
        "DLC-Gruppen der Wishlist klappbar.",
    ]),
    ("1.1.11", "20.10.2026", [
        "Titelspalte der Wishlist-Liste vertikal mittig.",
    ]),
    ("1.1.10", "20.10.2026", [
        "DLC in der flachen Wishlist-Liste zweizeilig wie in den Karten.",
    ]),
    ("1.1.9", "20.10.2026", [
        "DLC in Käufen und Wishlist zuverlässiger erkannt.",
    ]),
    ("1.1.8", "20.10.2026", [
        "Wishlist „ohne DLC“, DLC in den Käufen wie in den Karten.",
    ]),
    ("1.1.7", "20.10.2026", [
        "Sammlung, Aktionen bündig unter „alle DLC ignorieren“.",
    ]),
    ("1.1.6", "20.10.2026", [
        "Tooltip an der Kopfzeile von Genau/Fast Null.",
    ]),
    ("1.1.5", "20.10.2026", [
        "DLC-Namen kürzen auch bei verschiedenen Apostrophen.",
    ]),
    ("1.1.4", "20.10.2026", [
        "DLC in Schritt und Länderkarte zweizeilig.",
    ]),
    ("1.1.3", "20.10.2026", [
        "„ohne Verlauf“ unter „am Bestpreis“ im Plan.",
    ]),
    ("1.1.2", "20.10.2026", [
        "Fast Null nennt beide Reste in einer Einheit.",
    ]),
    ("1.1.1", "20.10.2026", [
        "Null-Zeilen klappbar, Urteil-Spalte schmaler.",
    ]),
    ("1.1.0", "20.10.2026", [
        "Auf Null kommen.",
    ]),
    ("1.0.5", "20.10.2026", [
        "Tiefstpreis nur aus Beträgen mit Währung.",
    ]),
    ("1.0.4", "20.10.2026", [
        "Andere Länder klappt unter seiner Zeile auf.",
    ]),
    ("1.0.3", "20.10.2026", [
        "Plan zurücksetzen, andere Länder schneller.",
    ]),
    ("1.0.2", "20.10.2026", [
        "Sammlung, Zahlen ohne Offenes grün.",
    ]),
    ("1.0.1", "20.10.2026", [
        "Sammlung, Urteil führt zu den Einzelheiten.",
    ]),
    ("1.0.0", "20.10.2026", [
        "Geprüft, robust, vollständig beschrieben.",
    ]),
    ("0.99.7", "20.10.2026", [
        "Kleinkram der Oberfläche.",
    ]),
    ("0.99.6", "20.10.2026", [
        "Sammlung nach der Checkliste.",
    ]),
    ("0.99.4", "20.10.2026", [
        "Oberfläche einheitlich nach der Checkliste.",
    ]),
    ("0.99.3", "20.10.2026", [
        "Preise je Zeile im Schritt.",
    ]),
    ("0.99.2", "20.10.2026", [
        "Daten und Abgleich robuster.",
    ]),
    ("0.99.0", "20.10.2026", [
        "Schnellerer Seitenaufbau.",
    ]),
    ("0.98.1", "20.10.2026", [
        "„Passt dazu“ wieder immer, ohne Doppel aus dem Rest.",
    ]),
    ("0.98.0", "20.10.2026", [
        "Kleinkram nie von selbst, „Nicht im Plan“ klappbar mit Links.",
    ]),
    ("0.97.0", "20.10.2026", [
        "„Nicht im Plan“ wie die Tabellen des Plans.",
    ]),
    ("0.96.0", "20.10.2026", [
        "Karten ohne Lücken, „Nicht im Plan“ neu, schneller.",
    ]),
    ("0.95.1", "20.10.2026", [
        "Herausgenommenes nicht gleich wieder vorschlagen.",
    ]),
    ("0.95.0", "20.10.2026", [
        "Nichts still im Hintergrund.",
    ]),
    ("0.94.0", "20.10.2026", [
        "Eine Karte überall.",
    ]),
    ("0.93.1", "20.10.2026", [
        "Preisverlauf rechnet mit dem Zeitpunkt des Abrufs.",
    ]),
    ("0.93.0", "20.10.2026", [
        "Wartender Kleinkram je Land mit Summe, Vorschlag bei voller Karte.",
    ]),
    ("0.92.0", "19.10.2026", [
        "Kleinkram unter 2 € füllt nur den Rest und ist nur bis 2 % über dem Bestpreis „kaufen“.",
    ]),
    ("0.91.0", "19.10.2026", [
        "Doppelpunkte an Konto und Guthaben, alle auf- und zuklappen in der Sammlung, Legende geprüft.",
    ]),
    ("0.90.0", "19.10.2026", [
        "Sammlung verlinkt DLC-Namen und Preise zu DekuDeals, Mitgliedschaftslink am Namen, Doppelpunkte.",
    ]),
    ("0.89.0", "19.10.2026", [
        "Tastatur und Bildschirmleser.",
    ]),
    ("0.88.0", "19.10.2026", [
        "Ablaufdatum der Mitgliedschaft nach einem vermerkten Kauf vorschlagen.",
    ]),
    ("0.87.0", "19.10.2026", [
        "Tiefstpreis für 1 Monat und Familie mit Erweiterungspaket aus eigener Aufzeichnung.",
    ]),
    ("0.85.0", "19.10.2026", [
        "Korb am Handy ein Land nach dem anderen, Rechnung zum Aufklappen.",
    ]),
    ("0.84.0", "19.10.2026", [
        "Notbetrieb wird angezeigt.",
    ]),
    ("0.83.0", "19.10.2026", [
        "Kaufplan prüft Schritte als Paket.",
    ]),
    ("0.82.5", "19.10.2026", [
        "Land und Preis in der Erinnerung an die Mitgliedschaft springen zum Kasten, Knopf wieder „ansehen“.",
    ]),
    ("0.82.4", "19.10.2026", [
        "Erinnerung an die Mitgliedschaft springt sichtbar zum Kasten.",
    ]),
    ("0.82.3", "19.10.2026", [
        "DekuDeals-Links ohne Land behalten die dort eingestellte Länderansicht.",
    ]),
    ("0.82.2", "19.10.2026", [
        "Gekaufte Pässe bleiben zugeordnet, nachdem sie aus den fehlenden DLC fallen.",
    ]),
    ("0.82.1", "19.10.2026", [
        "Rabatt und Aufpreis in grünen Zellen nicht fett, im dunklen Thema ohne Grund.",
    ]),
    ("0.81.3", "19.10.2026", [
        "Gekaufte DLC bleiben zugeordnet, Klappzeile „Nicht in der Sammlung“.",
    ]),
    ("0.81.2", "19.10.2026", [
        "titledb-Angaben ohne Punktlinie, Käufe nach Dringlichkeit sortiert.",
    ]),
    ("0.81.1", "19.10.2026", [
        "Aufpreis rot und Rabatt blau auch auf dunkelgrünen Zellen.",
    ]),
    ("0.81.0", "19.10.2026", [
        "Preiszelle zweizeilig auch in der Tabelle, Käufe besser erkannt.",
    ]),
    ("0.80.0", "19.10.2026", [
        "Abgleich von Hand übergeht Ruhezeiten.",
    ]),
    ("0.79.0", "19.10.2026", [
        "Pässe, Switch 2 Editionen und Käufe „A + B“ erkennen.",
    ]),
    ("0.78.0", "19.10.2026", [
        "Einstellungen einheitlich, Käufe ruhiger.",
    ]),
    ("0.77.1", "19.10.2026", [
        "„Passt dazu“ nur nah am Bestpreis.",
    ]),
    ("0.77.0", "19.10.2026", [
        "Startseite schneller, Käufe aufgeräumt, Japan-Namen ohne Wochensperre.",
    ]),
    ("0.76.0", "19.10.2026", [
        "Käufe aufgeräumt, Suche ohne Akzente, DLC-Gruppen.",
    ]),
    ("0.75.0", "19.10.2026", [
        "Titel im Kaufplan am Handy als kleine Karten.",
    ]),
    ("0.74.0", "19.10.2026", [
        "Andere Länder am Schritt, Länderkarten ohne eigenen Reiter.",
    ]),
    ("0.73.0", "19.10.2026", [
        "Korb als Ansicht der Wishlist.",
    ]),
    ("0.72.0", "19.10.2026", [
        "Reiter Wishlist mit DLC beim Spiel, fehlende DLC dazunehmen.",
    ]),
    ("0.71.0", "19.10.2026", [
        "Käufe in den Einstellungen, selbst eingeordnet, englische Namen über titledb.",
    ]),
    ("0.70.0", "19.10.2026", [
        "Korb zweizeilig, Rest füllen mit Paaren, Favicon.",
    ]),
    ("0.69.0", "19.10.2026", [
        "Mitgliedschaft in Korb und Plan, Käufe als Frage, JP-Lesezeichen mit titledb-Titeln.",
    ]),
    ("0.68.1", "14.10.2026", [
        "Käufe lesen: ganzen Verlauf auf Wunsch neu lesen.",
    ]),
    ("0.68.0", "14.10.2026", [
        "Rückmeldungen zu Mitgliedschaft, Jetzt, Korb und Käufen.",
    ]),
    ("0.66.0", "14.10.2026", [
        "Anleitung in der README, titledb nur bei neuer Datei.",
    ]),
    ("0.65.0", "14.10.2026", [
        "Oberfläche klar.",
    ]),
    ("0.64.0", "14.10.2026", [
        "Abrufe robust, nichts still löschen.",
    ]),
    ("0.63.0", "14.10.2026", [
        "Rechnung dicht.",
    ]),
    ("0.62.1", "14.10.2026", [
        "Amazon-Preise in Landeswährung, Plausibilität, Suchfeld mit ×.",
    ]),
    ("0.62.0", "14.10.2026", [
        "Eigene Angebote für Titel, etwa Codes bei Amazon Japan.",
    ]),
    ("0.61.0", "14.10.2026", [
        "DLC-Fassung per Programm-ID, Amazon-Preise lesen, Korb wie Titel-Tabelle.",
    ]),
    ("0.60.0", "14.10.2026", [
        "DLC-Region überall markiert, Korb neu gedacht, Mitgliedschaft von Hand.",
    ]),
    ("0.59.0", "14.10.2026", [
        "Korb als eigener Reiter, Ansichtsschalter überall rechts.",
    ]),
    ("0.58.0", "14.10.2026", [
        "Mitgliedschaft von Nintendos Seite, JP-Lesezeichen ohne Zwischenablage.",
    ]),
    ("0.57.1", "13.10.2026", [
        "Einstellungen als Karten, Mitgliedschaft sortierbar und als Füllhinweis.",
    ]),
    ("0.57.0", "13.10.2026", [
        "Online-Mitgliedschaft in vier Varianten.",
    ]),
    ("0.56.3", "13.10.2026", [
        "Titel-Tabelle fensterhoch, Leiste langsamer, Länder einklappbar.",
    ]),
    ("0.56.2", "13.10.2026", [
        "Kopfleiste ruhiger, Titel-Tabelle ohne Spalt, Mitgliedschaft aufgeräumt.",
    ]),
    ("0.56.1", "13.10.2026", [
        "Mitgliedschaft mit Links und Farben, Sperre gilt für alle DekuDeals-Schritte.",
    ]),
    ("0.56.0", "13.10.2026", [
        "Online-Mitgliedschaft im Reiter Jetzt.",
    ]),
    ("0.55.1", "13.10.2026", [
        "Feinschliff nach Rückmeldungen zu 0.55.",
    ]),
    ("0.55.0", "13.10.2026", [
        "Hell, dunkel, System als Umschalter, Lesezeichen leichter anlegen.",
    ]),
    ("0.54.1", "13.10.2026", [
        "Jede DekuDeals-Seite einmal je Abgleich, Obergrenzen, Aufräumen nach 180 Tagen.",
    ]),
    ("0.54.0", "13.10.2026", [
        "Übersicht der Abrufe, eine Protokollzeile je Schritt, sparsamere Abrufe.",
    ]),
    ("0.53.6", "13.10.2026", [
        "Farben nach Rückmeldung, Kopierknöpfe, Mitgliedschaftspreise über eShop-IDs.",
    ]),
    ("0.53.5", "13.10.2026", [
        "Marke in Nintendo-Rot, Länderliste am Bestpreis, Kartenfarben, Mitgliedschafts-Probe.",
    ]),
    ("0.53.4", "13.10.2026", [
        "Ersparnis gegen den nächstbesten Preis, Sprachzeile klarer.",
    ]),
    ("0.53.3", "13.10.2026", [
        "Feinschliff nach Rückmeldungen zu 0.53, Güte für fehlende DLC, Verbindungstest repariert.",
    ]),
    ("0.53.2", "13.10.2026", [
        "Verbindungstest prüft Preisquellen der Online-Mitgliedschaft.",
    ]),
    ("0.53.1", "13.10.2026", [
        "Sammlung übersichtlicher.",
    ]),
    ("0.53.0", "13.10.2026", [
        "Faktor für Guthabenkarten, Europa-Sprachen fehlender DLC, Farben der Titeltabelle.",
    ]),
    ("0.52.1", "13.10.2026", [
        "Guthabenpreise in fester Reihenfolge, Aufschlag je Land entfällt.",
    ]),
    ("0.52.0", "13.10.2026", [
        "Zu erledigen: kostenlose DLC, Pass statt Teile, Erinnerung an Käufe lesen.",
    ]),
    ("0.51.0", "13.10.2026", [
        "Sprachspalte kompakt, ID-Zeile im Protokoll klarer.",
    ]),
    ("0.50.1", "13.10.2026", [
        "Pakete Teil 2: Pässe gruppiert, „stimmt nicht“, nicht mehr erhältliche DLC.",
    ]),
    ("0.50.0", "13.10.2026", [
        "Pakete und Verbindungen, Besitz über Pakete abgeleitet.",
    ]),
    ("0.49.3", "13.10.2026", [
        "Käufe ohne Land im Schlüssel, keine Doppelten nach Länderwechsel.",
    ]),
    ("0.49.2", "13.10.2026", [
        "Käufe lesen mit einer Seite Überlappung.",
    ]),
    ("0.49.1", "13.10.2026", [
        "Käufe lesen nur bis zum letzten lückenlosen Stand.",
    ]),
    ("0.49.0", "13.10.2026", [
        "Käufe aus dem eShop-Kaufverlauf zählen als Besitz.",
    ]),
    ("0.48.2", "13.10.2026", [
        "DLC, die ein Hauptspiel aus der Region brauchen, in der Tabelle markiert.",
    ]),
    ("0.48.1", "13.10.2026", [
        "Stand der ID-Suche nach titledb im Protokoll.",
    ]),
    ("0.48", "13.10.2026", [
        "Planpreise in Titelliste und Länderkarten, seltener suchen.",
    ]),
    ("0.47.2", "13.10.2026", [
        "Europa-Sprachen ohne Angabe nur noch monatlich.",
    ]),
    ("0.47.1", "13.10.2026", [
        "Rabatt blau, über Bestpreis rot, klareres Protokoll.",
    ]),
    ("0.47", "13.10.2026", [
        "DLC ohne ID wöchentlich über titledb, DekuDeals seltener.",
    ]),
    ("0.46.1", "13.10.2026", [
        "Preisabruf nach Netzfehler neu, nur gültige Nintendo-IDs.",
    ]),
    ("0.46", "13.10.2026", [
        "Japan- und Amerika-IDs fehlender DLC über titledb.",
    ]),
    ("0.45.4", "13.10.2026", [
        "Felder unter Regeln eingeklappt.",
    ]),
    ("0.45.3", "13.10.2026", [
        "Aufgeklappte Listen unter Sprachen prüfen bleiben beim Sortieren offen.",
    ]),
    ("0.45.2", "13.10.2026", [
        "Sprachwörter mit Zusatz im Tooltip übersetzen.",
    ]),
    ("0.45.1", "13.10.2026", [
        "Gelesene Sprachen im Tooltip auf Deutsch.",
    ]),
    ("0.44.6", "13.10.2026", [
        "Abgleichsdaten mit Protokoll herunterladen.",
    ]),
    ("0.44.5", "13.10.2026", [
        "Abweichende Programm-ID ohne Kandidaten macht die Japan-ID nicht mehr fraglich.",
    ]),
    ("0.44.4", "13.10.2026", [
        "Stand der ID-Suche fehlender DLC im Protokoll.",
    ]),
    ("0.44.3", "13.10.2026", [
        "Pakete in Amerika über bundles statt titles.",
    ]),
    ("0.44.2", "13.10.2026", [
        "Nicht Kaufbares wieder in der Sprachliste, unten einsortiert.",
    ]),
    ("0.44.1", "13.10.2026", [
        "titledb lädt neue IDs gleich, nicht Kaufbares nicht mehr in der Sprachliste.",
    ]),
    ("0.44", "13.10.2026", [
        "titledb für neue IDs am nächsten Tag, nicht kaufbare offene Einträge zugeklappt.",
    ]),
    ("0.43", "13.10.2026", [
        "Abweichende Japan-ID: titledb-Kandidat oder „ID fraglich“.",
    ]),
    ("0.42", "12.10.2026", [
        "Japan-IDs mit titledb abgleichen.",
    ]),
    ("0.41", "12.10.2026", [
        "Falsche IDs erkennen und einmal neu suchen.",
    ]),
    ("0.40", "12.10.2026", [
        "Sprachen fehlender DLC über die Seite des Spiels.",
    ]),
    ("0.39.2", "12.10.2026", [
        "Lesezeichen heißt wieder „JP-Sprachen lesen“.",
    ]),
    ("0.39.1", "12.10.2026", [
        "Browser-Helfer mit Kopieren-Knopf, DLC über die Seite des Spiels.",
    ]),
    ("0.39", "12.10.2026", [
        "Japan-Sprachen aus titledb und per Browser-Helfer.",
    ]),
    ("0.38.1", "12.10.2026", [
        "Japan-Sprache monatlich abfragen, nintendo.co.jp-Probe entfernt.",
    ]),
    ("0.38", "12.10.2026", [
        "Reste aus der Durchsicht von 0.35, Verbindungstest liest robots.txt richtig.",
    ]),
    ("0.37", "12.10.2026", [
        "Sortieren per Klick auf Spaltenköpfe, Länderspalten nach Bestpreisen.",
    ]),
    ("0.36", "12.10.2026", [
        "Sammlung raus aus dem Kaufplan, Rest blockiert nicht mehr, Japan-Sprachen neu.",
    ]),
    ("0.35.2", "12.10.2026", [
        "Titel nennt gekaufte und aussortierte Switch-2-Wege als Grund.",
    ]),
    ("0.35.1", "12.10.2026", [
        "Sprachabruf schonend und robust gegen Sperren.",
    ]),
    ("0.35", "12.10.2026", [
        "Sprache einmal je Titel und Region, dauerhaft und mit Aufräumen.",
    ]),
    ("0.34", "12.10.2026", [
        "Probe für Sprachangaben von nintendo.co.jp im Verbindungstest.",
    ]),
    ("0.33", "12.10.2026", [
        "Preise fehlender DLC der Sammlung.",
    ]),
    ("0.32", "12.10.2026", [
        "DLC in der Sammlung abhaken oder ignorieren.",
    ]),
    ("0.31", "12.10.2026", [
        "Angebotsrhythmus in den Einzelheiten, Titel als Link zur Startseite.",
    ]),
    ("0.30", "12.10.2026", [
        "Füllartikel für den Rest im Kaufplan.",
    ]),
    ("0.29", "12.10.2026", [
        "Abgleich einige Minuten nach jedem Start.",
    ]),
    ("0.28", "12.10.2026", [
        "Reiter Sammlung mit allen Spielen.",
        "Sprachliste in Gruppen.",
    ]),
    ("0.27", "12.10.2026", [
        "€-Zeichen an Eurobeträgen, Grund bei kein Urteil, Sprachliste klarer.",
        "Abo-Inhalte von Nintendo Switch Online zählen nicht als fehlende DLC.",
    ]),
    ("0.26", "12.10.2026", [
        "Sicherung mit eigener Preisaufzeichnung.",
    ]),
    ("0.25", "12.10.2026", [
        "Kartenpreise der Länder im Kaufplan zuerst lesen.",
    ]),
    ("0.24", "12.10.2026", [
        "Kaufplan kauft nur einen Weg zur Switch 2.",
    ]),
    ("0.23", "12.10.2026", [
        "Komplett-Editionen gegen Einzelkauf.",
    ]),
    ("0.22", "12.10.2026", [
        "Switch-2-Edition oder Upgrade-Paket.",
    ]),
    ("0.21", "12.10.2026", [
        "Sammlung mit Zusatzinhalten.",
    ]),
    ("0.20", "12.10.2026", [
        "Rückkehr nach Deutschland mit Schwelle, gg.deals ausgebaut, Kleinigkeiten.",
    ]),
    ("0.19.1", "12.10.2026", [
        "Länderkarten zeigen dauerhaft günstige Normalpreise wie der Kaufplan.",
    ]),
    ("0.19", "12.10.2026", [
        "Urteil misst den günstigsten Preis jetzt, blockierender Rest verhindert Wechsel im Plan.",
    ]),
    ("0.18", "12.10.2026", [
        "Einstellungen nach Häufigkeit geordnet.",
    ]),
    ("0.17", "12.10.2026", [
        "Neue Oberfläche: Reiter Jetzt, Titel, Länder.",
        "Feste Farben, Preis und Wechsel getrennt.",
    ]),
    ("0.16", "12.10.2026", [
        "Logikbasis: Bestpreis aus 24 Monaten Verlauf, ein Urteil für alle Länder, Wechselgewinn gegen die Alternative, Rest vor einem Wechsel.",
    ]),
    ("0.15.2", "12.10.2026", [
        "Tiefstpreise bei Spielen für Switch und Switch 2 richtig lesen.",
    ]),
    ("0.15.1", "12.10.2026", [
        "Vorhandenes Guthaben zählt im Paket zum Kurs.",
    ]),
    ("0.15", "12.10.2026", [
        "Guthaben passend zum Einkauf, Sprachliste mit Nintendo-Angaben, Preisvergleich kompakter.",
    ]),
    ("0.14.1", "12.10.2026", [
        "Legende im Preisvergleich, Landestief je Zelle, bündige Zielspalte.",
    ]),
    ("0.14", "12.10.2026", [
        "Urteil und Pakete messen am Bestpreis aller Länder.",
    ]),
    ("0.13", "12.10.2026", [
        "Guthabenländer ohne Karte entscheiden nicht, Gebühr je Bestellung, Cashback-Hinweis.",
    ]),
    ("0.12", "12.10.2026", [
        "Abstand zum Optimum, Ersparnis ohne Rest, Zielpreis-Vorschlag, Sprachen Amerika und von Hand.",
    ]),
    ("0.11", "12.10.2026", [
        "Typischer Angebotspreis, Bestpreis im Preisvergleich, DE-Marke, Einstellungen gegliedert.",
    ]),
    ("0.10.1", "12.10.2026", [
        "Protokoll sichtbar, Eneba-Bestpreis, gg.deals-Sperre.",
    ]),
    ("0.10", "11.10.2026", [
        "Deutschland mit Guthaben, Kaufprotokoll, Selbstprüfung.",
    ]),
    ("0.9.2", "11.10.2026", [
        "Unglaubhafte Kartenpreise und ungeprüfte Sprachen entscheiden nicht mehr.",
    ]),
    ("0.9.1", "11.10.2026", [
        "Eneba-Servicegebühr als fester Betrag plus Anteil.",
    ]),
    ("0.9", "11.10.2026", [
        "Kartenpreise je Land von gg.deals.",
    ]),
    ("0.8.1", "11.10.2026", [
        "Servicegebühr des Kartenshops auf gelesene Preise.",
    ]),
    ("0.8", "11.10.2026", [
        "Preisverlauf aus der eigenen Aufzeichnung.",
    ]),
    ("0.7", "11.10.2026", [
        "Kaufplan und Tooltip „allein gekauft“.",
    ]),
    ("0.6.4", "11.10.2026", [
        "Günstigere deutsche Guthabenkarten senken die Vergleichsbasis.",
    ]),
    ("0.6.3", "11.10.2026", [
        "Karten aus einer Datei ergänzen.",
    ]),
    ("0.6.2", "11.10.2026", [
        "Guthabenkarten-Preise von der Shopseite.",
    ]),
    ("0.6.1", "11.10.2026", [
        "Ehrlich abrufen, Schätzungen kennzeichnen, Urteil in Euro.",
    ]),
    ("0.6", "11.10.2026", [
        "Preise mit allen Kosten, Sammlung, geteilter Korb.",
    ]),
    ("0.5", "11.10.2026", [
        "Radar, Bestpreise, Wechselstufen, Sprachen, Karten mit Links.",
    ]),
    ("0.4.1", "11.10.2026", [
        "Doppelte Wishlist-Einträge und Händler-Tiefstpreise beheben.",
    ]),
    ("0.4", "11.10.2026", [
        "Erste Veröffentlichung.",
    ]),
]

# Das Tool gibt sich immer als es selbst zu erkennen. Antwortet eine Quelle mit
# einer Sperre (403, 429) oder einer Prüfseite, hört es auf, statt sich zu tarnen.
USER_AGENT = f"eshop-kompass/{VERSION} (privates Wishlist-Tool)"
BLOCKED = (403, 429)

NINTENDO_PRICE_URL = "https://api.ec.nintendo.com/v1/price"
FX_URL = "https://open.er-api.com/v6/latest/EUR"
FX_FALLBACK_URL = "https://api.frankfurter.dev/v1/latest?from=EUR"

def blocked_target(url):
    """Grund, warum das Tool eine Adresse nicht abruft, sonst "" (0.82). Abgerufen wird nur das
    öffentliche Internet: Eigene Links (Karten, Angebote) könnten sonst Geräte im Heimnetz oder
    den Server selbst ansprechen. Geprüft wird jede Adresse, die der Name ergibt; lässt er sich
    hier nicht auflösen (etwa hinter einem Proxy), entscheidet der Abruf selbst."""
    p = urllib.parse.urlsplit(str(url or ""))
    if p.scheme not in ("http", "https"):
        return "nur http und https"
    if p.username or p.password:
        return "Adresse mit Zugangsdaten"
    try:
        port = p.port or (443 if p.scheme == "https" else 80)
        infos = socket.getaddrinfo(p.hostname or "", port, proto=socket.IPPROTO_TCP)
    except (OSError, ValueError, UnicodeError):
        return ""
    for info in infos:
        try:
            ip = ipaddress.ip_address(str(info[4][0]).split("%")[0])
        except ValueError:
            continue
        if not ip.is_global:
            return "Adresse nicht öffentlich"
    return ""


class _SafeRedirect(urllib.request.HTTPRedirectHandler):
    """Weiterleitungen nur ins öffentliche Internet (0.82)."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        why = blocked_target(newurl)
        if why:
            raise urllib.error.URLError(f"Weiterleitung abgelehnt: {why}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


_opener = urllib.request.build_opener(
    urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()), _SafeRedirect)


class FetchError(Exception):
    def __init__(self, url, status, detail=""):
        super().__init__(f"{status} bei {url} {detail}".strip())
        self.url, self.status = url, status


MAX_BODY = 20 << 20      # größte Antwort, gepackt und entpackt (0.99.1): Shopseiten haben unter 2 MB


def _inflate(raw, wbits):
    d = zlib.decompressobj(wbits)
    out = d.decompress(raw, MAX_BODY + 1)
    if len(out) > MAX_BODY:
        raise ValueError("Antwort zu groß")
    return out


def _decode(raw, enc):
    if enc == "gzip":
        return _inflate(raw, 16 + zlib.MAX_WBITS)
    if enc == "deflate":
        try:
            return _inflate(raw, zlib.MAX_WBITS)
        except zlib.error:
            return _inflate(raw, -zlib.MAX_WBITS)
    return raw


def request(url, ua=None, timeout=25, encoding="gzip, deflate", data=None, headers=None):
    """HTTP GET ohne Ausnahme: liefert Status, Text und Kopfdaten für die Diagnose. Mit `data`
    ein POST (IGDB im Verbindungstest), `headers` ergänzt die Kopfzeilen."""
    extra, headers = headers, {
        "User-Agent": ua or USER_AGENT,
        "Accept": "text/html,application/json;q=0.9,*/*;q=0.8",
        "Accept-Language": "de-DE,de;q=0.9,en;q=0.7",
        "Accept-Encoding": encoding,
    }
    cur = amazon_currency(url)
    if cur:
        # Amazon rechnet für Besucher aus Deutschland in Euro um (bis 0.62 als Yen gelesen).
        # Die Währungswahl der Seite selbst ist ein Cookie; er stellt die Landeswährung ein.
        headers["Cookie"] = f"i18n-prefs={cur}"
    headers.update(extra or {})
    req = urllib.request.Request(url, data=data, headers=headers)
    out = {"url": url, "status": 0, "text": "", "enc": "", "server": "", "error": ""}
    out["error"] = blocked_target(url)
    if out["error"]:
        return out
    try:
        try:
            resp = _opener.open(req, timeout=timeout)
        except urllib.error.HTTPError as e:
            resp = e                      # Fehlerseiten haben auch einen Inhalt
        with resp:
            raw = resp.read(MAX_BODY + 1)
            if len(raw) > MAX_BODY:
                raise ValueError("Antwort zu groß")
            out["status"] = getattr(resp, "status", None) or resp.getcode()
            out["enc"] = (resp.headers.get("Content-Encoding") or "").lower()
            out["server"] = resp.headers.get("Server") or ""
            if out["enc"] not in ("", "identity", "gzip", "deflate") and encoding != "identity":
                return request(url, ua, timeout, "identity", data, extra)   # z. B. Brotli
            charset = resp.headers.get_content_charset() or "utf-8"
            out["text"] = _decode(raw, out["enc"]).decode(charset, errors="replace")
    except Exception as e:                # Zeitüberschreitung, DNS, TLS
        out["error"] = str(e)[:160]
    return out


def head(url, timeout=20):
    """Nur die Kopfdaten (HEAD), für Proben großer Dateien: Status, Größe, Stand."""
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": USER_AGENT})
    why = blocked_target(url)
    if why:
        return {"status": 0, "error": why, "size": None, "modified": None, "etag": None}
    try:
        try:
            resp = _opener.open(req, timeout=timeout)
        except urllib.error.HTTPError as e:
            resp = e
        with resp:
            return {"status": getattr(resp, "status", None) or resp.getcode(), "error": "",
                    "size": resp.headers.get("Content-Length"), "modified": resp.headers.get("Last-Modified"),
                    "etag": resp.headers.get("ETag")}
    except Exception as e:
        return {"status": 0, "error": str(e)[:160], "size": None, "modified": None, "etag": None}


def file_stamp(h):
    """Kennzeichen eines Dateistands aus den Kopfdaten (ETag, sonst Datum und Größe), None ohne."""
    if not h or h.get("status") != 200:
        return None
    if h.get("etag"):
        return h["etag"]
    return f"{h['modified']}|{h['size']}" if h.get("modified") and h.get("size") else None


def fetch(url, timeout=25, ua=None):
    """HTTP GET, gibt Text zurück. Wirft FetchError mit Statuscode."""
    r = request(url, ua, timeout)
    if r["error"]:
        raise FetchError(url, 0, r["error"])
    if r["status"] >= 400:
        raise FetchError(url, r["status"])
    return r["text"]


def fetch_bytes(url, timeout=25, limit=4 << 20):
    """HTTP GET für Bilder (1.7.39): gibt Bytes zurück, höchstens `limit`. Wirft FetchError mit Statuscode."""
    why = blocked_target(url)
    if why:
        raise FetchError(url, 0, why)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "image/*"})
    try:
        with _opener.open(req, timeout=timeout) as resp:
            raw = resp.read(limit + 1)
    except urllib.error.HTTPError as e:
        raise FetchError(url, e.code)
    except Exception as e:
        raise FetchError(url, 0, str(e)[:160])
    if len(raw) > limit:
        raise FetchError(url, 0, "Bild zu groß")
    return raw


_plain_fetch = fetch      # echter Abruf; Tests setzen eigene Funktionen ein


# ---------------------------------------------------------------- DekuDeals

_WISHLIST_RE = re.compile(r"dekudeals\.com/(?:wishlist|collection)/([A-Za-z0-9]+)")
# Titel-Links: nur echte Verweise (<a href>), deren Pfad nach dem Kürzel endet.
# So zählen Unterpfade wie /items/123/add nicht als eigener Titel.
_ITEM_LINK_RE = re.compile(
    r"""<a\b[^>]*?\bhref\s*=\s*["']?(?:https?://(?:www\.)?dekudeals\.com)?"""
    r"""/items/([A-Za-z0-9][A-Za-z0-9_\-]*)(?=["'?#\s>])""", re.I)
# Ersatz, falls die Seite ihre Verweise anders schreibt
_ITEM_LOOSE_RE = re.compile(
    r"""(?:(?<=["'=(\s>])|(?<=dekudeals\.com))/items/([A-Za-z0-9][A-Za-z0-9_\-]*)(?=["'?#\s>)]|$)""")
_URL_RE = re.compile(r"""https?://[^\s"'<>]+""")
# Nintendo-IDs beginnen mit 700 (7001 Spiel, 7005 DLC, 7007 Paket); andere 14-stellige
# Zahlen in Links (Kennungen, Zeitstempel) sind keine
_NSUID_RE = re.compile(r"(?<!\d)(700\d{11})(?!\d)")
NSUID_OK = re.compile(r"^700\d{11}$")
_TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.S | re.I)
_PARENT_RE = re.compile(
    r"""DLC for[^<]*(?:<(?!a\b)[^>]*>[^<]*)*<a\b[^>]*href=["']?[^"'>\s]*?/items/([A-Za-z0-9_\-]+)"""
    r"""[^>]*>([^<]*)""", re.S | re.I)
_SCRIPT_RE = re.compile(r"<(script|style)\b.*?</\1>", re.S | re.I)

attempts = []       # Protokoll des letzten DekuDeals-Abrufs, für die Diagnose


def _norm(page_html):
    return (page_html or "").replace("\\/", "/")


def page_title(page_html):
    m = _TITLE_RE.search(page_html or "")
    return html.unescape(m.group(1)).strip() if m else ""


def describe(page_html):
    """Kurzbeschreibung einer Seite: Länge, Titel, Treffer, sichtbarer Anfang."""
    return (f"{len(page_html or '')} Zeichen, Titel „{page_title(page_html)[:60]}“, "
            f"{len(parse_wishlist_page(page_html))} Titel-Links, Anfang: {visible_text(page_html)[:140]}")


def visible_text(page_html):
    text = _TAG_RE.sub(" ", _SCRIPT_RE.sub(" ", page_html or ""))
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


# Während eines Abgleichs 0, nach der ersten Sperre (403/429) von DekuDeals deren Status:
# Danach fragt kein Schritt DekuDeals mehr an, bis zum nächsten Abgleich (0.56.1).
# Außerhalb eines Abgleichs (Verbindungstest) None.
deku_blocked = None


def deku_get(url, ok, fetch=fetch):
    """Holt eine DekuDeals-Seite und prüft mit `ok`, ob sie brauchbar ist."""
    global deku_blocked
    del attempts[:]
    if deku_blocked:
        raise FetchError(url, deku_blocked, "(DekuDeals hat gesperrt, nicht angefragt)")
    try:
        text = fetch(url)
    except FetchError as e:
        attempts.append(f"Fehler {e.status or ''} {str(e)[-120:] if not e.status else ''}".strip())
        if e.status in BLOCKED and deku_blocked is not None:
            deku_blocked = e.status
        raise
    if not ok(text):
        attempts.append(describe(text))
        raise FetchError(url, 200, "Seite ohne erwarteten Inhalt")
    return text


_LOW_RE = re.compile(r"All[\s\-]*time low(.{0,1500})", re.S | re.I)
_TAG_RE = re.compile(r"<[^>]+>")
_AMOUNT_RE = re.compile(
    r"(?<![\d.,])(?:\d{1,3}(?:[.,\u00a0\u202f ]\d{3})+|\d+)(?:[.,]\d{1,2})?(?!\d)")


def parse_amount(text):
    """Erste Preisangabe im Text als Zahl: "62,00 kr", "$1.49", "¥1,400", "1.299,00"."""
    m = _AMOUNT_RE.search(text or "")
    if not m:
        return None
    raw = re.sub(r"[\s\u00a0\u202f]", "", m.group(0))
    dec = re.search(r"[.,](\d{1,2})$", raw)
    if dec:
        whole = re.sub(r"[.,]", "", raw[:dec.start()]) or "0"
        return float(f"{whole}.{dec.group(1)}")
    return float(re.sub(r"[.,]", "", raw))


_LOW_TOKEN_RE = re.compile(
    r"digital|physical|"
    r"(?:(?P<pre>[€$¥£₩₪]|(?<![A-Za-z])(?:R\$?|kr|zł|Kč|CHF|Ft|S/))\s?)?"
    r"(?P<num>" + _AMOUNT_RE.pattern + r")"
    r"(?:\s?(?P<suf>[€¥円]|(?:kr|zł|Kč|CHF|Ft|lei)(?![A-Za-z])))?", re.I)


def parse_lows(page_html):
    """Digitale Tiefstpreise einer Artikelseite, einer je Plattform.

    DekuDeals schreibt sie in drei Formen: "Digital: $6.24 Physical: $17.49",
    eine Tabelle "Digital | Physical" mit einer Zeile Werte, oder bei Spielen für
    Switch und Switch 2 eine Zeile je Plattform unter "Physical | Digital". Für den
    eShop-Vergleich zählt nur digital. Plattformnamen wie "Switch 2" sind keine Preise.
    """
    m = _LOW_RE.search(page_html or "")
    if not m:
        return []
    text = html.unescape(_TAG_RE.sub(" ", m.group(1)))
    text = re.split(r"Time range|Historical data", text, maxsplit=1, flags=re.I)[0]
    text = re.sub(r"\(\s*[-−+]?\s*\d+\s*%\s*\)", " ", text)            # (-60%)
    text = re.sub(r"(?:Nintendo\s+)?Switch(?:\s*2)?|\b\d+\s*[my]\b", " ", text, flags=re.I)
    seq = []
    for t in _LOW_TOKEN_RE.finditer(text.replace("\u00a0", " ")):
        w = t.group(0).lower()
        if w in ("digital", "physical"):
            seq.append(w)
        elif t.group("pre") or t.group("suf"):
            # Nur Beträge mit Währung (1.0.5): Zahlen ohne Währung in der Nähe des Abschnitts
            # (Breiten, Prozente, Zähler) lieferten sonst Tiefstpreise wie 768 oder 100
            seq.append(parse_amount(t.group("num")))
    if "digital" not in seq:
        if "physical" in seq:
            return []                         # nur ein Händler-Tiefstpreis bekannt
        return [v for v in seq if isinstance(v, float)][:1]
    head = []
    for v in seq:
        if not isinstance(v, str):
            break
        head.append(v)
    if len(head) > 1:                         # Tabelle: Kopf, dann Werte je Zeile
        values = [v for v in seq[len(head):] if isinstance(v, float)]
        d = head.index("digital")
        return values[d::len(head)]
    out = []                                  # Wort, dann Wert
    for i, v in enumerate(seq):
        if v == "digital" and i + 1 < len(seq) and isinstance(seq[i + 1], float):
            out.append(seq[i + 1])
    return out


def low_snippet(page_html, n=160):
    """Text des Abschnitts „All time low“ für den Verbindungstest (1.0.5): zeigt, was der Leser sieht."""
    m = _LOW_RE.search(page_html or "")
    if not m:
        return "kein Abschnitt „All time low“"
    text = html.unescape(_TAG_RE.sub(" ", m.group(1)))
    return re.sub(r"\s+", " ", text).strip()[:n]


def parse_low(page_html):
    """Digitaler Tiefstpreis einer Artikelseite; bei mehreren Plattformen der höchste,
    damit ein günstigerer Tiefstpreis der anderen Fassung keinen falschen Bestpreis macht."""
    lows = parse_lows(page_html)
    return max(lows) if lows else None


_HIST_RE = r"""<script[^>]*id=["']{}["'][^>]*>(.*?)</script>"""


def parse_history(page_html):
    """Digitaler Tagesverlauf einer Artikelseite: [(Datum, Preis), ...].

    DekuDeals bettet ihn als JSON ein. Die Spalten nennt price_history_indices;
    zählt nur, was digital und nicht physisch ist (der eShop).
    """
    page_html = page_html or ""

    def block(sid):
        m = re.search(_HIST_RE.format(sid), page_html, re.S)
        if not m:
            return None
        try:
            return json.loads(html.unescape(m.group(1)))
        except ValueError:
            return None
    data, idx = block("price_history_data"), block("price_history_indices") or {}
    if not isinstance(data, dict) or not isinstance(data.get("data"), list):
        return []
    cols = [i for i in idx.get("digital") or [] if i and i not in (idx.get("physical") or [])]
    out = []
    for row in data["data"]:
        if not isinstance(row, list) or len(row) < 2 or not isinstance(row[0], str):
            continue
        col = cols[0] if cols else len(row) - 1
        v = row[col] if col < len(row) else None
        if isinstance(v, (int, float)) and v > 0:
            out.append((row[0][:10], float(v)))
    return out


def sale_runs(series, since=None):
    """Angebotsphasen eines Tagesverlaufs: [[Beginn, Tiefstwert, letzter Tag], ...].

    Normalpreis ist der häufigste Preis im Zeitraum, ein Angebot jede Strecke
    mindestens 3 % darunter. Steigt der Normalpreis, zählt der häufigere.
    """
    series = [(d, v) for d, v in series if not since or d >= since]
    if not series:
        return []
    counts = {}
    for _, v in series:
        counts[v] = counts.get(v, 0) + 1
    regular = max(counts, key=lambda v: (counts[v], v))
    runs, run = [], None
    for d, v in series:
        if v < regular * 0.97:
            if run is None:
                run = [d, v, d]
            run[1] = min(run[1], v)
            run[2] = d
        elif run is not None:
            runs.append(run)
            run = None
    if run is not None:
        runs.append(run)
    return runs


def month_lows(series):
    """Tiefster Preis je Monat eines Tagesverlaufs: [[JJJJ-MM, Tiefstwert], ...]. Klein genug
    zum Speichern; der Bestpreis wählt daraus seinen Zeitraum."""
    out = {}
    for d, v in series:
        m = d[:7]
        if v and v > 0 and (m not in out or v < out[m]):
            out[m] = v
    return [[m, out[m]] for m in sorted(out)]


def wishlist_id(url_or_id):
    m = _WISHLIST_RE.search(url_or_id or "")
    if m:
        return m.group(1)
    if re.fullmatch(r"[A-Za-z0-9]+", (url_or_id or "").strip()):
        return url_or_id.strip()
    raise ValueError("Kein gültiger DekuDeals-Wishlist-Link")


def parse_wishlist_page(page_html):
    """Slugs der Titel auf einer Wishlist-Seite, in Reihenfolge, ohne Dubletten."""
    seen, out = set(), []
    text = _norm(page_html)
    for slug in _ITEM_LINK_RE.findall(text) or _ITEM_LOOSE_RE.findall(text):
        if slug not in seen:
            seen.add(slug)
            out.append(slug)
    return out


def fetch_wishlist(url_or_id, fetch=fetch, max_pages=30, pause=None, kind="wishlist"):
    """Alle Slugs einer DekuDeals-Liste (Wishlist oder Sammlung) über alle Seiten."""
    wid = wishlist_id(url_or_id)
    slugs, seen = [], set()
    for page in range(1, max_pages + 1):
        url = f"https://www.dekudeals.com/{kind}/{wid}?page={page}"
        # Seite 1 muss Titel enthalten, Folgeseiten dürfen leer sein
        ok = (lambda t: bool(parse_wishlist_page(t))) if page == 1 else (lambda t: True)
        try:
            page_html = deku_get(url, ok, fetch)
        except FetchError as e:
            # DekuDeals verlinkt eine Folgeseite, auch wenn es keine gibt: Die meldet „nicht
            # gefunden“ (4xx). Eine Sperre, ein Serverfehler oder eine Zeitüberschreitung heißt
            # dagegen „nicht lesbar“, sonst gälte eine gekürzte Liste als vollständig (0.64)
            if page > 1 and 400 <= e.status < 500 and e.status not in BLOCKED:
                break
            raise
        new = [s for s in parse_wishlist_page(page_html) if s not in seen]
        if not new:
            break
        slugs.extend(new)
        seen.update(new)
        if pause:
            pause()
    return slugs


_HEADING_RE = re.compile(r"<h([1-6])\b[^>]*>(.*?)</h\1\s*>", re.S | re.I)
_ANCHOR_RE = re.compile(r"<a\b([^>]*)>(.*?)</a\s*>", re.S | re.I)
_ALT_RE = re.compile(r"""\b(?:alt|title)\s*=\s*["']([^"']+)["']""", re.I)
# Preisangaben und Rabatte, die in einer Kachel neben dem Namen stehen
_PRICE_BITS_RE = re.compile(
    r"(?:[$€£¥]|R\$|MX\$|CA\$|A\$|NZ\$|kr|zł|CHF)\s?\d[\d.,]*|\d[\d.,]*\s?(?:€|zł|kr|CHF)|-?\d+\s?%")
# Abschnitte einer Artikelseite, die auf verwandte Artikel zeigen
RELATED = {"dlc": ("dlc", "add-on", "add-ons"), "included_in": ("included in",), "contains": ("contains",)}


def _link_title(attrs, inner):
    text = re.sub(r"\s+", " ", html.unescape(_TAG_RE.sub(" ", _SCRIPT_RE.sub(" ", inner)))).strip()
    text = re.sub(r"\s+", " ", _PRICE_BITS_RE.sub(" ", text)).strip(" ·|-")
    if not text:
        m = _ALT_RE.search(inner) or _ALT_RE.search(attrs)
        text = html.unescape(m.group(1)).strip() if m else ""
    return text


def parse_related(page_html):
    """Verwandte Artikel einer Artikelseite: DLC, enthalten in (Pakete), enthält.

    DekuDeals setzt über jeden Abschnitt eine Überschrift ("DLC", "Included In",
    "Contains"). Ein Abschnitt reicht bis zur nächsten Überschrift gleicher oder
    höherer Ebene, kleinere Überschriften in den Kacheln gehören dazu. Liefert
    {"dlc": [(Kürzel, Name)], "included_in": [...], "contains": [...], "found": [Abschnitte]},
    in der Reihenfolge der Seite, jedes Kürzel einmal."""
    page_html = _norm(page_html)
    heads = list(_HEADING_RE.finditer(page_html))
    out = {k: [] for k in RELATED}
    found = set()
    for n, h in enumerate(heads):
        name = re.sub(r"\s+", " ", html.unescape(_TAG_RE.sub(" ", h.group(2)))).strip().lower()
        name = re.sub(r"\s*\(?\d+\)?$", "", name)          # "DLC (12)"
        key = next((k for k, names in RELATED.items() if name in names), None)
        if not key:
            continue
        found.add(key)
        level = int(h.group(1))
        end = len(page_html)
        for later in heads[n + 1:]:
            if int(later.group(1)) <= level:
                end = later.start()
                break
        seen = {}
        for a in _ANCHOR_RE.finditer(page_html, h.end(), end):
            m = _ITEM_LINK_RE.match("<a " + a.group(1) + ">")
            if not m:
                continue
            slug = m.group(1)
            title = _link_title(a.group(1), a.group(2))
            if slug not in seen or (not seen[slug] and title):
                seen[slug] = title
        out[key] += [(s, t or s.replace("-", " ")) for s, t in seen.items()
                     if s not in {x for x, _ in out[key]}]
    out["found"] = sorted(found)          # welche Abschnitte die Seite überhaupt hat
    return out


def parse_item_page(page_html):
    """Titel, Hauptspiel (bei DLC) und Nintendo-IDs aus einer Artikelseite."""
    page_html = _norm(page_html)
    title = re.sub(r"\s*\|\s*Deku Deals\s*$", "", page_title(page_html)) or None
    parent = parent_title = None
    m = _PARENT_RE.search(page_html)
    if m:
        parent = m.group(1)
        parent_title = html.unescape(m.group(2)).strip() or None
    nsuids = []
    for href in _URL_RE.findall(html.unescape(page_html)):
        if "nintendo" not in href.lower():
            continue
        for n in _NSUID_RE.findall(href):
            if n not in nsuids:
                nsuids.append(n)
    low = parse_low(page_html)
    # eShop-ID je Land aus den Links der Preistabelle („eshop_de:7008…“), auch dort, wo die
    # Shop-Adresse keine ID trägt (Online-Mitgliedschaft, 0.53.6)
    eshop_ids, eshop_urls = {}, {}
    for cc, n in re.findall(r"eshop_([a-z]{2}):(70\d{12})", page_html):
        eshop_ids.setdefault(cc.upper(), [])
        if n not in eshop_ids[cc.upper()]:
            eshop_ids[cc.upper()].append(n)
    # Shop-Link dieser Zeile, nur Nintendo-Adressen (für die Mitgliedschaft, 0.56.1)
    for tag in re.findall(r"<a\b[^>]*eshop_[a-z]{2}:70\d{12}[^>]*>", page_html):
        cc = re.search(r"eshop_([a-z]{2}):", tag).group(1).upper()
        m = re.search(r"href=['\"](https://[a-z.-]*nintendo\.[a-z.]+/[^'\"]*)['\"]", tag)
        if m and cc not in eshop_urls:
            eshop_urls[cc] = html.unescape(m.group(1))
    return {"title": title, "parent": parent, "parent_title": parent_title,
            "nsuids": nsuids, "eshop_ids": eshop_ids, "eshop_urls": eshop_urls, "low": low, "lows": parse_lows(page_html),
            "history": parse_history(page_html), "related": parse_related(page_html),
            "info": parse_game_info(page_html),
            # Hat die Seite den Abschnitt der Tiefstpreise überhaupt? Ohne ihn bleibt der alte
            # Wert stehen, statt still zu verschwinden (0.64: ein geänderter Seitenaufbau löscht nichts)
            "low_found": bool(_LOW_RE.search(page_html))}


# Spielinfos einer Artikelseite (1.6.0): Kasten „Details“ mit „Bezeichnung: Wert“. Gelesen wird der
# sichtbare Text, damit ein anderes HTML drumherum nichts ändert; jede Angabe reicht bis zur nächsten
# bekannten Bezeichnung
_INFO_LABELS = ("MSRP", "Release date", "Genres?", "Number of players", "Developers?", "Publishers?",
                "Download size", "Metacritic", "OpenCritic", "How Long To Beat", "ESRB Rating", "PEGI Rating",
                "USK Rating", "Play modes", "Languages", "Platforms?", "Supported play modes")
_INFO_LABEL_RE = re.compile(r"(?<![\w-])(" + "|".join(_INFO_LABELS) + r")\s*:")
_INFO_OTHER_RE = re.compile(r"\s[A-Z][A-Za-z+ ]{0,24}:\s")     # unbekannte Bezeichnung beendet einfache Werte
_MONTHS = {m: n for n, m in enumerate(("january", "february", "march", "april", "may", "june", "july", "august",
                                         "september", "october", "november", "december"), 1)}
_HLTB_KEYS = {"solo": "solo", "co-op": "coop", "coop": "coop", "main story": "main", "main": "main",
              "main + extras": "extra", "main + sides": "extra", "completionist": "complete", "vs.": "vs",
              "vs": "vs", "all styles": "all"}
_MODE_KEYS = {"tv": "tv", "tabletop": "tabletop", "handheld": "handheld"}


def _hours(v):
    v = v.replace("½", ".5").replace("¼", ".25").replace("¾", ".75")
    try:
        return round(float(v), 2)
    except ValueError:
        return None


def parse_game_info(page_html):
    """Genre, Spieler, Spielmodi, Wertungen, Spielzeit, Erscheinen und Verlag einer DekuDeals-Artikelseite.
    {} ohne Kasten „Details“. Spieler {"offline"|"local"|"online": [von, bis]}, Spielzeit in Stunden je Art
    (solo, coop, main, extra, complete), Wertungen als Zahl, Erscheinen als JJJJ-MM-TT oder JJJJ."""
    # Zeilen der Seite (li, dd, p, br …) bleiben als „\n“ erhalten: Ein einfacher Wert endet an seiner Zeile
    text = re.sub(r"(?i)<(?:/?(?:li|ul|ol|dd|dt|dl|p|div|tr|td|th|h[1-6]|section)\b[^>]*|br\s*/?)>", "\n",
                  re.sub(r"\s+", " ", _SCRIPT_RE.sub(" ", _norm(page_html or ""))))
    text = html.unescape(_TAG_RE.sub(" ", text))
    text = re.sub(r"[ \t\r\f\v]+", " ", re.sub(r"\s*\n\s*", "\n", text))
    marks = list(_INFO_LABEL_RE.finditer(text))
    if not marks:
        return {}
    first = marks[0].start()
    marks = [m for m in marks if m.start() - first < 3000]
    vals = {}
    for n, m in enumerate(marks):
        key = m.group(1).lower()
        key = {"genres": "genre", "developers": "developer", "publishers": "publisher", "platforms": "platform"}.get(key, key)
        end = marks[n + 1].start() if n + 1 < len(marks) else min(len(text), m.end() + 300)
        if key not in vals:
            vals[key] = text[m.end():end].strip(" ·|\n")

    def simple(key, n=80):
        v = (vals.get(key) or "").split("\n")[0]
        o = _INFO_OTHER_RE.search(" " + v)
        return (v[:o.start()] if o else v).strip(" ·|,")[:n]
    out = {}
    genre = simple("genre", 200)
    if genre:
        out["genre"] = [g.strip() for g in re.split(r"\s*[,/]\s*", genre) if g.strip()][:6]
    pl = vals.get("number of players") or ""
    players = {}
    for lab, a, b in re.findall(r"(?i)(offline|local wireless|local|online)\s*:\s*(\d+)(?:\s*[-–]\s*(\d+))?", pl):
        k = {"offline": "offline", "online": "online"}.get(lab.lower(), "local")
        players.setdefault(k, [int(a), int(b or a)])
    if not players:
        m = re.match(r"\s*(\d+)(?:\s*[-–]\s*(\d+))?", pl)
        if m:
            players["offline"] = [int(m.group(1)), int(m.group(2) or m.group(1))]
    if players:
        out["players"] = players
    modes = [_MODE_KEYS[x.strip().lower()] for x in re.split(r"\s*,\s*", simple("play modes", 120) or simple("supported play modes", 120))
             if x.strip().lower() in _MODE_KEYS]
    if modes:
        out["modes"] = modes
    m = re.match(r"\s*(\d{1,3})(?:\s+(\d{1,2}(?:\.\d)?))?", vals.get("metacritic") or "")
    if m and int(m.group(1)) <= 100:
        out["mc"] = int(m.group(1))
        if m.group(2) and float(m.group(2)) <= 10:
            out["mcu"] = float(m.group(2))
    m = re.match(r"\s*(\d{1,3})\b", vals.get("opencritic") or "")
    if m and int(m.group(1)) <= 100:
        out["oc"] = int(m.group(1))
    hltb = {}
    for lab, v in re.findall(r"([A-Za-z][A-Za-z +.\-]{0,20}?)\s*:\s*([\d½¼¾.]+)\s*(?:hours?|hrs?|h)\b", vals.get("how long to beat") or ""):
        k, h = _HLTB_KEYS.get(lab.strip().lower()), _hours(v)
        if k and h is not None:
            hltb.setdefault(k, h)
    if hltb:
        out["hltb"] = hltb
    rd = simple("release date", 40)
    m = re.match(r"([A-Za-z]+)\s+(\d{1,2}),\s*(\d{4})", rd)
    if m and m.group(1).lower() in _MONTHS:
        out["released"] = f"{m.group(3)}-{_MONTHS[m.group(1).lower()]:02d}-{int(m.group(2)):02d}"
    elif re.search(r"\b(19|20)\d\d\b", rd):
        out["released"] = re.search(r"\b(19|20)\d\d\b", rd).group(0)
    for key in ("developer", "publisher", "platform"):
        if simple(key):
            out[key] = simple(key)
    for org in ("usk", "pegi", "esrb"):
        v = simple(org + " rating", 20)
        if v:
            out["age"] = f"{org.upper()} {v}"
            break
    m = re.match(r"\s*([\d.]+)\s*(GB|MB)", vals.get("download size") or "")
    if m:
        out["size_gb"] = round(float(m.group(1)) / (1024 if m.group(2) == "MB" else 1), 2)
    return out


# Während eines Abgleichs ein Dict: Jede Artikelseite kommt höchstens einmal, auch wenn
# mehrere Schritte sie brauchen (IDs, Tiefstpreis, DLC und Pakete). Sonst None (0.54.1)
item_cache = None


def fetch_item(slug, country, fetch=fetch):
    key = (slug, country)
    if item_cache is not None and key in item_cache:
        return item_cache[key]
    url = f"https://www.dekudeals.com/items/{slug}?country={country}"
    info = parse_item_page(deku_get(url, lambda t: "deku deals" in page_title(t).lower(), fetch))
    if item_cache is not None:
        item_cache[key] = info
    return info


# ----------------------------------------------------------------- Nintendo

_LANG_FALLBACK = ["en", "es", "pt", "ja", "de", "fr"]


def parse_prices(payload):
    """Antwort der Preisabfrage -> {nsuid: {...}}."""
    out = {}
    for p in payload.get("prices", []):
        nsuid = str(p.get("title_id"))
        entry = {"status": p.get("sales_status") or "unknown"}
        reg = p.get("regular_price")
        if reg:
            entry["currency"] = reg.get("currency")
            entry["regular"] = float(reg.get("raw_value"))
        disc = p.get("discount_price")
        if disc:
            entry["discount"] = float(disc.get("raw_value"))
            entry["start"] = disc.get("start_datetime")
            entry["end"] = disc.get("end_datetime")
        out[nsuid] = entry
    return out


def fetch_prices(country, nsuids, lang="en", fetch=fetch, pause=None):
    """Preise eines Landes für beliebig viele IDs (50 je Abruf)."""
    nsuids = list(dict.fromkeys(nsuids))
    out = {}
    langs = [lang] + [l for l in _LANG_FALLBACK if l != lang]
    good_lang = None
    for i in range(0, len(nsuids), 50):
        chunk = nsuids[i:i + 50]
        last_err = None
        for l in ([good_lang] if good_lang else langs):
            q = urllib.parse.urlencode(
                {"country": country, "lang": l, "ids": ",".join(chunk)})
            try:
                payload = json.loads(fetch(f"{NINTENDO_PRICE_URL}?{q}"))
            except FetchError as e:
                last_err = e
                if e.status == 400 and not good_lang:
                    continue  # andere Sprache versuchen
                raise
            good_lang = l
            out.update(parse_prices(payload))
            last_err = None
            break
        if last_err:
            raise last_err
        if pause:
            pause()
    return out


# Nintendos Mitgliedschaftsseite ec.nintendo.com/{Land}/{Sprache}/membership (ab 0.58): Sie nennt
# die eShop-IDs aller Varianten, gruppiert nach Tarif, im eingebetteten Seitenzustand (Next.js,
# Anführungszeichen dort als \\"). Je Tarif eine Liste ticketItemsV2; ein Eintrag hat seine
# nsUid, darin eine Abo-Fassung (subscriptionTicketItem, eigene ID, hier nicht gebraucht) und am
# Ende die Laufzeit in Minuten (grantMinutes, 43200 = 30 Tage). isOp2LimitedRight true ist eine
# Probe-Mitgliedschaft. Aufbau am 14.10.2026 im echten HTML für JP, DE und US gesehen.
NSO_GROUPS = {"individual": None, "family": "fam", "exIndividual": "ep", "exFamily": "epfam"}
NSO_MONTHS = {1: "m1", 3: "m3", 12: "m12"}
_NSO_GROUP_RE = re.compile(r'"(individual|family|exIndividual|exFamily)":\{"ticketItemsV2":\[')
_NSO_ITEM_RE = re.compile(r'\{"nsUid":"?(7008\d{10})')
_NSO_GRANT_RE = re.compile(r'"isOp2LimitedRight":(true|false),"grantMinutes":(\d+)')


def parse_membership_page(page_html):
    """{Variante: eShop-ID} aus Nintendos Mitgliedschaftsseite, Varianten wie planner.NSO_VARIANTS."""
    t = (page_html or "").replace('\\"', '"')
    starts = [(m.start(), m.end(), m.group(1)) for m in _NSO_GROUP_RE.finditer(t)]
    out = {}
    for i, (_, pos, group) in enumerate(starts):
        end = starts[i + 1][0] if i + 1 < len(starts) else pos + 20000
        seg = t[pos:end]
        for m in _NSO_ITEM_RE.finditer(seg):
            if "subscriptionTicketItem" in seg[max(0, m.start() - 30):m.start()]:
                continue                  # Abo-Fassung desselben Eintrags
            key = NSO_GROUPS[group]
            if key is None:               # einzeln: Laufzeit entscheidet
                g = _NSO_GRANT_RE.search(t, pos + m.end())
                if not g or g.group(1) == "true":
                    continue
                key = NSO_MONTHS.get(round(int(g.group(2)) / 43200))
            if key and key not in out:
                out[key] = m.group(1)
            if NSO_GROUPS[group]:         # Familie und Erweiterungspaket: je Tarif eine Laufzeit
                break
    return out


# ------------------------------------------------------------------ Sprachen

SOLR_URL = "https://search.nintendo-europe.com/en/select"
JP_STORE_URL = "https://store-jp.nintendo.com/item/software/D{nsuid}"
_JP_LANG_RE = re.compile(r"対応言語(.{0,600})", re.S)
_JP_WORD_RE = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]+語")


def parse_langs_eu(payload):
    """Antwort der Nintendo-Europa-Suche -> {nsuid: "english, german, …"}."""
    out = {}
    for doc in (payload.get("response") or {}).get("docs", []):
        lang = doc.get("language_availability")
        if isinstance(lang, list):
            lang = ", ".join(lang)
        if not lang:
            continue
        for n in doc.get("nsuid_txt") or []:
            out[str(n)] = lang
    return out


def fetch_langs_eu(nsuids, fetch=fetch, pause=None, out=None, done=None):
    """Sprachen der europäischen Fassungen, 40 Titel je Abruf. `out` und `done` (Liste der
    abgefragten IDs) behalten, was vor einem Fehler schon gelesen war (0.64)."""
    out = {} if out is None else out
    nsuids = list(dict.fromkeys(nsuids))
    for i in range(0, len(nsuids), 40):
        if i and pause:
            pause()
        q = urllib.parse.urlencode({
            "q": "*", "fq": "nsuid_txt:(" + " OR ".join(nsuids[i:i + 40]) + ")",
            "fl": "nsuid_txt,language_availability", "rows": 200, "wt": "json"})
        out.update(parse_langs_eu(json.loads(fetch(f"{SOLR_URL}?{q}"))))
        if done is not None:
            done.extend(nsuids[i:i + 40])
    return out


INFO_EU_FIELDS = ("nsuid_txt,title,pretty_game_categories_txt,players_from,players_to,play_mode_tv_mode_b,"
                  "play_mode_tabletop_mode_b,play_mode_handheld_mode_b,multiplayer_mode,paid_subscription_online_play_b,"
                  "publisher,dates_released_dts,age_rating_type,age_rating_value,system_names_txt,playable_on_txt,"
                  "players_from_system_i,players_to_system_i,players_from_online_i,players_to_online_i,language_availability,url,excerpt,"
                  "image_url_h2x1_s,image_url_h16x9_s,image_url_sq_s")
SOLR_DE_URL = SOLR_URL.replace("/en/", "/de/")     # Kurzbeschreibung auf Deutsch (1.7.11)


# Bilder (1.7.38): nur von Nintendos eigenen Bildservern, nur https
IMG_HOSTS = ("fs-prod-cdn.nintendo-europe.com", "www.nintendo.com", "assets.nintendo.com", "img-eshop.cdn.nintendo.net",
             "cdn2.steamgriddb.com", "cdn.steamgriddb.com", "images.igdb.com",    # ab 1.7.50 SteamGridDB (sgdb.py) und IGDB
             "assets.nintendo.eu")      # ab 1.7.76 Bilder der Switch-2-Spiele in der Nintendo-Suche


def img_url(url):
    """Bildadresse aus der Nintendo-Suche oder None: //… wird https://…, nur bekannte Bildserver."""
    u = str(url or "").strip()
    if u.startswith("//"):
        u = "https:" + u
    m = re.match(r"https://([^/:?#]+)/\S+$", u)
    return u[:400] if m and m.group(1).lower() in IMG_HOSTS else None


_NEU_RE = re.compile(r"^(https://assets\.nintendo\.eu/image/[a-z]+/)([a-z]_[a-z0-9]+(?:,[a-z]_[a-z0-9]+)*)/")


def nintendo_eu_bild(url, breite=None):
    """Bild von assets.nintendo.eu (1.7.76, Switch-2-Spiele): immer als JPEG (f_auto lieferte je nach Browser AVIF oder
    WebP, die Ablage kennt JPEG, PNG und WebP), auf Wunsch breiter (die Suche nennt nur 500 px). Andere Adressen bleiben."""
    m = _NEU_RE.match(str(url or ""))
    if not m:
        return url
    teile = [t for t in m.group(2).split(",") if not t.startswith("f_") and not (breite and t.startswith("w_"))]
    teile = ["f_jpg"] + teile + ([f"w_{int(breite)}"] if breite else [])
    return m.group(1) + ",".join(teile) + "/" + url[m.end():]


def clean_desc(text, limit=1500):
    """Kurzbeschreibung aus der Nintendo-Suche als schlichter Text: ohne Tags, Absätze als Leerzeichen."""
    t = re.sub(r"\s+", " ", html.unescape(_TAG_RE.sub(" ", str(text or ""))).replace("\xad", "")).strip()
    return t[:limit] if len(t) >= 20 else None


def parse_desc(payload):
    """{nsuid: Kurzbeschreibung} aus einer Antwort mit nsuid_txt und excerpt."""
    out = {}
    for d in (payload.get("response") or {}).get("docs", []):
        t = clean_desc(d.get("excerpt"))
        for n in (d.get("nsuid_txt") or []) if t else []:
            out[str(n)] = t
    return out


def parse_info_eu(payload):
    """Spielinfos der Nintendo-Europa-Suche (1.6.0) -> {nsuid: {genre, players, modes, mm, online, publisher,
    released, age}}; nur, was die Suche wirklich nennt."""
    out = {}
    for d in (payload.get("response") or {}).get("docs", []):
        x = {}
        g = d.get("pretty_game_categories_txt")
        if isinstance(g, list) and g:
            x["genre"] = [str(v) for v in g][:6]
        a, b = d.get("players_from"), d.get("players_to")
        if isinstance(b, int) and b > 0:
            x["players"] = [a if isinstance(a, int) and a > 0 else 1, b]
        # Höchstzahl je Spielweise (1.6.2): players_to ist das Höchste über alle, an einer Konsole und online getrennt
        for k, key in (("system", "sys_pl"), ("online", "on_pl")):
            a, b = d.get(f"players_from_{k}_i"), d.get(f"players_to_{k}_i")
            if isinstance(b, int) and b > 0:
                x[key] = [a if isinstance(a, int) and a > 0 else 1, b]
        modes = [m for m in ("tv", "tabletop", "handheld") if d.get(f"play_mode_{m}_mode_b") is True]
        if modes:
            x["modes"] = modes
        if isinstance(d.get("multiplayer_mode"), str) and d["multiplayer_mode"]:
            x["mm"] = d["multiplayer_mode"]
        if isinstance(d.get("paid_subscription_online_play_b"), bool):
            x["online"] = d["paid_subscription_online_play_b"]
        if isinstance(d.get("publisher"), str) and d["publisher"]:
            x["publisher"] = d["publisher"][:80]
        r = d.get("dates_released_dts")
        r = r[0] if isinstance(r, list) and r else r
        if isinstance(r, str) and re.match(r"\d{4}-\d\d-\d\d", r):
            x["released"] = r[:10]
        sy = [str(v) for k in ("system_names_txt", "playable_on_txt") for v in d.get(k) or [] if isinstance(d.get(k), list)]
        if sy:
            x["sys"] = list(dict.fromkeys(sy))[:4]
        if d.get("age_rating_type") and d.get("age_rating_value") is not None:
            x["age"] = f"{str(d['age_rating_type']).upper()} {d['age_rating_value']}"
        # Sprachen (1.7.1): wie bei der Sprachprüfung der Wishlist, englische Namen klein, Liste oder Text
        la = d.get("language_availability")
        la = ",".join(str(v) for v in la) if isinstance(la, list) else la
        if isinstance(la, str) and la.strip():
            x["langs"] = list(dict.fromkeys(v.strip().lower() for v in la.split(",") if v.strip()))[:30]
        if page_id(d.get("url")):
            x["page"] = page_id(d["url"])          # Seitenkennung, für die GameShare-Liste (1.7.2)
        if clean_desc(d.get("excerpt")):
            x["desc_en"] = clean_desc(d["excerpt"])    # englisch, falls die deutsche Suche nichts nennt (1.7.11)
        # Bilder (1.7.38): breit 2:1 für Kacheln und Einzelheiten, quadratisch für kleine Vorschaubilder. Ab 1.7.76
        # ohne 2:1-Bild das breite 16:9: Switch-2-Spiele haben in der Suche nur dieses, oft auf assets.nintendo.eu
        im = {"wide": img_url(d.get("image_url_h2x1_s")) or nintendo_eu_bild(img_url(d.get("image_url_h16x9_s")), 1280),
              "square": nintendo_eu_bild(img_url(d.get("image_url_sq_s")))}
        if any(im.values()):
            x["img"] = {k: v for k, v in im.items() if v}
        for n in d.get("nsuid_txt") or []:
            out[str(n)] = x
    return out


# GameShare (1.7.2): Nintendos Seite zur Switch 2 nennt in einer Tabelle die hervorgehobenen Spiele mit den
# Spalten „lokal teilen“ und „online über GameChat teilen“ (Sí/No). Nur die spanische Seite führt die Spiele,
# die deutsche zeigt nur, welche Konsole teilen kann (gesehen 26. und 27.10.2026). Die Liste ist nicht
# vollständig: Fehlt ein Spiel, heißt das nicht, dass es kein GameShare hat
GAMESHARE_URL = "https://www.nintendo.com/es-es/Hardware/Nintendo-Switch-2/GameShare/Nintendo-Switch-2-GameShare-2785626.html"
_YES = {"sí", "si", "yes", "ja", "oui", "✓", "✔"}
_NO = {"no", "nein", "non", "–", "-", "✕", "✗"}
_PAGE_ID_RE = re.compile(r"-(\d{5,})\.html")


def page_id(url):
    """Kennung einer Seite von nintendo.com in Europa: die Zahl am Ende, in jeder Sprache dieselbe
    (/es-es/…/Super-Mario-Odyssey-1173332.html und /en-gb/…-1173332.html)."""
    m = _PAGE_ID_RE.search(str(url or ""))
    return m.group(1) if m else None


def parse_gameshare(page_html):
    """Tabelle der GameShare-Spiele -> [{"t": Titel, "id": Seitenkennung oder None, "local": bool,
    "online": bool}]. Eine Zeile zählt nur mit drei Zellen, die zweite und dritte Ja oder Nein."""
    out = []
    for row in re.findall(r"(?is)<tr\b[^>]*>(.*?)</tr>", _norm(page_html)):
        cells = re.findall(r"(?is)<t[dh]\b[^>]*>(.*?)</t[dh]>", row)
        if len(cells) < 3:
            continue
        txt = [re.sub(r"\s+", " ", html.unescape(_TAG_RE.sub(" ", c))).strip() for c in cells]
        yn = [t.lower() for t in txt[1:3]]
        if not txt[0] or not all(v in _YES or v in _NO for v in yn):
            continue
        href = re.search(r'(?i)href="([^"]+)"', cells[0])
        out.append({"t": txt[0][:150], "id": page_id(href.group(1)) if href else None,
                    "local": yn[0] in _YES, "online": yn[1] in _YES})
    return out


def fetch_info_eu(nsuids, fetch=fetch, pause=None, out=None, done=None):
    """Spielinfos der europäischen Fassungen, 40 Titel je Abruf, wie fetch_langs_eu."""
    out = {} if out is None else out
    nsuids = list(dict.fromkeys(nsuids))
    for i in range(0, len(nsuids), 40):
        if i and pause:
            pause()
        q = lambda fl: urllib.parse.urlencode({
            "q": "*", "fq": "nsuid_txt:(" + " OR ".join(nsuids[i:i + 40]) + ")", "fl": fl, "rows": 200, "wt": "json"})
        part = parse_info_eu(json.loads(fetch(f"{SOLR_URL}?{q(INFO_EU_FIELDS)}")))
        # Kurzbeschreibung (1.7.11): dieselben IDs in der deutschen Suche, nur nsuid und excerpt. Ein Fehler hier
        # kostet nur die deutsche Beschreibung, die übrigen Angaben bleiben
        if part:
            if pause:
                pause()
            try:
                de = parse_desc(json.loads(fetch(f"{SOLR_DE_URL}?{q('nsuid_txt,excerpt')}")))
            except Exception:
                de = {}
            for n, t in de.items():
                if n in part:
                    part[n] = dict(part[n], desc=t)
        out.update(part)
        if done is not None:
            done.extend(nsuids[i:i + 40])
    return out


def parse_langs_jp(page_html):
    """Sprachen von einer Produktseite des japanischen Stores (対応言語)."""
    m = _JP_LANG_RE.search(page_html or "")
    if not m:
        return None
    text = html.unescape(_TAG_RE.sub(" ", m.group(1)))
    words = [w for w in _JP_WORD_RE.findall(text) if w != "対応言語"]
    return ", ".join(dict.fromkeys(words)) or None


JP_WAITING = 20000   # kürzere Seiten ohne 対応言語 sind der Warteraum, keine Produktseite


def fetch_langs_jp(nsuid, fetch=fetch):
    """store-jp steht hinter einem Warteraum (Queue-it) mit Bot-Schutz. Durch kommt nur ein
    Browser mit JavaScript; das Tool bekommt dann eine kurze Seite ohne Produkt. Die meldet
    es als 503, damit der Abgleich Japan für diesmal sein lässt, statt jede Seite zu fragen."""
    url = JP_STORE_URL.format(nsuid=nsuid)
    page = fetch(url)
    langs = parse_langs_jp(page)
    if langs is None and len(page or "") < JP_WAITING:
        raise FetchError(url, 503, "Warteraum")
    return langs


def jp_words(text):
    """Sprachwörter aus einem Text des japanischen Stores, z. B. vom Browser-Helfer."""
    return ", ".join(dict.fromkeys(w for w in _JP_WORD_RE.findall(text or "") if w != "対応言語")) or None


# titledb: eine offene Titelliste auf GitHub, aus der Homebrew-Szene, mit den Sprachen
# vieler japanischer Fassungen. Keine Angabe von Nintendo, deshalb in der Oberfläche
# benannt; store-jp und der Browser-Helfer gehen vor. Die Datei ist groß (rund 24 MB
# gepackt), das Tool liest sie deshalb Stück für Stück und behält nur die eigenen IDs.
TITLEDB_URL = "https://raw.githubusercontent.com/blawar/titledb/master/{}.json"
TDB_SHOTS_MAX = 5        # Szenen je Spiel aus titledb (1.7.44); ab 1.7.49 5 statt 8 (Entscheidung 17.12.2026: Titelbild und 5 Szenen)
_TDB_LANGS = {"ja": "japanese", "en": "english", "es": "spanish", "fr": "french", "de": "german",
              "it": "italian", "nl": "dutch", "pt": "portuguese", "ru": "russian", "ko": "korean",
              "zh": "chinese", "pl": "polish", "th": "thai"}


def parse_titledb(chunks, wanted):
    """{nsuid: "japanese, english, …"} für die gesuchten IDs mit Sprachangabe."""
    return {n: e["langs"] for n, e in titledb_entries(chunks, wanted).items() if e["langs"]}


def titledb_entries(chunks, wanted):
    """Liest titledb ({nsuid: {..., "id": Programm-ID, "languages": [...]}}) aus Textstücken.
    Liefert für die gesuchten IDs {nsuid: {"langs": "japanese, …" oder None, "app": Programm-ID}}.
    Die Programm-ID ist in allen Regionen gleich, solange es dasselbe Spiel ist."""
    return titledb_scan(chunks, wanted)[0]


def titledb_scan(chunks, wanted, apps=()):
    """Wie titledb_entries, dazu {Programm-ID: nsuid} für die gesuchten Programm-IDs
    (ohne Demos): so findet sich die ID eines Spiels in einer anderen Region."""
    apps = {str(a).upper() for a in apps}
    by_app = {}
    dec, buf, pos, out = json.JSONDecoder(), "", 0, {}
    chunks = iter(chunks)

    def more():
        nonlocal buf, pos
        c = next(chunks, None)
        if c is None:
            return False
        buf, pos = buf[pos:] + c, 0
        return True
    while "{" not in buf[pos:]:
        if not more():
            return out, by_app
    pos = buf.index("{", pos) + 1
    while True:
        while pos < len(buf) and buf[pos] in " \t\r\n,":
            pos += 1
        if pos >= len(buf):
            if not more():
                return out, by_app
            continue
        if buf[pos] == "}":
            return out, by_app
        try:
            key, end = dec.raw_decode(buf, pos)
            colon = buf.index(":", end)
            start = colon + 1
            while start < len(buf) and buf[start] in " \t\r\n":
                start += 1
            val, end = dec.raw_decode(buf, start)
        except ValueError:
            if len(buf) - pos > 5_000_000:
                raise ValueError("titledb: Eintrag nicht lesbar")
            if not more():
                raise ValueError("titledb: Datei endet mitten in einem Eintrag")
            continue
        pos = end
        app = str(val.get("id") or "").upper() if isinstance(val, dict) else ""
        if app in apps and not val.get("isDemo") and app not in by_app:
            by_app[app] = key
        if key in wanted and isinstance(val, dict):
            langs = val.get("languages") if isinstance(val.get("languages"), list) else []
            shots = val.get("screenshots") if isinstance(val.get("screenshots"), list) else []
            out[key] = {"langs": ", ".join(dict.fromkeys(_TDB_LANGS.get(str(l), str(l)) for l in langs)) or None,
                        "app": str(val.get("id") or "").upper() or None}
            # Szenen und Titelbild des eShops (1.7.44), nur von Nintendos Bildservern, nur wenn vorhanden
            shots = [u for u in dict.fromkeys(img_url(x) for x in shots) if u][:TDB_SHOTS_MAX]
            if shots:
                out[key]["shots"] = shots
            if img_url(val.get("bannerUrl")):
                out[key]["banner"] = img_url(val.get("bannerUrl"))


def _stream(url, timeout=60):
    """Großen Text in Stücken laden, gzip unterwegs entpacken."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept-Encoding": "gzip"})
    if blocked_target(url):
        raise FetchError(url, 0, blocked_target(url))
    try:
        resp = _opener.open(req, timeout=timeout)
    except urllib.error.HTTPError as e:
        raise FetchError(url, e.code)
    except Exception as e:
        raise FetchError(url, 0, str(e)[:160])
    with resp:
        unzip = (zlib.decompressobj(16 + zlib.MAX_WBITS)
                 if (resp.headers.get("Content-Encoding") or "").lower() == "gzip" else None)
        text = codecs.getincrementaldecoder("utf-8")(errors="replace")
        while True:
            raw = resp.read(1 << 16)
            if not raw:
                break
            yield text.decode(unzip.decompress(raw) if unzip else raw)
        yield text.decode(unzip.flush() if unzip else b"", final=True)


def name_key(title):
    """Name zum Vergleichen (Kauftitel und titledb): ohne ™ ®, Satzzeichen, Groß-/Kleinschreibung."""
    t = re.sub(r"[\u0300-\u036f]", "", unicodedata.normalize("NFKD", re.sub(r"[™®©]", "", str(title or ""))))
    t = unicodedata.normalize("NFKC", t).casefold()     # ohne Akzente lateinischer Buchstaben (0.76)
    return " ".join(re.sub(r"[^\w]+", " ", t).split())


def titledb_names(chunks, names=(), apps=()):
    """Namen in einer titledb-Liste (0.72): {Name: Programm-ID} für die gesuchten Namen (ohne Demos)
    und {Programm-ID: Name} für die gesuchten Programm-IDs. Liest die Datei Stück für Stück wie
    titledb_scan; behalten wird nur, was gesucht war."""
    names = {name_key(n) for n in names} - {""}
    apps = {str(a).upper() for a in apps}
    by_name, by_app = {}, {}
    for key, val in _titledb_items(chunks):
        if not isinstance(val, dict) or val.get("isDemo"):
            continue
        app = str(val.get("id") or "").upper()
        n = name_key(val.get("name"))
        if n in names and app and n not in by_name:
            by_name[n] = app
        if app in apps and app not in by_app and val.get("name"):
            by_app[app] = str(val["name"])
    return by_name, by_app


def titledb_lookup(chunks, names):
    """Kauftitel in einer titledb-Liste nachschlagen (0.79): {Name: {"app", "ns", "pre"}}.
    app ist die Programm-ID, ns die Shop-ID dieser Region (auch bei Pässen und Paketen, die
    titledb ohne Programm-ID führt). Ohne Programm-ID sucht pre das längste bekannte Spiel, mit
    dessen Namen der Kauf beginnt: [Programm-ID, Rest des Namens], etwa „… アップグレードパス“."""
    want = {name_key(n) for n in names} - {""}
    found, games = {}, {}
    for key, val in _titledb_items(chunks):
        if not isinstance(val, dict) or val.get("isDemo"):
            continue
        n, app = name_key(val.get("name")), str(val.get("id") or "").upper()
        if app and n and len(n) >= 3:
            games.setdefault(n, app)
        if n in want:
            hit = found.setdefault(n, {"app": None, "ns": None})
            hit["app"] = hit["app"] or app or None
            hit["ns"] = hit["ns"] or str(val.get("nsuId") or key or "") or None
    for n in want:
        hit = found.setdefault(n, {"app": None, "ns": None})
        if hit["app"]:
            continue
        words = n.split(" ")
        for i in range(len(words) - 1, 0, -1):
            head = " ".join(words[:i])
            if head in games:
                hit["pre"] = [games[head], " ".join(words[i:])]
                break
    return {n: h for n, h in found.items() if h["app"] or h["ns"] or h.get("pre")}


def fetch_titledb_lookup(region, names, fetch=fetch):
    url = TITLEDB_URL.format(region)
    chunks = _stream(url) if fetch is _plain_fetch else [fetch(url)]
    return titledb_lookup(chunks, names)


def _titledb_items(chunks):
    """(Schlüssel, Eintrag) einer titledb-Liste, Stück für Stück gelesen."""
    dec, buf, pos = json.JSONDecoder(), "", 0
    chunks = iter(chunks)

    def more():
        nonlocal buf, pos
        c = next(chunks, None)
        if c is None:
            return False
        buf, pos = buf[pos:] + c, 0
        return True
    while "{" not in buf[pos:]:
        if not more():
            return
    pos = buf.index("{", pos) + 1
    while True:
        while pos < len(buf) and buf[pos] in " \t\r\n,":
            pos += 1
        if pos >= len(buf):
            if not more():
                return
            continue
        if buf[pos] == "}":
            return
        try:
            key, end = dec.raw_decode(buf, pos)
            colon = buf.index(":", end)
            start = colon + 1
            while start < len(buf) and buf[start] in " \t\r\n":
                start += 1
            val, end = dec.raw_decode(buf, start)
        except ValueError:
            if len(buf) - pos > 5_000_000:
                raise ValueError("titledb: Eintrag nicht lesbar")
            if not more():
                raise ValueError("titledb: Datei endet mitten in einem Eintrag")
            continue
        pos = end
        yield key, val


def fetch_titledb_names(region, names=(), apps=(), fetch=fetch):
    url = TITLEDB_URL.format(region)
    chunks = _stream(url) if fetch is _plain_fetch else [fetch(url)]
    return titledb_names(chunks, names, apps)


def fetch_titledb(nsuids, fetch=fetch, region="JP.ja", apps=None):
    """Einträge einer titledb-Region (JP.ja, DE.de, …) für diese IDs, siehe titledb_entries.
    Mit `apps` zusätzlich {Programm-ID: nsuid} dieser Region, siehe titledb_scan."""
    url = TITLEDB_URL.format(region)
    chunks = _stream(url) if fetch is _plain_fetch else [fetch(url)]
    found, by_app = titledb_scan(chunks, {str(n) for n in nsuids}, apps or ())
    return found if apps is None else (found, by_app)


# Amerika: Die Titelseite des eShops leitet auf die Produktseite von nintendo.com
# weiter. Dort stehen die Sprachen als "Supported languages" und in den
# eingebetteten Seitendaten. Erlaubt laut robots.txt (User-agent *).
AM_STORE_URL = "https://ec.nintendo.com/US/en/titles/{nsuid}"


def ec_url(url, nsuid):
    """Pakete (IDs ab 7007) liegen im eShop unter bundles, nicht unter titles."""
    return url.replace("/titles/", "/bundles/" if str(nsuid).startswith("7007") else "/titles/") \
        .format(nsuid=nsuid)
_LANG_NAMES = ["english", "french", "german", "italian", "spanish", "dutch", "portuguese",
               "russian", "japanese", "korean", "chinese", "polish", "swedish", "danish",
               "norwegian", "finnish", "czech", "hungarian", "greek", "turkish", "ukrainian",
               "arabic", "thai"]
_LANG_NAME_RE = re.compile(r"\b(" + "|".join(_LANG_NAMES) + r")\b", re.I)
_AM_JSON_RE = re.compile(
    r'"(?:supportedLanguages|supported_languages|languages)"\s*:\s*(\[[^\]]{0,1500}\]|"[^"]{0,600}")')
_AM_TEXT_RE = re.compile(r"Supported languages?\s*:?\s*(.{0,250})", re.I)


def _lang_words(text):
    """Bekannte Sprachnamen in Reihenfolge, klein geschrieben. None, wenn keine."""
    words = [w.lower() for w in _LANG_NAME_RE.findall(text or "")]
    return ", ".join(dict.fromkeys(words)) or None


def parse_langs_am(page_html):
    """Sprachen von einer Produktseite von nintendo.com (Amerika)."""
    page_html = _norm(html.unescape(page_html or ""))
    for m in _AM_JSON_RE.finditer(page_html):
        found = _lang_words(m.group(1))
        if found:
            return found
    m = _AM_TEXT_RE.search(visible_text(page_html))
    return _lang_words(m.group(1)) if m else None


def fetch_langs_am(nsuid, fetch=fetch):
    return parse_langs_am(fetch(ec_url(AM_STORE_URL, nsuid)))


# ------------------------------------------------------------ Wechselkurse

def fetch_fx(fetch=fetch):
    """Kurse je 1 EUR. Liefert (rates, stand, quelle)."""
    try:
        data = json.loads(fetch(FX_URL))
        if data.get("result") == "success" and data.get("rates"):
            rates = {k: float(v) for k, v in data["rates"].items()}
            rates["EUR"] = 1.0
            return rates, data.get("time_last_update_utc", ""), "open.er-api"
    except (FetchError, ValueError):
        pass
    data = json.loads(fetch(FX_FALLBACK_URL))
    rates = {k: float(v) for k, v in data["rates"].items()}
    rates["EUR"] = 1.0
    return rates, data.get("date", ""), "frankfurter (EZB)"


# ----------------------------------------------------------- Guthabenkarten

_LD_RE = re.compile(r"""<script[^>]*type=["']application/ld\+json["'][^>]*>(.*?)</script>""", re.S | re.I)


def ld_prices(page_html):
    """Alle Preise aus den strukturierten Produktdaten einer Shopseite (schema.org):
    [(Preis, Währung, Feld)]. Eine Seite kann viele Angebote nennen."""
    out = []
    for block in _LD_RE.findall(page_html or ""):
        try:
            stack = [json.loads(block)]
        except ValueError:
            continue
        while stack:
            x = stack.pop()
            if isinstance(x, list):
                stack.extend(x)
                continue
            if not isinstance(x, dict):
                continue
            cur = x.get("priceCurrency")
            for key in ("lowPrice", "price", "highPrice"):
                if x.get(key) not in (None, "") and cur:
                    try:
                        out.append((float(x[key]), cur, key))
                    except (TypeError, ValueError):
                        pass
            stack.extend(v for v in x.values() if isinstance(v, (dict, list)))
    return out


def parse_ld_price(page_html):
    """Günstigster Preis aus den Produktdaten einer Shopseite: (Preis, Währung) oder
    None, wenn die Seite keine mitliefert, etwa weil sie ihre Preise erst im Browser
    lädt. Nennt die Seite mehrere Angebote, zählt das günstigste (nie ein Höchstpreis)."""
    found = [(p, cur) for p, cur, key in ld_prices(page_html) if key != "highPrice" and p > 0]
    if not found:
        return None
    # Mehrere Währungen: die häufigste nehmen, darin den kleinsten Preis
    cur = max({c for _, c in found}, key=lambda c: sum(1 for _, x in found if x == c))
    return min(p for p, c in found if c == cur), cur


# Amazon (ab 0.61): Die Produktseite nennt den Preis des Hauptangebots als Daten der
# Kaufoptionen ("priceAmount" mit "currencySymbol") und sichtbar im Kasten corePrice. Andere
# Beträge auf der Seite (Referenzpreis, Zubehör, Werbung) zählen nicht. Die Währung steht
# daneben: Amazon zeigt Besuchern aus Deutschland umgerechnete Europreise (ab 0.62.1 erkannt).
_AMZ_AMOUNT_RE = re.compile(r'"desktop_buybox_group_1"\s*:\s*\[\s*\{([^\]]{0,3000}?)"priceAmount"\s*:\s*([\d.]+)([^}\]]{0,800})')
_AMZ_SYMBOL_RE = re.compile(r'"(?:currencySymbol|displayPrice)"\s*:\s*"([^"]{1,40})"')
_AMZ_CORE_RE = re.compile(r'id="(?:corePrice(?:Display)?_(?:desktop_)?feature_div|apex_desktop)"(.{0,6000})', re.S)
_AMZ_OFF_RE = re.compile(r'class="a-offscreen">\s*([^<]{1,40}?)\s*<')
_AMZ_PRICE_RE = re.compile(r'(?:class="a-price-symbol">\s*([^<]{1,6}?)\s*</span>\s*)?<span class="a-price-whole">\s*([\d.,]+)')
_AMZ_SHOPS = {"amazon.co.jp": "JPY", "amazon.de": "EUR", "amazon.fr": "EUR", "amazon.it": "EUR",
              "amazon.es": "EUR", "amazon.nl": "EUR", "amazon.com": "USD", "amazon.ca": "CAD",
              "amazon.co.uk": "GBP", "amazon.com.au": "AUD", "amazon.com.mx": "MXN", "amazon.com.br": "BRL"}
_SYMBOLS = (("JP¥", "JPY"), ("CA$", "CAD"), ("A$", "AUD"), ("R$", "BRL"), ("MX$", "MXN"), ("US$", "USD"),
            ("￥", "JPY"), ("¥", "JPY"), ("円", "JPY"), ("€", "EUR"), ("£", "GBP"), ("$", "USD"),
            ("\\u20ac", "EUR"), ("\\uffe5", "JPY"), ("\\u00a5", "JPY"), ("\\u00a3", "GBP"),
            ("EUR", "EUR"), ("JPY", "JPY"), ("USD", "USD"), ("GBP", "GBP"))


def is_amazon(url):
    return bool(re.match(r"https?://(?:www\.)?amazon\.[a-z.]+/", url or "", re.I))


def amazon_currency(url):
    """Landeswährung eines Amazon-Shops nach seiner Adresse, sonst None."""
    m = re.match(r"https?://(?:www\.)?(amazon\.[a-z.]+)/", url or "", re.I)
    return _AMZ_SHOPS.get(m.group(1).lower()) if m else None


def amazon_captcha(page_html):
    """Prüfseite statt Produktseite. Das Wort „robot“ allein genügt nicht: Es steht auch
    auf normalen Produktseiten (bis 0.60 ein Fehlalarm)."""
    t = page_html or ""
    return "validateCaptcha" in t or ("captcha" in t.lower() and len(t) < 30000)


def _symbol(text):
    """Währung aus einem Zeichen oder Kürzel wie €, ￥, JP¥, EUR; sonst None."""
    for sym, cur in _SYMBOLS:
        if sym in (text or ""):
            return cur
    return None


def _amount(text, cur):
    """Betrag aus einem Preistext. Yen ohne Nachkommastellen, Euro auch mit Komma."""
    t = re.sub(r"[^\d.,]", "", text or "")
    if not t:
        return None
    if cur == "JPY":
        t = t.replace(",", "").split(".")[0]
    elif re.search(r",\d{2}$", t):
        t = t.replace(".", "").replace(",", ".")
    else:
        t = t.replace(",", "")
    try:
        v = float(t.rstrip("."))
    except ValueError:
        return None
    return v if 0 < v < 1_000_000 else None


def parse_amazon_price(page_html, default=None):
    """(Preis, Währung, Fundstelle) des Hauptangebots einer Amazon-Produktseite, sonst None.
    Die Währung kommt von der Seite; nennt sie keine, gilt `default` (die des Shops)."""
    t = page_html or ""
    m = _AMZ_AMOUNT_RE.search(t.replace("&quot;", '"'))
    if m:
        around = m.group(1) + m.group(3)
        cur = next((_symbol(x) for x in _AMZ_SYMBOL_RE.findall(around) if _symbol(x)), None) or default
        v = _amount(m.group(2), None)
        if v and cur:
            return v, cur, "Kaufoptionen"
    core = _AMZ_CORE_RE.search(t)
    if core:
        for text in _AMZ_OFF_RE.findall(core.group(1)):
            cur = _symbol(text) or default
            v = _amount(text, cur)
            if v and cur:
                return v, cur, "Preiskasten"
        m = _AMZ_PRICE_RE.search(core.group(1))
        if m:
            cur = _symbol(m.group(1) or "") or default
            v = _amount(m.group(2), cur)
            if v and cur:
                return v, cur, "Preiskasten"
    return None


def parse_shop_price(url, page_html):
    """Preis einer Shopseite: Produktdaten (schema.org), bei Amazon das Hauptangebot.
    (Preis, Währung) oder None."""
    if is_amazon(url):
        if amazon_captcha(page_html):
            return None
        found = parse_amazon_price(page_html, amazon_currency(url))
        return found[:2] if found else None
    return parse_ld_price(page_html)


def fetch_card_price(url, fetch=fetch):
    """Preis einer Guthabenkarte von ihrer Shopseite: (Preis, Währung) oder None."""
    return parse_ld_price(fetch(url))
