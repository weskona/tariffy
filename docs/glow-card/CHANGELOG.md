# Changelog

Alle Änderungen der Karte. Format nach [Keep a Changelog](https://keepachangelog.com/de/1.1.0/), Versionen nach [SemVer](https://semver.org/lang/de/). Bis 0.23.0 entstand die Karte im Repository `deepblue120/glow-dashboard-tariffy` (dessen Git-Tags `v0.8.1` bis `v0.23.0`); seit der Übernahme in dieses Repository wird sie hier gepflegt und mit Tariffy ausgeliefert. Neue Einträge kommen oben dazu.

## [0.42.0]

### Hinzugefügt
- Neuer Reiter „Steuer“ (nur Admins): Jahr wählen, je Thema die Positionen mit Summe und absetzbarem Anteil, Verträge mit Thema und Prozent markieren. Einmalposten-Dialog mit den freiwilligen Feldern Thema, davon absetzbar (Betrag oder Prozent) und Beleg. Thema und Beleg zeigt die Karte nur Admins.

## [0.41.1]

### Geändert
- Details der Verbrauchsverträge kompakter: Kachel „Vertrag und Preise“, Spalten oben bündig (nicht mehr gestreckt), leere Kacheln entfallen, Preisverlauf und Einmalposten in Spalte 3 (nur mit Einträgen), Knöpfe gesammelt in der Kachel „Hinzufügen“, „Gesamt seit Beginn“ als Abschnitt der Prognose. Nur Darstellung.

## [0.41.0]

### Geändert
- Details von Strom, Strom HT/NT, Gas und Wasser im Muster der Einspeisung: drei Spalten, darunter die Liste „Frühere Laufzeiten“ (Stift öffnet den Laufzeit-Dialog, „+ Laufzeit nachtragen“), Handy: Spalten untereinander. Nur Darstellung, keine neuen Daten.

### Hinzugefügt
- Kachel „Gesamt seit Beginn“ für Verbrauchsverträge mit früheren Laufzeiten oder Einmalposten.

## [0.40.4]

### Hinzugefügt
- Preisverlauf: Bei Verträgen mit Zählerstand bei Vertragsbeginn zeigen die Kachel und der Dialog „Preis ab Datum“ einen Hinweis, dass der Preisverlauf dort noch nicht für Kosten bisher, Saldo und Prognose gilt.

## [0.40.3]

### Hinzugefügt
- Design „Home Assistant“: Kacheln, Zeilen und Dialog übernehmen `--ha-card-backdrop-filter` des Themes (Blur für Glas-Themes); ohne Wert unverändert.

### Behoben
- Einspeisung, Dialog „Jahresablesung“: Bei null Abweichung steht „entspricht deinem Stand“ statt „gleich als dein Stand“ (nicht mehr orange).

## [0.40.2]

### Behoben
- Einspeisung, Kachel „Jahresablesung“: Ist die Ablesung fällig, heißt der Knopf „+ Jahresablesung eintragen“ und öffnet eine neue Ablesung (statt die letzte zu ändern). Die letzte Ablesung lässt sich weiter unten bei „Frühere Abrechnungsjahre“ ändern.

## [0.40.1]

### Behoben
- Einspeisung: Die Infozeile zur Sensor-Abweichung unter einem Abrechnungsjahr steht linksbündig unter dem Jahr statt rechts unter dem Betrag.

## [0.40.0]

### Geändert
- Einspeisung, Jahresablesung: Rückfrage mit Zahlen und „Trotzdem speichern“ statt harter Fehlermeldung bei Abweichung vom Sensor; Live-Hinweis mit Sensorstand und Abweichung im Dialog, Infozeile je Abrechnungsjahr und Zeilen „Sensor am selben Tag“ und „Abweichung Sensor“ in der Kachel.

## [0.39.0]

### Hinzugefügt
- Design-Wahl **Home Assistant** (Einstellungen, Kartenkonfiguration `theme: ha`): Farben, Kacheln, Linien, Text und Eckenradius aus dem Home-Assistant-Theme.
- CSS-Variablen `tariffy-bg`, `-tile`, `-tile-start`, `-tile-end`, `-line`, `-text`, `-muted`, `-dim`, `-field`, `-radius`, `-green`, `-red`, `-orange`, `-blue`, `-gold`, `-cyan`, `-violet` für Themes und card-mod. Ohne Eintrag unverändert.

## [0.38.1]

### Behoben
- Felder mit negativen Beträgen (Einmalposten usw.) haben einen ±-Knopf, weil die Dezimal-Tastatur des iPhones kein Minus hat.
- Preisverlauf: Gas- und Strompreise heißen €/kWh, auch bei einem Gaszähler in m³ (nur Wasser nutzt die Zählereinheit).

### Geändert
- Sondertilgung: Text „ab der Rate nach dem Monatsende“, Rate der Wirkung entsprechend der neuen Regel.

## [0.38.0]

### Hinzugefügt
- Strom: Abschnitt „Gutschrift je kWh“ im Assistenten, Zeile „Gutschrift“ bei Verbrauch und Prognose, Kacheln „Gutschrift“ und „Gutschrift-Sätze“ mit Dialog zum Eintragen, Ändern und Löschen eines Satzes ab Datum.

## [0.37.0]

### Hinzugefügt
- Kredit: Kachel „Sondertilgungen“ mit Liste, Dialog zum Eintragen, Ändern und Löschen und Live-Vorschau; Tilgungsende und Zinsersparnis in den Kacheln Restschuld und Zins; Felder für geplante Sondertilgung und Ende der Zinsbindung im Bearbeiten-Assistenten.

## [0.36.2]

### Behoben
- Zahleneingabe: Leerzeichen und typografisches Minus werden akzeptiert; Fehlermeldung bei Feldern mit negativen Beträgen ohne „null oder größer“.
- Bearbeiten, Schritt „Preisanpassung“: Hinweis auf den Preisverlauf (Grundpreis, Kosten bisher).

## [0.36.1]

### Behoben
- Einspeisung-Details: dritte Spalte rutschte bei mittlerer Breite unter die erste (Lücke); jetzt drei Spalten ab ca. 930 px, darunter volle Breite.

## [0.36.0]

### Hinzugefügt
- **Einspeisung:** Dialog *Jahresabrechnung* (Stift je Jahr, „laut Abrechnung“), *Abschlag ab Datum* mit eigener Kachel, Kachel *Gesamt seit Beginn*, Vertragsende und Mindestlaufzeit optional.

### Geändert
- Einspeisung-Details: drei bündige Spalten, einzeilige Zeilen, Salden grün/rot, kompakte Jahreshistorie, kein „−0,00 €“.

## [0.35.0]

### Hinzugefügt
- **Neue Sparte *Einspeisung*** (Issue 200): Vertrag anlegen und bearbeiten in vier Schritten (Anbieter, Laufzeit, Vergütung, Abrechnung), Detailansicht mit Abrechnung des laufenden Abrechnungsjahrs (eingespeist, Vergütung, Messstellenbetrieb, Saldo; plus = du bekommst Geld, minus = du zahlst), Prognose zum Jahresende und den automatisch abgeschlossenen Jahren in der Historie. Die Einnahmen zählen nicht in die Kosten; unter *Kosten* gibt es dafür einen eigenen Abschnitt. Kein Folgevertrag und keine Verlängerung: Der Vertrag läuft über die ganze Laufzeit weiter.
- **Jahresablesung:** Im Detaildialog einer Einspeisung gibt es *Jahresablesung eintragen* (Tag der Ablesung, vorgefüllt mit heute, und gemeldeter Zählerstand in kWh, vorgefüllt mit dem Wert des Einspeisezähler-Sensors). Ab 1. Dezember weist ein Hinweis darauf hin, solange nichts eingetragen ist. Eintrag ändern und löschen geht im selben Dialog.
- **Vorjahre aus der Sensor-Historie:** Schaltfläche *Vorjahre aus der Sensor-Historie berechnen* mit Vorschau (Jahre wählbar, erst Übernehmen speichert; berechnete Jahre sind gekennzeichnet). Der Stift ✎ je Abrechnungsjahr trägt Ablesetag und Zählerstand für frühere Jahre nach (Stand wird aus der Sensor-Historie vorgeschlagen).

## [0.34.0]

### Geändert
- **Informationsdichte:** Die Auswahl heißt jetzt **Kompakt | Erweitert** statt Aktuell | Erweitert.

### Hinzugefügt
- **Filter (Übersicht):** Auf dem Handy gibt es statt der vielen Knöpfe zwei Auswahllisten, **Vertragsart** und **Label**. Auf breiten Bildschirmen bleiben die Knöpfe. Neu ist der Filter **Ohne Label**: er zeigt die Verträge, die noch kein Label haben (nur, wenn es überhaupt Labels gibt).

### Behoben
- **Handy:** Die Sortierleiste in Übersicht und Verträgen bricht jetzt um, statt die Seite breiter als den Bildschirm zu machen. Dadurch öffnete sich das Vertrags-Popup zu groß und man musste es herauszoomen. Das Popup passt sich jetzt der Bildschirmbreite und -höhe an.

## [0.33.0]

### Geändert
- **Folgevertrag einer Kfz-Versicherung: neuer Schritt *Fahrzeug*.** Kennzeichen, erlaubte Kilometer pro Jahr, Schadenfreiheitsklassen, Kasko und Selbstbeteiligungen lassen sich für den neuen Vertrag ändern; „Bisher: …“ zeigt die laufenden Klassen. Der Schritt erscheint nur, wenn das Formular die Felder enthält (Kfz).

## [0.32.0]

### Geändert
- **Folgevertrag planen in Schritten.** Chips oben (*Wechsel*, *Neuer Tarif*, *Preise*, bei Bedarf *Übernahme*), *Speichern* auf jedem Schritt, „Bisher: …“ unter den Feldern, Pflicht nur das Wechseldatum. Ein leeres Wechseldatum entfernt den Plan nicht mehr; der Button *Folgevertrag entfernen* sitzt auf dem letzten Schritt. Dasselbe Home-Assistant-Formular im Hintergrund; bei etwas Unerwartetem öffnet sich der bisherige Dialog.

## [0.31.0]

### Geändert
- **Neuer Vertrag im Schema der Schritte für alle Sparten.** Internet, Mobilfunk, Streaming, Sonstiges, Versicherung (bei Kfz mit dem Schritt *Fahrzeug*), Hauskosten, Leasing und Kredit führen jetzt wie Strom, Gas und Wasser Schritt für Schritt durch das Anlegen: Sparte wählen, dann Seiten mit „Schritt n von m“, einer kurzen Erklärung und Pflichtfeldern (*), **Weiter** gesperrt, bis sie gefüllt sind, auf der letzten Seite **Vertrag anlegen**. Name des Vertrags ist der Tarif (beim Kredit die Bezeichnung, sonst die Bank, ein Tarif ist dort keine Pflicht; Kreditsumme, Laufzeit und Soll- oder Effektivzins sind Pflicht). Hinter den Kulissen läuft dasselbe Formular von Home Assistant, Prüfungen und gespeicherte Werte bleiben gleich. Der Folgevertrag behält seinen Dialog.

## [0.30.0]

### Geändert
- **Vertrag bearbeiten für alle Sparten im Schema des Anlegens.** Internet, Mobilfunk, Streaming, Sonstiges, Versicherung (bei Kfz mit dem Schritt *Fahrzeug*), Hauskosten, Leasing und Kredit öffnen den Stift jetzt als Seite mit Schritten und Chips oben, Speichern auf jedem Schritt und *Vertrag löschen* auf dem letzten (wie bei Strom, Gas und Wasser). Die Karte liest dafür alle Schritte des Home-Assistant-Formulars vorab aus einem abgebrochenen Probe-Ablauf und schickt beim Speichern alles in einem echten Ablauf; Prüfungen und gespeicherte Werte bleiben gleich, ein Fehler springt zum Schritt mit dem Feld. Bei einer Versicherung kommt die Seite *Fahrzeug* dazu oder entfällt mit der gewählten Art. Der Folgevertrag und das Anlegen dieser Sparten behalten ihre Dialoge; enthält das Formular etwas Unerwartetes, öffnet sich der bisherige Dialog.

## [0.29.0]

### Geändert
- **Preisverlauf: Prognose und Abschlag-Empfehlung rechnen damit.** Der Block „Preisverlauf“ nennt getrennt, ob der Verlauf in „Kosten bisher“ und in Prognose und Abschlag-Empfehlung berücksichtigt wird oder für den Vertrag noch nicht berechenbar ist; der Hinweistext erklärt, dass der Rest der Laufzeit mit dem Preis rechnet, der dann gilt.

## [0.28.0]

### Geändert
- **Preisverlauf: „Kosten bisher“ rechnen damit.** Der Block „Preisverlauf“ sagt, ob der Verlauf berücksichtigt wird oder für den Vertrag noch nicht berechenbar ist; Hinweise und Dialog erklären, dass vor dem ersten Eintrag der Preis des Vertrags gilt (den früheren Preis also ab Vertragsbeginn eintragen). Prognose und Abschlag-Empfehlung nutzen den Verlauf noch nicht.

## [0.27.0]

### Hinzugefügt
- **Preisverlauf (Vorschau, Strom, Strom HT/NT, Gas, Wasser):** In den Vertragsdetails gibt es den eingeklappten Block „Preisverlauf“. Mit **Preis ab Datum eintragen** hältst du fest, ab wann sich Arbeitspreis, Niedertarif, Abwasserpreis oder Grundpreis ändern (auch in der Zukunft, leere Felder bleiben unverändert); Einträge lassen sich bearbeiten und löschen. Zunächst wird der Verlauf nur gespeichert und angezeigt, die Berechnungen nutzen weiter den aktuellen Preis.

## [0.26.1]

### Geändert
- Der Seitenleisten-Eintrag heißt jetzt standardmäßig „Tariffy“ (das frühere Standard-Panel gibt es nicht mehr). Ein selbst gewählter Name bleibt erhalten; Platzhalter und Hinweistext der Einstellung nennen den neuen Standard.

## [0.26.0]

### Hinzugefügt
- **Vertrag bearbeiten im Schema des Anlegens (Strom, Strom HT/NT, Gas, Wasser):** Der Stift öffnet statt der zwei Formularschritte dieselben Schritte wie beim Anlegen, schon mit den gespeicherten Werten gefüllt: Anbieter und Tarif (mit Vertragsname, Zählernummer, Marktlokations-ID und Kontaktdaten), Konditionen, Preise, Verbrauch, Darstellung und Erinnerung sowie bei Strom und Gas mit einem Preis **Preisanpassung eintragen** (angekündigter neuer Arbeitspreis ab einem Datum, wirkt auf die Prognose). Über Chips oben springst du direkt zu jedem Schritt, **Speichern** gibt es auf jedem Schritt, „Vertrag löschen“ auf dem letzten. Die Sparte lässt sich nicht ändern. Die Seite liest die Felder vorab aus einem Probe-Ablauf von Home Assistant (nichts wird gespeichert) und speichert in einem echten Ablauf; Fehler springen zum Schritt mit dem Feld. Alle anderen Sparten und der Folgevertrag behalten ihre bisherigen Dialoge, und falls das Formular etwas Unerwartetes enthält, öffnet sich der bisherige Dialog.

### Behoben
- **Neuer Vertrag:** Unter „Weitere Optionen“ auf der Seite „Preise“ stand ein Auswahlfeld für die Sparte, die schon feststeht. Es ist weg.

## [0.25.2]

### Hinzugefügt
- **Kfz-Versicherung:** Die Details eines Vertrags zeigen Schadenfreiheitsklasse Haftpflicht und Kasko, die Kaskoversicherung (keine, Teilkasko, Vollkasko) und die Selbstbeteiligungen, soweit eingetragen (Tariffy-Issue #189).

## [0.25.1]

### Hinzugefügt
- **Menüknopf auf dem Handy:** Ist Tariffy Glow als Panel geöffnet und die Seitenleiste von Home Assistant ausgeblendet (schmaler Bildschirm), steht links neben dem Namen ein Knopf mit drei Strichen, der die Seitenleiste öffnet. Der Wisch nach rechts funktioniert weiter. Als Dashboard-Karte erscheint der Knopf nicht.

## [0.25.0]

### Hinzugefügt
- **Neuer Vertrag mit Assistent (Strom, Strom HT/NT, Gas, Wasser):** „+ Neuer Vertrag“ fragt zuerst nach der Sparte (Kacheln nach Gruppen) und führt dann in sechs Schritten durch das Anlegen: Anbieter und Tarif (mit Zähler- und Marktlokationsnummer, Kontaktdaten des Anbieters), Vertragskonditionen (Ende und Erinnerungstext werden berechnet), Preise, Verbrauch, Darstellung und Erinnerung. Das Formular von Home Assistant bleibt die Grundlage: der Assistent liest die Felder vorab aus einem Probe-Ablauf, der nichts speichert, und legt den Vertrag am Ende in einem echten Ablauf an. Meldet Home Assistant einen Fehler, springt der Assistent zur passenden Seite. Pflichtfelder sind markiert, ein Hinweis warnt (ohne zu sperren) vor einem schon vorhandenen Vertrag desselben Anbieters und Tarifs. Der Außenzähler beim Wasser wird gleich mit angelegt.
- Alle anderen Sparten behalten das bisherige Formular; die Sparte ist dort nur vorausgewählt.

## [0.24.2]

### Behoben
- **Einstellungen:** Schlägt das Lesen des Zustands fehl, zeigt die Karte den Fehler mit „Erneut versuchen“ und sperrt Schalter und Namensfeld, statt „Aus“ und einen leeren Namen anzuzeigen (ein Speichern hätte den Namen überschreiben können).
- Veraltete Kopfkommentare (Ablage unter `/config/www/`, Lizenzdatei `dist/OFL-Outfit.txt`) korrigiert.

## [0.24.1]

### Behoben
- **Hilfetexte der Einstellungen:** Der Name in der Seitenleiste und die Dashboard-Karte wirken sofort (in einer echten Home-Assistant-Instanz getestet). Die Texte sagten noch „nach dem Neuladen der Seite“; nur nach dem Ausschalten wird die Karte erst beim nächsten Neuladen nicht mehr geladen.

## [0.24.0]

### Hinzugefügt
- **Einstellungen:** Eingabefeld „Name in der Seitenleiste“ (nur Administratoren, gilt für alle Benutzer). Es ändert nur die Beschriftung des Eintrags „Tariffy Glow“ in der Seitenleiste, zum Beispiel in „Haushaltskosten“. „Standard“ stellt den ursprünglichen Namen wieder her. Gespeichert wird über `tariffy/settings_set` mit `glow_title` (Tariffy-Issue #178).

## [0.23.0]

### Hinzugefügt
- **Einstellungen (#10, Punkt 1):** Schalter „Glow-Karte in Dashboards bereitstellen“ (nur Administratoren). Er liest den Zustand mit `tariffy/settings_get`, setzt ihn mit `tariffy/settings_set`, übernimmt den Zustand aus der Antwort und zeigt bei einem Fehler eine Meldung, ohne den Schalter umzustellen. Der Hinweis zum Neuladen und zur Größe der Karte steht daneben.

### Behoben
- **Frühere Laufzeit ohne Abschläge (#10, Punkt 2):** Beim Öffnen einer Laufzeit der Historie ohne gespeicherte Beträge erscheinen die Zahlungen sofort. Gespeichert wird erst, wenn ein Betrag eingetragen wird.

## [0.22.0]

### Hinzugefügt
- **Kredit (#9, Punkte 1 und 2):** Passt die Rate nicht zur Berechnung (`kredit_rate_passt === false`), steht im Kredit ein Hinweis mit der Abweichung in Prozent und der berechneten Rate, dazu die Zeile „Berechnete Rate“. „Tilgung bisher“ zeigt den getilgten Betrag in Euro.
- **Wasser (#9, Punkt 3):** Mit Außenzählern stehen „Wasserpreis inkl. Abwasser“ (`wasserpreis_voll`) und „Mischpreis (Hauptzähler)“ nebeneinander.
- **PV (#9, Punkt 4):** „Quelle der Autarkie“ und der Vermerk „Näherung“.
- **Pauschalvertrag (#9, Punkt 5):** Mit Ende zeigt die Preiskachel „Über die Laufzeit“ (`jahreskosten`).

### Geändert
- **Warnung (#9, Punkt 6):** Der rote Chip „Nachzahlung droht“ erscheint auch bei einer bestätigten, noch aktiven Warnung (`abschlag_warnung_aktiv`), nicht nur bei negativer Prognose.

## [0.21.0]

### Hinzugefügt
- **Geplante Abschlagsänderung (#6, Punkt 1):** Im Abschlag-Block steht eine geplante Änderung („Ab <Datum> geplant“), dazu der Button „Änderung planen“ bzw. „Geplante Änderung bearbeiten“ mit Datum und Betrag. „Plan entfernen“ löscht sie wieder (`tariffy/abschlag_geplant_save`).
- **Rat für die nächste Laufzeit (#7, Punkt 1):** Nähert sich das Vertragsende und liefert Tariffy `abschlag_kurz_vor_ende` mit `abschlag_naechste_laufzeit`, nennt der Hinweis (Hinweise, Vertrag, Kostenspalte) den passenden Abschlag für die nächste Laufzeit, getrennt nach Nachzahlung und Guthaben sowie mit und ohne Vertragsende.
- **Übertrag (#8, Punkt 4):** Ein Saldo, der in die nächste Laufzeit übertragen wurde, trägt in der Historie den Vermerk „in die nächste Laufzeit übertragen“.

### Geändert
- **Abschlagszeiträume (#6, Punkt 2):** Die aktuelle Laufzeit endet in der Abschlagsrechnung einen Tag vor dem Beginn des Folgevertrags.
- **Beschriftung (#7, Punkt 3):** „Letzte 365 Tage“ statt „Hochgerechnet“, wenn Tariffy den rollierenden Verbrauch liefert.
- **Streaming (#8, Punkt 3):** Der Block Einmalposten erscheint auch ohne Posten, damit man den ersten anlegen kann.

## [0.20.0]

### Hinzugefügt
- **Prognose der Restlaufzeit (#5, Punkt 5):** Block im Vertrag und im Popup mit verwendeter Methode, gewählter Methode (wenn Tariffy auf linear zurückgefallen ist), Verteilung auf die Monate, Preisänderung mit Durchschnittspreis, einer kleinen Monatsgrafik und der Liste der Monate mit Verbrauch und Kosten. Er erscheint nur, wenn Tariffy `prognose_monate` liefert.
- **Vorschau (#5, Punkt 1):** Hat ein Folgevertrag noch keinen Abschlag, schreibt die Vorschau den bisherigen Abschlag fort, damit der Monat nicht zu niedrig aussieht, und sagt es mit einem Hinweis. Ein zweiter Hinweis nennt Verträge mit Folgevertrag, aber ohne Ende des bisherigen Vertrags (dann zählt der Folgevertrag erst mit einem Ende).

### Geändert
- **Guthaben ohne Prognose (#5, Punkt 2):** Fehlt `prognose_real` (zum Beispiel bei einem kurzen Folgevertrag), gilt der Saldo von heute für Chip, Farbe und Wert in Liste, Übersicht und Hinweisen.

### Geprüft
- Die neuen Formularfelder (`prognose_methode` mit Optionstexten, `prognose_profil`, `preis_aenderung_datum`, `arbeitspreis_neu`, Fehlerschlüssel `prognose_profil` und `preis_wechsel`) und `next_saldo_uebernehmen` im Folgevertrag kommen aus dem Schema des Backends und werden von der Karte angezeigt. Das Häkchen „In der Prognose berücksichtigen“ im Einmalposten gibt es seit 0.17.0.

## [0.19.0]

### Hinzugefügt
- **Vertragsliste wie die Startseite (#5, Punkt 3):** Die Seite „Verträge“ hat dieselbe Sortierung wie die Übersicht (Dringlichkeit, Abschlag, Gesamtkosten, Laufzeit, Restlaufzeit, Art, dazu neu **Name** und **Reihenfolge der Integration**) mit Umkehr-Knopf. **Gruppieren** nach Sparte, nach Label oder ohne Gruppierung. Ein Vertrag mit mehreren Labels steht unter jedem seiner Labels. Die Wahl wird im Browser gemerkt.
- **Informationsdichte (#5, Punkt 4):** Umschalter „Aktuell | Erweitert“ in der Vertragsliste und in der Übersicht. Erweitert zeigt je Vertrag die wichtigsten Werte auf einen Blick (Abschlag oder Rate, Kosten bisher, Saldo heute, Prognose zum Vertragsende, Verbrauch, Restlaufzeit, bei Pauschalverträgen Ende und Kündigungsfrist, bei Krediten Restschuld und Tilgung, bei Leasing Kilometer und erwartete Kosten).

## [0.18.0]

### Hinzugefügt
- **Helles Design (#2):** Zusätzlich zum dunklen Design. Auto folgt `hass.themes.darkMode` und wechselt sofort mit Home Assistant. Feste Wahl „Auto | Hell | Dunkel“ in den Einstellungen (im Benutzerkonto gespeichert) oder mit `theme: auto|light|dark` in der Kartenkonfiguration. Alle Farben stehen als Variablen, die Akzentfarben sind für hellen Grund abgedunkelt.
- **Historie von Hand pflegen (#3, nur Admins):** Laufzeiten ergänzen („Alten Vertrag hinzufügen“), bearbeiten und löschen, mit Live-Berechnung (`tariffy/history_calc`, `history_save`, `history_delete`), grau hinterlegten Vorschlägen für Verbrauch, Kosten, Gezahlt und Saldo und optionalen Abschlägen je Zahlung.

### Geändert
- **Einmalposten (#4):** Die Summenzeile heißt „Summe über alle Laufzeiten“, Posten vor dem Beginn des laufenden Vertrags tragen den Zusatz „frühere Laufzeit“.
- **Letzte Laufzeit (#4):** Der Verbrauch zeigt den Zeitraum, z. B. „Letzte Laufzeit (01.10.–30.11.2026)“.

## [0.17.0]

### Hinzugefügt
- **Gruppen:** Das Vertragsfeld `gruppe` steht im Vertrag, ist im Formular bearbeitbar, und der Tab Kosten zeigt je Gruppe (ab zwei Verträgen) eine Tabelle mit Kosten bisher, Saldo heute, Prognose und Abschlag samt Summe. Die Gesamtsumme zählt jeden Vertrag nur einmal.
- **Preisentwicklung in der Historie:** Verbrauchsverträge zeigen den Preis je Einheit je Laufzeit (die laufende oben) mit Umschalter „Je Laufzeit | Je Kalenderjahr“. Die Jahresansicht verteilt eine Laufzeit über den Jahreswechsel nach Tagen und rechnet den verbrauchsgewichteten Durchschnittspreis. Abwasserpreis (Wasser) und Niedertarifpreis (HT/NT) werden angezeigt.
- **Einmalposten:** Kennzeichen „In der Prognose berücksichtigen“ (`uebertrag`) im Dialog und in der Liste. Das Feld `saldo_uebernehmen` kommt über das Formular des Folgevertrags.
- **Monatsrechnung (Strom ohne Abschlag):** `kosten_monat` und `prognose_monat` erscheinen im Vertrag und ersetzen den Abschlag in der Monatssumme. Die Abschlagsempfehlung entfällt bei diesen Verträgen.
- `LICENSE` (MIT) und dieses Changelog.

### Hinweis
- `kosten_statistik` ist ein Formularfeld (Statistik-Auswahl) und wird seit 0.16.1 im Bearbeiten-Dialog angeboten. Die Hochrechnung in den ersten 14 Tagen einer Laufzeit rechnet Tariffy selbst (`verbrauch_hochgerechnet`), die Karte übernimmt die Werte unverändert.

## [0.16.1]
- Bearbeiten-Formular kennt Uhrzeit, Statistik und Auswahl mit anderem Wert.

## [0.16.0]
- Klick auf einen Vertrag in der Übersicht öffnet ein Popup mit allen Werten.

## [0.15.0]
- Kunden- und Zählernummern, Einmalposten, gezahlte Abschläge, Außenzähler (Admins).

## [0.14.0] und früher
- Vertragsanlage, Folgevertrag, Verlängerung, Englisch, Kostenansichten, Vorschau, Historie, Einstellungen mit Farben und Symbolen. Einzelheiten stehen im Git-Verlauf.
