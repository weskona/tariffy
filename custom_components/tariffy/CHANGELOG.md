# Changelog

Alle nennenswerten Änderungen an Tariffy werden in dieser Datei festgehalten.

Das Format basiert auf [Keep a Changelog](https://keepachangelog.com/de/1.1.0/),
das Projekt folgt [Semantic Versioning](https://semver.org/lang/de/).

## [Unreleased]

## [1.37.0-rc.8] - 2026-12-22

### Hinzugefügt
- **Preisverlauf:** Rechnet ein Vertrag seinen Verbrauch ab einem Zählerstand bei Vertragsbeginn, sagen die Kachel „Preisverlauf“ und der Dialog „Preis ab Datum“ jetzt, dass der Preisverlauf dann noch nicht für „Kosten bisher“, Saldo und Prognose gilt (Tariffy kennt die Verteilung des Verbrauchs auf die Preisabschnitte nicht und rechnet mit dem Preis des Vertrags). Nur eine Anzeige, an den Berechnungen ändert sich nichts. Karte 0.40.4.

## [1.37.0-rc.7] - 2026-12-21

### Behoben
- **Einspeisung:** Der Dialog „Jahresablesung“ schreibt „entspricht deinem Stand“ statt „gleich als dein Stand“, wenn der Sensor genau deinen Wert zeigt. Karte 0.40.3.

### Hinzugefügt
- **Design „Home Assistant“:** Kacheln und Dialog übernehmen `--ha-card-backdrop-filter` des HA-Themes (Unschärfe für Glas-Themes mit halbtransparenten Karten). Ohne Wert im Theme ändert sich nichts.

## [1.37.0-rc.6] - 2026-12-21

### Behoben
- **Einspeisung:** Eine nachträglich eingetragene Jahresablesung für ein schon gebuchtes Jahr (z. B. über den Stift bei „Frühere Abrechnungsjahre“) wirkt jetzt: Das Jahr wird aus dem gemeldeten Zählerstand neu gerechnet (Menge, Vergütung, Saldo) und zeigt die Ablesung. Bisher wurde der Stand zwar gespeichert, das gebuchte Jahr blieb aber „berechnet“. Jahre mit Werten laut Abrechnung des Netzbetreibers werden nie überschrieben. Karte 0.40.2: Die Zeile zur Sensor-Abweichung unter einem Abrechnungsjahr steht linksbündig unter dem Jahr; ist die Ablesung fällig, heißt der Knopf in der Kachel „+ Jahresablesung eintragen“ und öffnet eine neue Ablesung (die letzte änderst Du bei „Frühere Abrechnungsjahre“).


## [1.37.0-rc.5] - 2026-12-21

### Behoben
- **Einspeisung:** Die Jahresablesung scheitert nicht mehr an kleinen Abweichungen zwischen Zähler und Sensor. Maßgeblich ist der Zählerstand des Netzbetreibers, der Sensor ist nur eine Gegenprobe mit Toleranz max(50 kWh, 3 %) in beide Richtungen. Gesperrt bleibt nur Eindeutiges (negativ, keine Zahl, Datum in der Zukunft oder außerhalb des Vertrags). Bei größerer Abweichung fragt Tariffy mit den Zahlen nach und speichert auf „Trotzdem speichern“. Die Rechnung bleibt gleich: Menge des Jahres = gemeldeter Stand − Stand zum Jahresanfang, das Folgejahr startet beim gemeldeten Stand.

### Hinzugefügt
- **Einspeisung:** Die Abweichung des Sensors wird angezeigt: unter jedem früheren Abrechnungsjahr mit Ablesung („Zähler 3.716 kWh · Sensor 3.692 kWh · Sensor 24 kWh niedriger (−0,6 %)“, zwischen zwei Ablesungen auch die Jahresmenge laut Sensor), live im Dialog „Jahresablesung eintragen“ und in der Kachel „Jahresablesung“. Nur Anzeige, gerechnet wird nichts anders. Karte 0.40.0.
## [1.37.0-rc.4] - 2026-12-21

### Hinzugefügt
- Glow-Karte: neue Design-Wahl **Home Assistant** (Einstellungen → Design, vierter Knopf; Kartenkonfiguration `theme: ha`). Wie Auto folgt sie Hell/Dunkel von Home Assistant und übernimmt zusätzlich Hintergrund, Kacheln, Linien, Textfarben und Eckenradius aus deinem Home-Assistant-Theme. Die Farben für Guthaben, Nachzahlung und Warnungen bleiben fest (Issue 219).
- Glow-Karte: Die Farben lassen sich von außen mit CSS-Variablen setzen: `tariffy-bg`, `tariffy-tile`, `tariffy-tile-start`, `tariffy-tile-end`, `tariffy-line`, `tariffy-text`, `tariffy-muted`, `tariffy-dim`, `tariffy-field`, `tariffy-radius` und die Akzente `tariffy-green`, `-red`, `-orange`, `-blue`, `-gold`, `-cyan`, `-violet`, in einem Theme oder mit card-mod. Ohne Eintrag sieht die Karte exakt aus wie bisher. Glow-Karte 0.39.0.

## [1.37.0-rc.3] - 2026-12-20

### Geändert
- Kredit: Eine **Sondertilgung wirkt ab der ersten Rate nach dem Monatsende** ihres Datums (Issue 214). Die Rate im selben Monat rechnet ihre Zinsen noch auf dem alten Saldo, so wie die Banken es tun (Stichtag Monatsende). Beispiel: Eine Zahlung am 10., 15. oder 20. Dezember zählt ab der Januar-Rate. Die **Restschuld heute** und „Getilgt bisher“ zählen sie weiter ab ihrem Datum. Das gilt für eingetragene und geplante Sondertilgungen, Tilgungsende, Zinsen und Vorschau. Kredite ohne Sondertilgungen bleiben unverändert. Die bisherige Regel (ab der Rate auf oder nach dem Datum) rechnete einen Monatszins auf den Betrag zu wenig, bei 10.000 € und 3 % etwa 25 €.

### Behoben
- Glow-Karte (Issue 183): Felder, die auch negative Beträge erlauben (z. B. Einmalposten), haben einen **±-Knopf**, weil die Dezimal-Tastatur des iPhones kein Minuszeichen hat.
- Glow-Karte (Issue 183): Der Preisverlauf-Dialog und seine Kachel beschrifteten Gaspreise mit **€/m³**, wenn der Gaszähler in m³ zählt. Gas und Strom werden je kWh bepreist, nur Wasser nutzt die Einheit seines Zählers. Glow-Karte 0.38.1.

## [1.37.0-rc.2] - 2026-12-20

### Hinzugefügt
- Strom und Strom HT/NT: **Gutschrift je kWh aus einem Sensor** (Issue 215), z. B. der SmartConnect-Bonus von Octopus für gesteuert geladene Energie. Im Assistenten (Schritt „Preise“, Abschnitt „Gutschrift je kWh“) trägst Du einen aufsummierenden kWh-Sensor und einen Satz (€/kWh) ein. Die Gutschrift ist Menge × Satz, senkt die Kosten bisher, den Saldo heute und die Prognose zum Vertragsende und steht in eigenen Zeilen und Kacheln. Ein Satz kann **ab einem Datum** gelten: Neue Sätze trägst Du in den Vertragsdetails mit „+ Satz ab Datum eintragen“ ein (nur Administratoren); jeder Zeitraum rechnet mit dem Satz, der damals galt.
- Die gutgeschriebene Menge wird nie höher gerechnet als Dein Verbrauch; die Prognose nimmt den Tagesdurchschnitt der Menge seit dem ersten Satz und kappt sie am hochgerechneten Verbrauch.
- Zwei neue Sensoren **Gutschrift (Bisher)** und **Gutschrift Menge**, nur bei Verträgen mit Gutschrift-Sensor. Ein Folgevertrag behält den Sensor und den zuletzt geltenden Satz.

### Geändert
- Ohne Gutschrift-Sensor sind alle Werte genau wie vorher. Glow-Karte 0.38.0.

## [1.37.0-rc.1] - 2026-12-20

### Hinzugefügt
- Kredit: **Sondertilgungen** (Issue 214). Eine neue Kachel in den Vertragsdetails listet sie auf; Eintragen, Ändern und Löschen (nur Administratoren) mit Live-Vorschau der Restschuld und des neuen Tilgungsendes. Eine Sondertilgung senkt die Restschuld ab der nächsten Rate, die Rate bleibt gleich, der Kredit ist früher getilgt. Die Kachel Restschuld zeigt das Tilgungsende und wie viel früher es ist, die Kachel Zins die Zinsen gesamt und die Ersparnis.
- Kredit: optionale **geplante Sondertilgung pro Jahr** (Betrag und Datum) nur für die Prognose sowie optional das **Ende der Zinsbindung** mit der Restschuld an diesem Tag.
- Vier neue Kredit-Sensoren: **Getilgt bisher**, **Tilgungsfortschritt**, **Tilgungsende** und **Restschuld am Ende der Zinsbindung** (nur mit Datum).

### Geändert
- Kredit: **Gezahlt bisher** zählt nur die Raten; Sondertilgungen zählen zur getilgten Summe. Ohne eingetragene Sondertilgungen sind alle Werte genau wie vorher.

## [1.36.0-rc.4] - 2026-12-19

### Behoben
- Glow-Karte: Beträge mit Leerzeichen nach dem Minus (`- 175,95`) oder mit typografischem Minus (`−175,95`) werden akzeptiert, z. B. bei Einmalposten. Felder, die negative Beträge erlauben, melden im Fehlertext nicht mehr „null oder größer“.
- Bearbeiten-Dialog, Schritt „Preisanpassung“: Ein Hinweis verweist für den Grundpreis und für die Kosten bisher auf den Preisverlauf in den Vertragsdetails. Glow-Karte 0.36.2.

## [1.36.0-rc.3] - 2026-12-18

### Behoben
- Einspeisung-Details: Bei mittlerer Bildschirmbreite rutschte die dritte Spalte unter die erste und ließ eine Lücke. Die drei Spalten passen jetzt ab etwa 930 px nebeneinander, darunter nimmt die dritte die volle Breite. Glow-Karte 0.36.1.

## [1.36.0-rc.2] - 2026-12-18

Zweiter Release Candidate. Korrekturen nach Rückmeldungen zu 1.36.0-rc.1. **Bestehende Verträge laufen unverändert weiter**: Betroffen sind nur Verträge der Sparte Einspeisung.

### Hinzugefügt
- **Einspeisung: Vertragsende und Mindestlaufzeit sind optional.** Ohne Ende läuft der Vertrag unbefristet (keine Restlaufzeit, keine Erinnerung). Das Formular schlägt Beginn + 20 Jahre vor.
- **Einspeisung: „Abschlag ab Datum“.** Änderungen des monatlichen Abschlags lassen sich mit Datum erfassen; Jahresabschluss und Vorjahre-Vorschau nutzen diesen Verlauf je Jahr.
- **Einspeisung: Dialog „Jahresabrechnung“ (Stift je Jahr).** Ablesetag, Zählerstand, eingespeiste kWh, Vergütung, Messstellenbetrieb und ausgezahlte Abschläge wie auf der Abrechnung eintragen; leere Felder bleiben berechnet. Gekennzeichnet als „laut Abrechnung“, wird nie automatisch überschrieben, kann zurückgesetzt werden.
- **Einspeisung: Kachel „Gesamt seit Beginn“** und neuer Sensor **Einspeisung gesamt** (kWh, mit Vergütung, Saldo und Jahren als Attributen).

### Behoben
- **Einspeisung: erstes Vorjahr** wird mit gesetztem Startwert aus dem Startwert berechnet (Stand am Jahresende minus Startwert) und gegen die Statistik geprüft (Hinweis bei Abweichung). Nicht voll abgedeckte Jahre werden als „(ab dd.mm.)“ markiert, statt einen späteren Wert als Jahresanfang zu nehmen.
- Ausgezahlte Abschläge früherer Jahre kommen aus dem Abschlagsverlauf, nicht aus dem heutigen Abschlag.
- Layout der Einspeisung-Details: einzeilige Werte, drei bündige Spalten, Salden grün/rot, kein „−0,00 €“.

## [1.36.0-rc.1] - 2026-12-18

Release Candidate der nächsten Version. Bitte melde Probleme über das Fehlerformular und nenne genau diese Version. **Bestehende Verträge laufen unverändert weiter**: An deinen vorhandenen Verträgen, Zahlen und Sensoren ändert sich nichts. Die neue Sparte **Einspeisung** gibt es nur für Verträge, die du selbst anlegst.

### Added

- **Neue Sparte *Einspeisung* (Issue 200).** Verfolgt die Einspeisevergütung deiner Solaranlage: eingespeiste Energie (aus einem zählenden Sensor, geschützt gegen Zähler-Resets, nicht erreichbare Sensoren und unmögliche Sprünge), Satz je kWh (fest oder aus einem Sensor; ein ungültiger Sensorwert fällt auf den zuletzt gültigen und dann den festen Satz zurück, nie auf 0), optional zwei Stufen nach Anlagengröße (kWp), Messstellenbetrieb, Prognose für das Abrechnungsjahr (nach dem Vorjahr, sonst linear) und der Saldo. **Plus heißt: Du bekommst Geld, minus: Du musst zahlen.** Das Abrechnungsjahr ist das Kalenderjahr (oder das Vertragsjahr); der Vertrag läuft über die ganze Laufzeit weiter, jedes fertige Jahr wird **automatisch abgeschlossen** in die Historie gelegt, auf Wunsch mit Übernahme des Saldos. Die Einnahmen zählen nicht in die Kosten deiner anderen Verträge. **Jahresablesung:** Der Netzbetreiber rechnet meist bis zum Zählerstand eines Tages im Dezember ab; trage diesen Tag und Zählerstand ein (in Tariffy Glow oder im Optionsformular des Vertrags), dann endet das Jahr dort, die Resttage bis 31.12. zählen im nächsten Jahr, auch wenn Du sie erst nach dem Jahreswechsel einträgst. Ab 1. Dezember erscheint ein Hinweis, solange nichts eingetragen ist. Sieben Sensoren, Anlegen und Bearbeiten in Tariffy Glow (Karte 0.35.0), Wiki-Seite *Vertrag: Einspeisung*. Kennungen von Verträgen sind keine Sensoren oder Attribute. **Vorjahre auf Knopfdruck:** Eine Schaltfläche in der Historie berechnet frühere Abrechnungsjahre aus den Langzeitstatistiken des Einspeisezählers (erst Vorschau, Kennzeichnung *berechnet*, vorhandene Jahre werden nie überschrieben); mit dem Stift je Jahr trägst Du Ablesetag und Zählerstand für frühere Jahre nach (Stand aus der Sensor-Historie vorgeschlagen).

### Fixed

- **Tariffy Glow: Das grüne Blatt eines Ökostrom-Vertrags steht wieder in der Vertragsübersicht.** Das Panel bekam die Einstellung (`oekostrom`) nicht, deshalb erschien das Blatt nur im Dialog zum Anlegen und Bearbeiten. Jetzt steht es neben dem Namen des Vertrags in der Liste, in den Details und auf den Kacheln. Nur Anzeige; keine Zahl ändert sich.

## [1.35.1-rc.1] - 2026-12-18

Release Candidate der nächsten Version. Bitte melde Probleme über das Fehlerformular und nenne genau diese Version. **Bestehende Verträge laufen unverändert weiter**: Es ändert sich nur die Darstellung von Tariffy Glow (Karte 0.34.0); an deinen Verträgen, Zahlen und Sensoren wird nichts angefasst.

### Changed

- **Tariffy Glow: Die Auswahl der Informationsdichte heißt *Kompakt | Erweitert*** statt *Aktuell | Erweitert*.
- **Tariffy Glow auf dem Handy: Die Filter der Übersicht sind zwei Auswahllisten**, *Vertragsart* und *Label*, statt vieler Knöpfe. Auf breiten Bildschirmen bleiben die Knöpfe. Neu ist der Filter **Ohne Label**: er zeigt die Verträge ohne Label (nur, wenn es überhaupt Labels gibt).

### Fixed

- **Tariffy Glow auf dem Handy: Die Sortierleiste in Übersicht und Verträgen bricht um**, statt die Seite breiter als den Bildschirm zu machen. Dadurch öffnete sich das Vertrags-Popup zu groß und man musste es herauszoomen; es passt sich jetzt der Bildschirmbreite und -höhe an.

## [1.35.0] - 2026-12-18

# ⚠️ WICHTIG – BITTE VOR DEM UPDATE LESEN ⚠️

# 🔴 VIER SENSOREN ENTFALLEN: KUNDENNUMMER, KENNZEICHEN, ZÄHLERNUMMER, ZÄHLERNUMMER (NT) 🔴

# 🔴 AUTOMATIONEN, TEMPLATES UND DASHBOARDS, DIE SIE NUTZEN, MELDEN „ENTITÄT NICHT GEFUNDEN“ 🔴

**Warum.** Zustand und Attribute eines Sensors kann jeder Benutzer von Home Assistant lesen, und der Recorder speichert sie. Vertragskennungen gehören nur dem Administrator. Panel und Diagnose hielten sie Nicht-Administratoren schon vor; jetzt tragen auch die Sensoren sie nicht mehr.

**Was wegfällt.** Die Sensoren *Kundennummer*, *Kennzeichen*, *Zählernummer* und *Zählernummer (Niedertarif / NT)*, dazu die Attribute `kundennummer` und `marktlokation` der Sensoren *Arbeitspreis* und *Nächster Wechsel*. **Beim Laden des Vertrags werden die alten Entitäten aus der Registry gelöscht**; ihre Historie geht damit verloren. Wenn eine Automation, ein Template oder ein Dashboard einen davon nutzt, ändere das vor dem Update.

**Was bleibt.** Die Werte selbst bleiben in deinen Verträgen, in der Sicherung und im Panel (Block *Vertrag*), wo sie **nur Administratoren** sehen. An den Zahlen ändert sich nichts.

**Alles andere:** Bestehende Verträge behalten ihre Zahlen, solange Du keine der neuen Funktionen nutzt oder einen Preisverlauf einträgst.

Dieses Release fasst die Release Candidates `1.35.0-rc.1` bis `1.35.0-rc.6` zusammen.

### Removed

- **Die Sensoren *Kundennummer*, *Kennzeichen*, *Zählernummer* und *Zählernummer (Niedertarif / NT)* entfallen**, und die Attribute `kundennummer` und `marktlokation` verschwinden von den Sensoren *Arbeitspreis* und *Nächster Wechsel*. Siehe den Hinweis oben.

### Added

- **Kfz-Versicherung: Der Folgevertrag kennt die Fahrzeugangaben.** Das Folgevertrag-Formular (Home Assistant und Tariffy Glow, dort als neuer Schritt *Fahrzeug*) nimmt **Kennzeichen, erlaubte Kilometer pro Jahr, Schadenfreiheitsklasse Haftpflicht, Kaskoversicherung, Schadenfreiheitsklasse Kasko und beide Selbstbeteiligungen** auf. Leere Felder behalten den Wert des laufenden Vertrags; die anderen Sparten und Versicherungsarten bekommen diese Felder nicht.

### Changed

- **Preisverlauf (Stufe 3): Prognose und Abschlag-Empfehlung nutzen ihn** (Issue 183), für Strom, Strom HT/NT, Gas und Wasser. Der Rest der Laufzeit wird an jedem Eintrag des Preisverlaufs geteilt (auch an angekündigten Preisen in der Zukunft); jedes Stück rechnet mit dem Arbeitspreis und dem Grundpreis, die dann gelten, der erwartete Verbrauch kommt weiter aus der gewählten Prognose-Methode. Die Gesamtkosten der Laufzeit sind die Kosten bisher plus diese Stücke; der Prognose-Saldo, die Abschlag-Empfehlung und der Abschlag für die nächste Laufzeit folgen. Eine im Vertrag eingetragene Preisanpassung (*Preisanpassung eintragen*) zählt jetzt wie ein Eintrag des Verlaufs; steht für denselben Tag ein Eintrag im Verlauf, gilt dieser. Einträge nach dem Ende der Laufzeit ändern nichts. **Ohne Einträge und bei allem, was sich nicht eindeutig berechnen lässt, bleiben die Zahlen genau wie vorher**: Börsenpreis-Tarife, Preis aus einer Kosten-Statistik, Staffelpreise, Tag/Nacht-Tarif, Wasser mit Außenzählern oder ohne festen Abwasserpreis, ein manueller Startwert, PV-Autarkie, HT/NT und Wasser mit der Prognose-Methode *Historie* oder eine fehlende Zählerstatistik bei einem Eintrag in der Vergangenheit.
- **Tariffy Glow: Neuer Vertrag nutzt für jede Sparte die Schritte.** Sparte wählen, dann Seiten mit *Schritt n von m*, einer kurzen Erklärung und Pflichtfeldern (*); **Weiter** bleibt gesperrt, bis sie gefüllt sind, die letzte Seite hat **Vertrag anlegen**. Internet, Mobilfunk, Streaming, Sonstiges, Versicherung (bei Kfz mit dem Schritt *Fahrzeug*), Hauskosten, Leasing und Kredit folgen Strom, Gas und Wasser. Der Vertrag heißt wie der Tarif (beim Kredit wie die Bezeichnung, sonst wie die Bank; ein Tarif ist dort keine Pflicht, wohl aber Kreditsumme, Laufzeit und Soll- oder Effektivzins). Im Hintergrund läuft das Formular von Home Assistant, Prüfungen und gespeicherte Werte bleiben also gleich.
- **Tariffy Glow: Vertrag bearbeiten nutzt für jede Sparte die Schritte des Anlegens.** Über Chips oben springst Du zu jedem Schritt, **Speichern** gibt es auf jedem Schritt, *Vertrag löschen* auf dem letzten; die Sparte lässt sich nicht ändern. Enthält das Formular etwas Unerwartetes, öffnet sich der bisherige Dialog.
- **Tariffy Glow: Folgevertrag planen nutzt die Schritte.** Aus dem langen Formular werden Seiten mit Chips oben: *Wechsel*, *Neuer Tarif*, *Preise* und, wo es etwas zu übernehmen gibt, *Übernahme* (Kfz-Versicherung: *Fahrzeug*); **Speichern** gibt es auf jedem Schritt. Pflicht ist nur das Wechseldatum. **Ein leeres Wechseldatum entfernt den Plan nicht mehr**; dafür gibt es auf dem letzten Schritt den Button **Folgevertrag entfernen** (mit Rückfrage). Das Verlängern (*Vertrag verlängern*) behält seinen Dialog.

### Fixed

- **Kfz-Versicherung: Schadenfreiheitsklassen, Kaskoversicherung und Selbstbeteiligungen gehen beim Tarifwechsel nicht mehr verloren.** Bisher blieben nur Kennzeichen und Kilometer pro Jahr erhalten; die übrigen Angaben verschwanden, sobald der Folgevertrag übernahm. Jetzt bleiben sie (oder nehmen den im Folgevertrag geplanten Wert).

## [1.34.0] - 2026-12-17

# ⚠️ WICHTIG – BITTE VOR DEM UPDATE LESEN ⚠️

# 🔴 DAS STANDARD-PANEL ENTFÄLLT – TARIFFY HAT NUR NOCH DAS GLOW-PANEL 🔴

# 🔴 MANCHE SUMMEN BEI „GEZAHLTE ABSCHLÄGE“ IN DER HISTORIE WERDEN ANDERS BERECHNET 🔴

**1. Standard-Panel entfernt.** Bisher gab es zwei Einträge in der Seitenleiste (*Tariffy* und *Tariffy Glow*). **Ab dieser Version bleibt nur noch das Glow-Panel**, und es übernimmt den Namen **Tariffy** (ein selbst gewählter Name in den Einstellungen bleibt). Die alte Adresse `/tariffy` öffnet weiterhin das Glow-Panel, Lesezeichen und Links funktionieren also weiter. Im alten Panel war nichts gespeichert: Verträge, Einstellungen, Sicherungen und die Glow-Karte für Dashboards bleiben unberührt.

**2. Neue Summen bei den Abschlägen.** In der Historie eines Vertrags mit Zähler (Strom, Gas, Wasser) und Zahlungen unter *Abschläge nach Zahlungen* ist **„Gezahlte Abschläge“ einer früheren Laufzeit jetzt genau die Summe der eingetragenen Zahlungen** (vorher nach Tagen gewichtet, das konnte um einige Euro abweichen). Die Dauer einer Laufzeit zählt jetzt ganze Kalendermonate (ein Kalenderjahr sind 12 Monate, vorher 11,99). **Gespeicherte Werte bleiben wie sie sind**; nur was der Dialog selbst ausrechnet (gekennzeichnet mit „Berechnet“) ändert sich, und erst, wenn Du die Laufzeit erneut speicherst.

**Alles andere:** Bestehende Verträge behalten ihre Zahlen, solange Du keine der neuen Funktionen nutzt. Gasverträge in `kWh`, `therm` oder `MBtu` zeigen berichtigte Kosten (siehe unten).

Dieses Release fasst die Release Candidates `1.34.0-rc.1` bis `1.34.0-rc.7` und `1.33.6-rc.1` zusammen.

### Removed

- **Das frühere Standard-Panel entfällt, Tariffy hat nur noch das Glow-Panel.** Siehe den Hinweis oben. Die Dateien des Standard-Panels werden nicht mehr ausgeliefert.

### Added

- **Preisverlauf für Strom, Strom HT/NT, Gas und Wasser (Issue 183).** In den Vertragsdetails gibt es den eingeklappten Block **Preisverlauf**. Mit **Preis ab Datum eintragen** hältst Du fest, ab wann sich Arbeitspreis (Niedertarif, Abwasserpreis) oder Grundpreis ändern, auch in der Zukunft, zum Beispiel eine angekündigte Erhöhung; leere Felder bleiben unverändert. Jeder Tag gilt nur einmal, höchstens 40 Einträge, nur für Administratoren. Er bleibt beim Bearbeiten erhalten, beginnt beim Tarifwechsel neu und steht in der Sicherung.
- **„Kosten bisher“ rechnen mit dem Preis, der im jeweiligen Zeitraum galt.** Mit Einträgen im Preisverlauf zwischen Vertragsbeginn und heute wird die Laufzeit an jedem Eintrag geteilt; der Verbrauch je Zeitraum kommt aus der Statistik des Zählers (Zählerstand an dem Tag) und wird mit dem Preis des Zeitraums multipliziert, der Grundpreis zählt je Zeitraum. **Vor dem ersten Eintrag gilt der Preis des Vertrags**, trage den früheren Preis also ab Vertragsbeginn mit ein. Der Saldo bisher folgt der neuen Kostenzahl. **Ohne Einträge, mit Einträgen, die erst in der Zukunft beginnen, und bei allem, was sich nicht eindeutig berechnen lässt, bleibt die Zahl genau wie vorher**: Börsenpreis-Tarife, Preis aus einer Kosten-Statistik, Staffelpreise, Tag/Nacht-Tarif, Wasser mit Außenzählern oder ohne festen Abwasserpreis, ein manueller Startwert oder eine fehlende Zählerstatistik an einem der Tage. Der Block zeigt, ob der Verlauf berücksichtigt wird. Prognose und Abschlag-Empfehlung nutzen ihn noch nicht.
- **Kontaktdaten und Notiz für jeden Vertrag.** Neue, freiwillige Felder: **Vertragsnummer**, **Kundenportal (Link)**, **E-Mail-Adresse für die Kündigung**, **Postadresse für die Kündigung**, **Telefon des Anbieters** und **Notiz**. Sie dienen nur der Dokumentation. Der Portal-Link muss mit `https://` beginnen, die E-Mail-Adresse wird geprüft, und jedes Feld hat eine Längengrenze. Wie die Kundennummer sind es persönliche Angaben: Das Panel sendet sie nur an Administratoren, die Diagnose schwärzt sie, und sie gehören zur Sicherung. Eine Sicherungsdatei mit ungültigem Link oder ungültiger E-Mail-Adresse lässt sich trotzdem einlesen: Nur dieses eine Feld wird verworfen.
- **Zweizählertarif (HT/NT): Jahresverbrauch je Tarif und eine Jahreskosten-Schätzung.** Neue, freiwillige Felder **Jahresverbrauch Hochtarif (HT)** und **Jahresverbrauch Niedertarif (NT)**. Sind beide ausgefüllt und beide Preise eingetragen, zeigt der Sensor *Arbeitspreis (Niedertarif / NT)* das Attribut `ht_nt_jahreskosten` neben `verbrauch_ht` und `verbrauch_nt`. Ist das Feld *Jahresverbrauch* leer, gilt die Summe beider Werte als Jahresverbrauch. Verträge ohne die neuen Felder ändern sich nicht.
- **Kfz-Versicherung: Schadenfreiheitsklassen, Kasko und Selbstbeteiligung (Issue #189).** Neue, freiwillige Felder **Schadenfreiheitsklasse Haftpflicht**, **Kaskoversicherung** (keine, Teilkasko oder Vollkasko), **Schadenfreiheitsklasse Kasko**, **Selbstbeteiligung Teilkasko** und **Selbstbeteiligung Vollkasko**. Sie dienen nur der Dokumentation. Bestehende Verträge ändern sich nicht.
- **Tariffy Glow auf dem Handy: Menüknopf links neben dem Namen.** Ist Tariffy Glow als Panel geöffnet und die Seitenleiste von Home Assistant ausgeblendet (schmaler Bildschirm), steht links neben dem Namen ein Knopf mit drei Strichen, der die Seitenleiste öffnet. Der Wisch nach rechts funktioniert weiter.

### Changed

- **Vertrag anlegen ist für Strom, Strom HT/NT, Gas und Wasser ein Assistent in Schritten.** **+ Neuer Vertrag** fragt zuerst nach der Sparte (Kacheln) und führt dann in sechs Schritten durch das Anlegen: Anbieter und Tarif, Vertragskonditionen (Vertragsende und Erinnerungstext werden berechnet), Preise, Verbrauch sowie Darstellung und Erinnerung. Pflichtfelder sind markiert, **Weiter** bleibt gesperrt, bis sie ausgefüllt sind; ein Hinweis warnt, wenn es schon einen Vertrag mit demselben Anbieter und Tarif gibt. Im Hintergrund läuft dasselbe Formular von Home Assistant, Prüfungen und gespeicherte Werte bleiben also gleich. Alle anderen Sparten behalten den bisherigen Dialog.
- **Vertrag bearbeiten nutzt dieselben Schritte wie das Anlegen (Strom, Strom HT/NT, Gas, Wasser).** Der Stift öffnet die Schritte, schon mit den gespeicherten Werten gefüllt. Über Chips oben springst Du direkt zu jedem Schritt, **Speichern** gibt es auf jedem Schritt, *Vertrag löschen* auf dem letzten. Die Sparte lässt sich nicht ändern. Enthält das Formular etwas Unerwartetes, öffnet sich der bisherige Dialog.
- **Der Seitenleisten-Eintrag heißt jetzt „Tariffy“** (ein selbst gewählter Name bleibt).

### Fixed

- **Gas in kWh, therm oder MBtu: Die Kosten waren mit einem Zähler-Sensor viel zu hoch.** Bei einem Gasvertrag mit der Einheit `kWh`, `therm` oder `MBtu` dürfen Brennwert und Zustandszahl nicht gelten, mit einem Zähler-Sensor wurden aber der Verbrauch bisher, die Prognose, die Abschlag-Empfehlung und die Historie trotzdem damit multipliziert, mit den Voreinstellungen etwa 10,5-mal zu viel. Jetzt gelten sie nur noch für `m³`, `CCF` und `ft³`; `kWh` wird nicht umgerechnet, `therm` und `MBtu` rechnen mit ihren festen Faktoren. **Verträge in `m³`, `CCF` und `ft³` ändern sich nicht.**
- **Historie: „Gezahlte Abschläge“ einer früheren Laufzeit addierte die eingetragenen Zahlungen nicht richtig (Issue #169).** 14 Zahlungen zu 25,28 € und eine zu 150 € ergaben 500,79 € statt 503,92 €, und der Saldo wich um denselben Betrag ab. Jetzt zählt jede Zahlung der Laufzeit mit ihrem Betrag. **Gespeicherte Werte bleiben wie sie sind.**
- **Historie: Die Dauer einer Laufzeit zählt ganze Kalendermonate.** 01.01. bis 31.03. des nächsten Jahres sind 15 Monate (vorher 14,95), ein Kalenderjahr 12 Monate (vorher 11,99). Das betrifft die berechneten *Kosten* und die berechneten gezahlten Abschläge ohne eingetragene Zahlungen um wenige Cent bis etwa einen Euro je Laufzeit, und erst, wenn Du die Laufzeit erneut speicherst.
- **Tariffy Glow, neuer Vertrag:** Unter *Weitere Optionen* auf der Seite *Preise* stand ein Auswahlfeld für die Sparte, obwohl sie schon gewählt ist. Es ist weg.

## [1.33.5] - 2026-12-10

Dieses Release fasst die Release Candidates `1.33.5-rc.1` bis `1.33.5-rc.6` zusammen. **Bestehende Verträge laufen weiter**: an Deinen Verträgen, Zahlen und Sensoren ändert sich nichts. Die zwei neuen Optionen sind aus oder auf Standard: Die Karte für eigene Dashboards ist **aus**, der Seitenleisten-Eintrag behält den Namen „Tariffy Glow“.

### Added

- **Tariffy-Glow-Karte auf eigenen Dashboards (#172), standardmäßig aus.** Tariffy Glow lässt sich jetzt als normale Dashboard-Karte (`type: custom:tariffy-glow`) nutzen, ohne das Panel zu öffnen. Dafür kann Tariffy die Karte auf jeder Home-Assistant-Seite laden. Ein Administrator schaltet das in den Einstellungen von Tariffy Glow ein und aus (*Glow-Karte in Dashboards bereitstellen*); es wirkt **sofort**. Erst nach dem Ausschalten wird die Karte beim nächsten Neuladen einer Seite nicht mehr geladen. Die Einstellung liegt in `.storage/tariffy.settings` und wird wieder entfernt, wenn der letzte Vertrag entladen wird. Solange sie an ist, wird die Kartendatei (ca. 320 KB) einmal auf jeder Seite geladen.
- **Eigener Name für Tariffy Glow in der Seitenleiste (#178), Standard unverändert.** Ein Administrator kann dem Seitenleisten-Eintrag „Tariffy Glow“ in den Einstellungen von Tariffy Glow einen eigenen Namen geben, zum Beispiel „Haushaltskosten“ (*Name in der Seitenleiste*). Der Name gilt für alle Benutzer, weil Home Assistant einen Seitenleisten-Eintrag für alle hat, und er ändert nur die Beschriftung, nicht die Funktion. Die Seitenleiste zeigt den neuen Namen **sofort**; *Standard* stellt „Tariffy Glow“ wieder her. Der Name liegt in `.storage/tariffy.settings` (höchstens 40 Zeichen reiner Text). Das klassische Panel behält seinen Namen.

### Changed

- **Die Glow-Karte lebt jetzt in diesem Repository.** Bisher hat Tariffy die Karte aus deepblue120s eigenem Repository (`glow-dashboard-tariffy`) kopiert und automatisch aktualisiert. Ab jetzt gehört die Karte zu Tariffy und wird hier gepflegt, gemeinsam mit deepblue120, der die ganze Geschichte seiner Arbeit behält (34 Commits; der Verlauf der Karte steht in `docs/glow-card/CHANGELOG.md`). Die Karte sieht aus und funktioniert wie vorher. Das automatische Kopieren entfällt, und zwei kleine Prüfungen (alle Texte übersetzt, keine Eingabe als HTML lesbar) laufen bei jeder Änderung der Karte. Hast Du die Karte getrennt in HACS oder in `/config/www` installiert, kannst Du diese Kopie entfernen; Tariffy bringt die aktuelle schon mit (Kartenversion 0.24.2).
- **README und Wiki beschreiben das aktuelle Panel.** Die Texte der Panel-Seiten (Übersicht, Kosten, Verträge, Historie, Sicherung, Rechte und Design) beschreiben das aktuelle Panel mit den Tabs Übersicht, Verträge, Kosten, Vorschau, Historie und Einstellungen (die Sicherung ist ein Bereich der Einstellungen). Alle Screenshots (README, Wiki, dunkel und hell, deutsch und englisch, Handy und Desktop, Dialoge) sind neu und stammen vom aktuellen Panel. Neu: das Skript `tests/frontend/screenshots-glow.mjs`, die Vorschauseite `tests/frontend/glow-preview.html` und `tests/frontend/shrink-png.py`.

### Fixed

- **Historie: die Zahlungen einer früheren Laufzeit erschienen nicht (#169).** Öffnest Du in der Historie eine frühere Laufzeit eines Vertrags (der Stift) und sie hat noch keine Abschläge je Zahlung, stand im Abschnitt „Abschläge je Zahlung“ der Hinweis „Trage Beginn und Ende der Laufzeit ein, um die Zahlungen zu sehen“, obwohl beide Daten gefüllt waren. Die Liste erschien erst, nachdem Du ein Datum geändert hattest. Jetzt zeigt sie ihre Zahlungen sofort. Laufzeiten, die schon Beträge haben, und die gespeicherten Beträge bleiben unverändert: Es wird nichts gespeichert, solange Du keinen Betrag eingibst.
- **Glow-Einstellungen: kein falscher Zustand nach einem fehlgeschlagenen Lesen.** Lässt sich der Zustand von Dashboard-Karte und Seitenleisten-Name nicht lesen (zum Beispiel bei abgerissener Verbindung), zeigen die Einstellungen den Fehler mit einem Knopf *Erneut versuchen* und lassen Schalter und Namensfeld gesperrt. Vorher erschienen „Aus“ und ein leerer Name, und ein Speichern konnte den gespeicherten Namen überschreiben.
- **Karte umschalten und Seitenleisten-Eintrag umbenennen im gleichen Moment überschreiben sich nicht mehr.** Änderungen an den Einstellungen werden jetzt nacheinander abgearbeitet.
- **Lässt sich der neue Seitenleisten-Name nicht anmelden, bleibt der Eintrag.** Bisher fehlte der Eintrag Tariffy Glow bis zum nächsten Neustart von Home Assistant; jetzt fällt er auf den Standardnamen „Tariffy Glow“ zurück und schreibt eine Warnung ins Protokoll.
- **Das Tariffy-Logo ist in HACS wieder lesbar.** HACS ignoriert die Hell/Dunkel-Umschaltung der README, deshalb verschwand die dunkle Schrift des Logos auf dunklem Hintergrund. Die README nutzt jetzt ein Logo (blauviolette Schrift), das auf beiden lesbar ist. Die Markenbilder der Integration bleiben unverändert.

## [1.33.4] - 2026-12-10

> **Wichtig: Tariffy Glow wird das klassische Panel ablösen.** Tariffy Glow, das zweite Seitenleisten-Panel, das mit diesem Release kommt, ist die künftige Oberfläche von Tariffy und **wird das klassische Panel in einer späteren Version definitiv ablösen**. Das klassische Panel bleibt in dieser Version und läuft unverändert weiter, es wird Dir jetzt also nichts weggenommen. Das Ende des klassischen Panels wird vorher hier im Changelog angekündigt. Bitte probiere Tariffy Glow schon jetzt aus und melde, was Dir fehlt, als Issue.

Dieses Release fasst alles zusammen, was in den Betas `1.33.3-beta.1` bis `1.33.3-beta.9` und den Release Candidates `1.33.3-rc.1` bis `1.33.4-rc.5` getestet wurde. **Bestehende Verträge laufen weiter**: die neuen Felder und Optionen sind freiwillig und leer oder aus. Zahlen ändern sich nur dort, wo unter *Fixed* eine Korrektur beschrieben ist (zum Beispiel die Prognose in den ersten Tagen einer Laufzeit, die alte Laufzeit bei einem Wechsel, die Hochrechnung eines Vertrags ohne Ende, die Doppelzählung am Abbuchungstag).

### Added

- **Zweites Seitenleisten-Panel: Tariffy Glow (Community-Oberfläche von deepblue120).** Die Community-Karte ist eingebaut (v0.22.0) und als zusätzliches Panel neben dem klassischen registriert, eine getrennte Installation ist nicht nötig. Bestehende Installationen laufen weiter und bekommen einen zusätzlichen Eintrag in der Seitenleiste; das klassische Panel bleibt unverändert. Tariffy Glow bringt ein helles und ein dunkles Design, Sortieren und Gruppieren der Vertragsliste, einen Umschalter *Aktuell | Erweitert*, Gruppentabellen im Tab Kosten, den Preis je Einheit je Laufzeit und je Kalenderjahr in der Historie, die Historie von Hand pflegen, eine Prognose der Restlaufzeit, eine geplante Abschlagsänderung, den Rat für die nächste Laufzeit, Details zu Kredit, Wasser und PV und die Monatsrechnung bei Strom ohne Abschlag. Auf dem Handy öffnet ein Wisch nach rechts die Seitenleiste von Home Assistant. Ein täglicher Workflow schlägt Aktualisierungen der eingebauten Karte als Pull Request vor; es wird nichts automatisch veröffentlicht.
- **Saldo in den Folgevertrag mitnehmen (#141, Wunsch von tejay4haos).** Neues freiwilliges Feld **Guthaben / Nachzahlung der Vorlaufzeit übernehmen** im Dialog **Folgevertrag** (Strom und Gas, standardmäßig aus). Beim Wechsel legt Tariffy dann einen Einmalposten „Übertrag aus der Vorlaufzeit" mit dem Saldo der alten Laufzeit an, datiert auf den neuen Beginn. Er zählt im Saldo der neuen Laufzeit, nicht in den Gesamtkosten, und wird ausgeglichen, indem die Jahres- oder Endrechnung als Einmalposten erfasst wird. **Bestehende Verträge bleiben unverändert**: ohne Haken wird nichts mitgenommen.
- **Einmalposten: Häkchen „In die Prognose einrechnen" (#141, Wunsch von tejay4haos).** Im Dialog **Einmalposten hinzufügen** bzw. **bearbeiten** lässt sich ein Posten so kennzeichnen, dass er in der Prognose zum Vertragsende und in der Abschlag-Anpassung mitzählt, zum Beispiel ein von Hand gebuchtes, aus einem früheren Vertrag mitgenommenes Guthaben. Wie der automatische Übertrag zählt er nicht in die Gesamtkosten. Ohne Häkchen ändert sich nichts: Alle vorhandenen Posten bleiben wie sie sind.
- **Verträge gruppieren und ihre Kosten gemeinsam sehen (#147, Wunsch von torstenettl82-afk).** Neues freiwilliges Feld **Gruppe** im Vertragsformular (ein freier Name). Verträge mit demselben Gruppennamen werden im Tab **Kosten** des Panels in einer eigenen Tabelle zusammengerechnet (Kosten bisher, Saldo heute, Prognose, Abschlag, mit Summe), zum Beispiel die Teile einer Wasserrechnung. Die Verträge bleiben eigenständig, die Gesamtsumme zählt sie einmal. Die Gruppe bleibt beim Wechsel zum Folgevertrag erhalten. **Bestehende Verträge bleiben unverändert**: ohne Gruppe erscheint nichts.
- **Wiki: Beispiel für Zisternenwasser** (nur Schmutzwasser) auf der Seite Vertrag Wasser.
- **Preisentwicklung bei Verbrauchsverträgen (#149, Wunsch von torstenettl82-afk).** Im Tab Historie zeigt jeder Vertrag mit Zähler (Strom, Strom HT/NT, Gas, Wasser) jetzt den **Preis je Einheit** jeder Laufzeit, mit der laufenden Laufzeit als oberster Zeile, und einen Umschalter **Je Laufzeit | Je Kalenderjahr**. Die Jahresansicht verteilt eine Laufzeit über den Jahreswechsel anteilig nach Tagen (wie die Kostenaufteilung) und zeigt den nach Verbrauch gewichteten Durchschnittspreis, den Verbrauch und die Kosten. Für Laufzeiten, die ab jetzt in die Historie kommen, speichert Tariffy zusätzlich den **Abwasserpreis** (Wasser) und den **Niedertarif-Preis** (HT/NT); ältere Laufzeiten lassen diese Werte leer. Es ist nur eine Ansicht: Bestehende Daten und Sensoren bleiben unverändert.
- **Prognose aus der Zähler-Historie für Strom und Gas (#155, Wunsch von Uhl23haos).** Neues freiwilliges Feld **Prognose-Methode** im Vertragsformular (auch beim Bearbeiten; es bleibt beim Wechsel zum Folgevertrag erhalten). **Linear** ist die Voreinstellung und rechnet wie bisher. **Aus der Zähler-Historie des Vorjahres** nimmt den Rest der Laufzeit aus demselben Zeitraum des Vorjahres, angepasst daran, wie viel Du jetzt gegenüber damals verbrauchst (am Anfang einer Laufzeit gedämpft, wenn erst wenig vom Jahr bekannt ist). Kosten-Prognose, Saldo zum Vertragsende und die Abschlag-Anpassung nutzen diesen Wert. Sie braucht die Langzeitstatistik des Verbrauchssensors für das Vorjahr und fällt sonst von selbst auf linear zurück. **Ohne die Option ändert sich nichts**, bei bestehenden wie bei neuen Verträgen. Der Sensor „Guthaben/Nachzahlung zum Vertragsende“ zeigt die Attribute `prognose_methode_verwendet`, `prognose_linear` und `prognose_historie` nur, wenn die Option gewählt ist. Noch nicht für Wasser und für Strom mit Hoch-/Niedertarif; mit PV-Autarkie gilt die PV-Autarkie. Siehe die Wiki-Seite Abschläge und Kosten.
- **Prognose aus der Zähler-Historie jetzt auch für Strom mit Hoch-/Niedertarif und für Wasser (#155).** Das Feld **Prognose-Methode** erscheint im Vertragsformular nun auch bei diesen beiden Sparten. Bei Hoch-/Niedertarif wird jedes Register für sich prognostiziert, der Mischpreis folgt dem prognostizierten Verhältnis von Hoch- zu Niedertarif. Bei Wasser werden Hauptzähler und jeder Außenzähler aus ihrer eigenen Vorjahres-Historie prognostiziert (Liter-Zähler werden umgerechnet); ein Außenzähler ohne Statistik wird linear hochgerechnet. Fehlt Statistik, bleibt es immer bei der linearen Prognose. **Ohne die Option ändert sich nichts**, weder bei bestehenden noch bei neuen Verträgen. Siehe Wiki-Seite Abschläge und Kosten.
- **Weitere Prognose-Methoden (#155).** Das Feld **Prognose-Methode** hat drei neue Auswahlmöglichkeiten: **Mittel der letzten zwei Jahre** und **Mittel der letzten drei Jahre** der Zähler-Historie (nur Jahre mit vollständiger Statistik, ein einzelnes Ausreißerjahr wird geglättet) und **Jahresverbrauch mit Monatsprofil** für Verträge ohne Statistik: Dein **Jahresverbrauch** wird nach einem Standardprofil (Haushaltsstrom, Heizgas, Wasser ohne Garten) oder nach Deinen eigenen zwölf Werten im neuen Feld **Eigene Monatsanteile (%)** auf die zwölf Monate verteilt. Das neue Attribut `prognose_profil` und die Zahl der Jahre in `prognose_historie.jahre` zeigen, was verwendet wurde. Fehlen Daten, bleibt es immer bei linear. **Ohne die Option ändert sich nichts**, weder bei bestehenden noch bei neuen Verträgen. Siehe Wiki-Seite Abschläge und Kosten.
- **Prognose nach Monaten, Preisänderung innerhalb der Laufzeit, Anzeige im Panel (#155).** Mit einer gewählten Prognose-Methode bekommt der Sensor „Guthaben/Nachzahlung zum Vertragsende“ die Attribute `prognose_monate` (erwarteter Verbrauch und Arbeitskosten je Monat der Restlaufzeit), `prognose_verteilung` und bei einer Preisänderung `prognose_preiswechsel`. Neue freiwillige Felder **Preisänderung während der Laufzeit: ab** und **Neuer Arbeitspreis** (Strom und Gas mit einem Preis): Die Prognose wird an diesem Tag geteilt, die Kosten zum Vertragsende rechnen mit dem Durchschnittspreis. Das Panel zeigt Methode, Verteilung, Preisänderung und die Monate in den Vertragsdetails (Tab Verträge). Neue Wiki-Seite „Prognose“ mit Beispielen und allen Rückfall-Regeln. **Ohne gewählte Methode und ohne Preisänderung ändert sich nichts**, die Panel-Daten bestehender Verträge bleiben genau wie bisher.
- **Preiserhöhung vorab eintragen.** In den Details eines Vertrags mit Abschlägen gibt es im Block *Gezahlte Abschläge* den neuen Knopf **Änderung planen**: Trage den Tag in der Zukunft und den neuen Betrag je Zahlung ein (zum Beispiel eine für den 12. Januar angekündigte Preiserhöhung bei einem Streaming-Abo). Bis zu diesem Tag ändert sich nichts. Am Stichtag übernimmt Tariffy den neuen Betrag von selbst, rechnet die Zahlungen davor mit dem alten und ab dem Stichtag mit dem neuen Betrag und entfernt den Plan. Den Plan kannst Du jederzeit ändern oder entfernen. Er ist kein Folgevertrag. Bestehende Verträge und ihre Zahlen bleiben genau so, wie sie sind, solange Du keinen Plan einträgst.

### Changed

- **Panel: Das Benachrichtigungs-Ziel ist ein richtiges Dropdown.** Im Vertragsformular war das Feld **Benachrichtigungs-Ziel (notify-Dienst)** ein Textfeld, das die Dienste erst als Vorschlag zeigte, wenn man es leerte. Jetzt ist es ein Dropdown mit allen notify-Diensten von Home Assistant, „- keine Auswahl -" und „Anderer Wert (eintippen) ...", das ein Textfeld für einen nicht aufgeführten Dienst einblendet. Gespeicherte Werte und die Art, wie sie gesendet werden, bleiben gleich.
- **Ein Release entsteht erst, wenn seine Prüfungen bestanden sind.** Der Release-Workflow wartet jetzt, bis die Validierung des Commits (HACS-Action, Hassfest, Tests, ruff, Tests der Release-Skripte) bestanden ist. Vorher konnte das Release angelegt werden, während die Prüfungen noch liefen. Das verlangt auch die HACS-Checkliste. Ein von Hand gesetzter Tag wird nicht aufgehalten.
- **Mindestversion von Home Assistant in `hacs.json` ist 2026.6.0.** README und Wiki sagen seit Langem „Home Assistant 2026.6 oder neuer", `hacs.json` sagte 2025.8.0. Jetzt steht überall 2026.6. HACS bietet Installationen mit älterem Home Assistant keine neuen Versionen mehr an, installierte Versionen laufen weiter.
- Der Validierungs-Workflow läuft mit reinen Leserechten für das Repository.
- **Einmalposten: klarere Summenzeile (#141, Hinweis von tejay4haos).** Die Zeile unter den Posten hieß „Saldo“. Sie ist die Summe aller Posten über alle Laufzeiten ohne den automatischen Übertrag und stimmte deshalb nicht mit dem Saldo des laufenden Vertrags überein. Sie heißt jetzt **Summe über alle Laufzeiten**. Ein Posten mit Datum vor dem Beginn der laufenden Laufzeit trägt den Zusatz **frühere Laufzeit** (er zählt nur in den Kosten über alle Laufzeiten, nicht im Saldo des laufenden Vertrags). Es ändern sich nur Beschriftungen, keine Berechnung.
- **Verbrauch „Letzte Laufzeit“ zeigt den Zeitraum.** Im Block Verbrauch nennt die Zeile jetzt die zugehörige Laufzeit, zum Beispiel „Letzte Laufzeit (01.10.–30.11.2026)“, aus der letzten Laufzeit der Historie. Wert und empfohlener Abschlag bleiben unverändert.
- **Wiki: warum die beiden empfohlenen Abschläge sich unterscheiden können.** Die Seite Abschläge und Kosten erklärt jetzt, dass „Abschlag (Empfohlen)“ auf der eingefrorenen letzten Laufzeit beruht und „Abschlag (Anpassung empfohlen)“ auf der linearen Hochrechnung der laufenden Laufzeit.

### Fixed

- **Die alte Laufzeit endet am Tag vor dem Wechsel (#140).** Beim Wechsel auf einen Folgevertrag kam die alte Laufzeit mit dem eingetragenen Vertragsende in die Historie, zum Beispiel dem 31.12., auch wenn der Folgevertrag schon am 1.12. begann, sodass sich die Laufzeiten überlappten. Jetzt endet die alte Laufzeit am Tag vor dem Wechsel. Ein Vertrag ohne Ende endet wie bisher am Wechseltag.
- **Ein mitgenommener Saldo zählt in der Prognose (#141).** Der Übertrag (Feld „Guthaben / Nachzahlung der Vorlaufzeit übernehmen") geht jetzt auch in die Prognose zum Vertragsende und die empfohlene Abschlag-Anpassung ein, nicht nur in den Saldo bisher. Andere Einmalposten (Bonus, Rechnung) bleiben wie bisher aus der Prognose. Verträge ohne Übertrag bleiben unverändert.
- **Die Prognose in den ersten Tagen einer Laufzeit (#141).** Die Hochrechnung des Verbrauchs (und damit die Prognose zum Vertragsende, die Nachzahlung und der empfohlene Abschlag) teilte den Verbrauch bisher, der bis jetzt reicht, nur durch ganze vergangene Tage. In den ersten Tagen einer Laufzeit überschätzte das die Prognose bis zum Doppelten und ließ sie im Lauf des Tages ansteigen und um Mitternacht wieder fallen (ein Vertrag zeigte morgens 731 € Nachzahlung und abends 1.053 €). In den **ersten 14 Tagen** einer Laufzeit zählt jetzt der laufende Tag anteilig mit. Danach wird alles genau wie bisher gerechnet, die Zahlen laufender Verträge ändern sich also nicht.
- **Vertrag ohne Ende, älter als ein Jahr: die Hochrechnung zeigte weniger als der Verbrauch bisher (#141).** Ohne Vertragsende hat Tariffy immer aus dem Mittel seit Vertragsbeginn auf 365 Tage hochgerechnet. Ein Vertrag, der seit 14 Monaten läuft, zeigte so zum Beispiel 5.400 kWh bisher, aber 4.500 kWh hochgerechnet. Jetzt zählt der echte Verbrauch der letzten 365 Tage (bis gestern, aus der Langzeitstatistik). Ohne Statistik, mit PV-Autarkie und bei Verträgen mit Ende oder unter einem Jahr ändert sich nichts. Kostenprognose und Saldo rechnen mit dem neuen Wert.
- **Folgevertrag, der am Tag einer Abbuchung beginnt: diese Zahlung wurde doppelt gezählt.** Bei einem monatlichen Pauschalvertrag (zum Beispiel ein Streaming-Abo, das am 12. abgebucht wird), dessen Folgevertrag am 12. beginnt, stand die Abbuchung dieses Tages in der alten Laufzeit und noch einmal als erste Zahlung der neuen. Die alte Laufzeit zählt jetzt nur bis zum Tag vor dem Beginn des Folgevertrags. Abbuchungen an früheren Tagen, Verträge ohne Folgevertrag und alle anderen Verträge bleiben genau so, wie sie sind.
- **`prognose_linear` war leer, wenn die gewählte Prognose-Methode auf linear zurückfiel (#155).** Bei gewählter Methode, aber ohne brauchbare Statistik (Zählerhistorie zu kurz oder nur grobe Werte), zeigte der Prognose-Sensor `prognose_linear` leer, obwohl es laut Beschreibung immer den linearen Wert enthält. Jetzt steht dort bei gewählter Methode immer die lineare Prognose, damit sich die Methoden immer vergleichen lassen. Verträge ohne gewählte Methode (Standard) bleiben unverändert; sie haben diese Attribute nicht.
- **Wasservertrag ohne Ende im ersten Jahr: „Abschlag auf die Hälfte senken“ (#141).** Wenige Wochen vor dem Ende des ersten Jahres fiel das ganze erwartete Guthaben auf einen Monat, und das bisherige Panel empfahl einen viel zu niedrigen Abschlag. Weil ein solcher Vertrag keine Resttage hat, nutzte das Panel den Betrag für die nächste Laufzeit nicht, den Tariffy schon berechnet. Jetzt steht dort, dass das Vertragsjahr fast um ist, und was für das nächste Jahr passt. Verträge mit Ende bleiben unverändert.
- **Vertrag ohne Ende, älter als ein Jahr: klarere Beschriftung.** Der Wert, der „Hochgerechnet auf die Laufzeit“ hieß, ist der Verbrauch der letzten 365 Tage. Das Panel nennt ihn jetzt **Letzte 365 Tage** (in der Liste „letzte 365 Tage“). Andere Verträge bleiben unverändert.
- **Vertrag ohne Ende, älter als ein Jahr: keine Abschlagsempfehlung mehr (#141).** Nach dem ersten Jahr hat ein solcher Vertrag keine Restlaufzeit, auf die sich der Unterschied verteilen ließe, deshalb verschwand die Empfehlung („Abschlag-Anpassung (empfohlen)“). Jetzt empfiehlt Tariffy den Abschlag, der zu den Kosten eines Jahres passt (Verbrauch der letzten 365 Tage zu den aktuellen Preisen plus zwölf Monate Grundpreis, geteilt durch 12), im Panel und am Sensor. Verträge mit Ende und Verträge im ersten Jahr bleiben unverändert. Wer die Abschlagswarnung eingeschaltet hat, kann diesen Betrag jetzt in der Meldung lesen.
- **Die Historie kennzeichnet einen Saldo, der in die nächste Laufzeit übertragen wurde (#141).** Wer den Saldo einer Laufzeit in die nächste übernommen hat, sieht ihn in der abgeschlossenen Laufzeit weiter und im laufenden Vertrag noch einmal als Teil des Saldos. Die Zeile der abgeschlossenen Laufzeit trägt jetzt den Hinweis „→ in die nächste Laufzeit übertragen“, damit der Betrag nicht als doppelt gezählt gelesen wird. Nur Anzeige: Es wird nichts anders gespeichert oder berechnet.
- **Gasvertrag ohne Zähler-Sensor: Die Historie zeigt die gewählte Einheit (#169).** Der Verbrauch einer Laufzeit stand immer in m³, auch wenn Du in den Gas-Einstellungen kWh gewählt hattest. Ohne Sensor nennt das Panel jetzt die Einheit aus den Einstellungen; mit Sensor bleibt es bei der Einheit des Sensors.
- **Streaming: Einmalposten lassen sich eintragen (#168).** Der Block „Einmalposten“ war bei einem Streaming-Vertrag ohne Posten ausgeblendet, deshalb ließ sich Cashback nicht erfassen. Er wird jetzt gezeigt, eine Gutschrift zählt als positiver Betrag.

## [1.33.2] - 2026-11-30

Diese Version fasst alles zusammen, was in den Betas `1.33.2-beta.1` bis `1.33.2-beta.4` getestet wurde. **Bestehende Verträge funktionieren ohne Änderung weiter**: Die neuen Felder und der neue Schalter sind freiwillig und standardmäßig leer bzw. aus. Der einzige automatische Unterschied: Der Arbeitspreis eines dynamischen Tarifs mit Verbrauchssensor wird jetzt nach Verbrauch gewichtet und kann sich leicht ändern (siehe unten).

### Added

- **Strom ohne Abschlag: Monatsrechnung (#130, Vorschlag von PXLJAKE).** Neuer Schalter **Kein Abschlag (monatliche Abrechnung nach Verbrauch)** bei Stromverträgen (ein Zähler), für Anbieter wie Tibber, Rabot oder Octopus, die jeden Monat genau den Verbrauch abbuchen. Bisher zeigte ein Abschlag von 0 die gesamten Kosten als wachsende „Nachzahlung“. Mit dem Schalter werden die Sensoren **Abschlag**, **Abschlag (Vertragslaufzeit)**, **Guthaben/Nachzahlung**, **Abschlag (empfohlen)** und **Abschlag-Anpassung** nicht angelegt, dafür zwei neue: **Kosten (Dieser Monat)** und **Monatsrechnung (Prognose)** (brauchen einen Verbrauchssensor). Der Preis des Monats kommt aus der Kosten-Statistik des Anbieters, wenn eingetragen, sonst aus dem nach Verbrauch gewichteten Preis dieses Monats, sonst aus dem Arbeitspreis. Das Panel zeigt statt des Saldos die Monatsrechnung und blendet die gezahlten Abschläge aus. Der Schalter geht mit zum Folgevertrag (Haken **Kein Abschlag neu**, steht auf dem aktuellen Wert), die abgelaufene Laufzeit kommt ohne Abschlag und Saldo in die Historie, und die Sicherung nimmt ihn mit. **Bestehende Verträge ändern sich nicht**: Der Schalter ist standardmäßig aus, und ohne ihn wird alles genau wie bisher berechnet und angelegt. Bei einem **bestehenden** Vertrag eingeschaltet, werden die alten Abschlag-Sensoren nicht automatisch gelöscht (ihr Verlauf bleibt); sie erscheinen als „nicht mehr bereitgestellt“ und lassen sich unter Einstellungen → Entitäten von Hand entfernen, beim Ausschalten kommen sie wieder. Ist der Monatsverbrauch größer als der Verbrauch seit Vertragsbeginn (fehlender Zählerstand in der Statistik, siehe #126), zeigen beide Monats-Sensoren „unbekannt“.
- **Strom: Arbeitspreis aus der Kosten-Statistik des Anbieters (#130, Vorschlag von PXLJAKE).** Neues optionales Feld **Kosten-Statistik des Anbieters** bei Stromverträgen (ein Zähler), auch für den Folgevertrag. Manche Integrationen speichern, was jede Stunde wirklich gekostet hat, zum Beispiel die offizielle Tibber-Integration (`tibber:energy_totalcost_…`). Mit Verbrauchssensor nimmt Tariffy dann den Arbeitspreis daraus: Summe der Kosten ÷ Summe der kWh deines eigenen Zählers, über die Stunden, die der Anbieter schon geliefert hat. Das deckt Viertelstundenpreise ab und klappt auch, wenn der Preissensor gerade ausfällt; ein Preissensor ist nicht nötig und es kommt kein Aufschlag dazu. Die Tibber-Statistik enthält auch die festen Gebühren, der Grundpreis ist dann 0. Der Sensor **Arbeitspreis** bekommt das Attribut `arbeitspreis_abrechnung`. Steht für weniger als 80 % der Kosten-Stunden ein Verbrauch in der Statistik, bleibt der Preissensor oder der eingetragene Preis. **Bestehende Verträge ändern sich nicht**: Das Feld ist standardmäßig leer, und ohne es rechnet alles genau wie bisher.
- **Kündigungsfrist in Tagen (#133).** Im Vertragsformular kannst Du die Kündigungsfrist zusätzlich zu den Monaten in Tagen eintragen (zum Beispiel 14 Tage zum Monatsende). Monate und Tage werden zusammengezählt. „Kündigen bis", das Erinnerungsdatum und das Panel nutzen beides. Verträge mit einer Frist in Monaten bleiben unverändert.
- **Eigener Titel und Text der Kündigungs-Erinnerung.** Zwei freiwillige Felder ersetzen Titel und Text der Meldung (Dauerbenachrichtigung und Push). Die Platzhalter `[vertrag]`, `[ende]` und `[kuendigung_bis]` werden ersetzt. Leer = die Standardmeldung wie bisher.
- **Uhrzeit der Kündigungs-Erinnerung.** Eine freiwillige Uhrzeit: Am fälligen Tag kommt die Meldung erst ab dieser Zeit (zum Beispiel 09:00). Leer = bei der ersten Aktualisierung des Tages wie bisher. Der Sensor „Kündigungs-Erinnerung" bekommt die Attribute `kuendigungsfrist_tage` und `uhrzeit`.

### Changed

- **Dynamischer Tarif: nach Verbrauch gewichteter Arbeitspreis (#130, Vorschlag von PXLJAKE).** Mit Preissensor (Tibber, aWATTar, ...) **und** Verbrauchssensor ist der Arbeitspreis jetzt der Durchschnitt der Stundenpreise, **gewichtet mit deinem Verbrauch** (jede Stunde zählt so viel, wie du in ihr verbraucht hast), wie bei der Rechnung eines dynamischen Tarifs. Kosten bisher, Prognose und empfohlener Abschlag nutzen diesen genaueren Preis. Ohne Verbrauchsdaten (und beim Zweizählertarif HT/NT) ändert sich nichts: Es gilt der einfache Mittelwert. Der Sensor **Arbeitspreis** bekommt die Attribute `arbeitspreis_mittelwert` und `arbeitspreis_gewichtet` zum Vergleich. **Hinweis:** Bei bestehenden dynamischen Tarifen mit Verbrauchssensor können sich der Arbeitspreis und die daraus abgeleiteten Werte leicht ändern.
- **Dynamischer Tarif: Preissensoren ohne Mittelwert.** Viele Preissensoren haben keinen Mittelwert in den Statistiken (zum Beispiel `state_class: total` oder keine). Bisher blieb Tariffy dann still beim festen Arbeitspreis, jetzt nimmt es stattdessen den Stundenwert.

## [1.33.1] - 2026-11-28

Diese Version fasst alles zusammen, was in der Beta `1.33.1-beta.1` getestet wurde. **Bestehende Verträge funktionieren ohne jede Änderung weiter**; die Sensorwerte und die Rechnung sind dieselben.

### Changed

- **Empfohlener Abschlag nach einem Vertragswechsel (#126).** Hast du den Verbrauch der vorherigen Laufzeit im Tab Historie selbst eingetragen, nutzt "Abschlag (Empfohlen)" jetzt diesen Wert und die tatsächliche Dauer dieser Laufzeit. Bisher zählte nur der beim Wechsel automatisch eingefrorene Verbrauch; reichten die Zählerstatistiken nicht bis zum Vertragsbeginn zurück, konnte das der ganze Zählerstand sein (z. B. 5101 m³ statt 11 m³) und die Empfehlung war viel zu hoch. Ohne eigenen Wert ändert sich nichts.
- **„Abschlag anpassen“ wenige Wochen vor dem Vertragsende.** Bei weniger als **2 Monaten** Restlaufzeit fiele die ganze erwartete Nachzahlung (oder das Guthaben) auf einen einzigen Monat, das Panel empfahl deshalb unsinnige Monatsbeträge (zum Beispiel 381 € statt 43,50 €; gemeldet im Forum). Jetzt steht dort **„Nur noch 33 Tage: Die Nachzahlung von etwa 367 € kommt mit der Schlussrechnung. Für die nächste Laufzeit passen etwa 74 € pro Monat.“** Die Spalte „Empfohlen“ im Tab Kosten, der rote Hinweis auf der Karte und die Benachrichtigung der Abschlag-Warnung folgen demselben Gedanken. Der **Wert des Sensors** „Abschlag (Anpassung empfohlen)“ ändert sich nicht (Automationen funktionieren weiter); er bekommt die Attribute `kurz_vor_ende` und `abschlag_naechste_laufzeit`.
- **Wasservertrag mit Außenzähler: die Preiszeilen.** „Wasserpreis inkl. Abwasser“ zeigte den gewichteten Preis des Hauptzählers (zum Beispiel 4,74 €/m³) und sah wie ein falscher Preis aus. Jetzt steht dort der **volle Preis** (Frischwasser plus Abwasser); der gewichtete Preis, mit dem die Kosten gerechnet werden, hat eine eigene Zeile, **„Mischpreis (mit Gartenwasser)“**.
- **Außenzähler (Garten, Pool): das Preisfeld ist vorbelegt** mit dem Frischwasserpreis des Vertrags und sagt „ohne Abwasser“ (gemeldet im Forum: Dort war der Abwasserpreis eingetragen, dadurch wurde das Gartenwasser viel zu teuer). Ändere ihn, wenn dieses Wasser etwas anderes kostet; unverändert folgt der Zähler weiter dem Preis des Vertrags. Bestehende Außenzähler ändern sich nicht.

## [1.33.0] - 2026-11-25

Diese Version fasst alles zusammen, was in den Betas `1.33.0-beta.1` und `1.33.0-beta.2` getestet wurde. **Bestehende Verträge funktionieren ohne jede Änderung weiter.**

### Added

- **Neue Sparte „Hauskosten“** (gewünscht in #121) für die laufenden Kosten rund ums Haus ohne Zähler: Abfallgebühren, Straßenreinigung, Niederschlagswasser (Regenwassergebühr), Grundsteuer, Schornsteinfeger, Winterdienst und Ähnliches. Sie ist ein normaler **Pauschalvertrag** (Zahlweise, Betrag pro Zahlung, Beginn, Ende, Erinnerung, Einmalposten, Verlängern, Folgevertrag planen) mit einer zusätzlichen, freiwilligen **Art**: aus einer Liste wählen (Abfallgebühren, Straßenreinigung, Niederschlagswasser, Grundsteuer, Schornsteinfeger, Winterdienst, Hausmeister / Gebäudeservice) **oder frei eintippen**. Hauskosten **zählen in den Summen mit** (Abschläge pro Monat, Kosten bisher, Kostenaufteilung, Jahressummen) und haben im Panel eine eigene Gruppe **Hauskosten**; das Panel spricht dort von „Betrag“ statt „Abschlag“. Andere Verträge ändern sich nicht.

### Changed

- **Ein ausgefallener Abschlag kann als 0 € eingetragen werden.** Im Dialog **Abschläge bearbeiten** (und bei einer früheren Laufzeit im Tab Historie) darf eine Zahlung **0** sein, zum Beispiel wenn der Versorger den Abschlag eines Monats nicht abgebucht hat: Die Zahlung zählt dann bei „Gezahlt bisher“, beim Saldo und bei der Prognose als nichts gezahlt. Trage für den folgenden Monat wieder den normalen Betrag ein, denn eine Änderung gilt auch für die folgenden Zahlungen mit demselben Betrag. Die **letzte** Zahlung ist der aktuelle Abschlag, der weiterläuft, und muss weiterhin über null liegen; der Dialog sagt das. Negative Beträge werden weiterhin abgelehnt.
- **Neues Markenzeichen.** Tariffy hat ein neues Icon (ein Vertrag mit einer Euro-Münze auf blau-violettem Verlauf) und ein Logo mit dem Namen, auch für das dunkle Design. Home Assistant zeigt sie in der Liste der Integrationen, HACS in seiner Liste. Es ändern sich nur Bilder, sonst ist nichts betroffen.

## [1.32.0] - 2026-11-19

Diese Version fasst alles zusammen, was in den Betas `1.32.0-beta.1` bis `1.32.0-beta.9` und den Release Candidates `1.32.0-rc.1` bis `1.32.0-rc.3` getestet wurde. **Bestehende Verträge funktionieren ohne jede Änderung weiter.** Alle neuen Funktionen sind freiwillig oder ergänzen nur.

### Added

- **Neue Sparte „Leasing“** (gewünscht in #90) für einen Auto-Leasingvertrag. Die Rate läuft wie ein normaler **Pauschalvertrag**; dazu behält Tariffy die **Kilometer** im Blick: ein **Kilometerzähler-Sensor** (Meilen werden umgerechnet) oder der von Hand eingetragene Stand, der Stand bei Beginn, die **erlaubten Kilometer pro Jahr** und/oder über die ganze Laufzeit, eine **Toleranz nach oben und unten** und ein **Preis je Mehrkilometer / eine Gutschrift je nicht gefahrenem Kilometer**. Tariffy zeigt die gefahrenen Kilometer, das Soll bis heute, den Rest, deinen Schnitt je Tag und die **Hochrechnung zum Rückgabedatum** mit der **erwarteten Nachzahlung oder Gutschrift**. Drei weitere Sensoren (**Gefahrene Kilometer**, **Hochgerechnete Kilometer bei Rückgabe**, **Erwartete Mehr-/Minderkilometerkosten**); die Kilometerkosten sind eine Schätzung und nicht in den Summen. Leasingverträge stehen in der Gruppe **„Kredite / Finanzierungen“** der Übersicht und der Liste und zählen wie jeder Pauschalvertrag in den Summen.
- **Eigenes Symbol für jeden Vertrag** (gewünscht in #93). Freiwilliges Feld **Symbol** (zum Beispiel `mdi:car`) im Vertragsformular; es gilt im Panel und für die Sensoren des Vertrags. Leer = das Symbol der Sparte.
- **Helles Design.** Das Panel folgt dem Design von Home Assistant (hell, dunkel oder automatisch, ohne eigene Einstellung); das dunkle Design ist unverändert.
- **Kundennummer, Zählernummer(n) und MaLo-ID in den Vertragsdetails** des Panels, nur für Administratoren, jeweils mit einem Symbol zum Kopieren.
- **Gesamtverbrauch und „durch PV gedeckt“** (gewünscht in #86): Mit PV-Autarkie und einem Gesamtverbrauchs-Sensor zeigt der Block **Verbrauch** Gesamtverbrauch, den von der PV gedeckten Anteil und den Netzbezug (abgerechnet), bisher und hochgerechnet. Auch als Attribute des Sensors „Rückerstattung/Nachzahlung (Vertragsende)“.
- **Gezahlte Abschläge: korrigieren, was wirklich abgebucht wurde.** Im Tab **Verträge** hat der Dialog **Abschläge bearbeiten** ein Feld je Zahlung der Laufzeit (monatlich eins je Monat, vierteljährlich vier im Jahr, halbjährlich zwei, jährlich eins); noch nicht fällige Zahlungen bleiben gesperrt. **Bisher gezahlt**, der Saldo, die Prognose zum Vertragsende und der empfohlene Abschlag nutzen die Beträge, die wirklich galten. Ohne Einträge ändert sich nichts.
- **Frühere Laufzeiten: Abschläge je Zahlung.** Der Dialog für eine frühere Laufzeit (Tab **Historie**) hat einen freiwilligen Abschnitt mit einem Feld für jede Zahlung der Laufzeit; **Gezahlt** und der Saldo werden daraus berechnet.
- **Vertrag ohne Vertragsende verlängern** (gewünscht in #103): Das Symbol **Vertrag verlängern** gibt es auch bei Pauschalverträgen ohne Vertragsende; das Ende im Dialog ist freiwillig.

### Changed

- **Pauschalverträge: ein Betrag reicht.** Das Kostenformular hat das zweite Feld **Grundpreis (€/Monat)** nicht mehr; es bleibt nur bei Verträgen, die schon einen haben. Bestehende Verträge behalten ihre Werte.
- **Folgevertrag planen (Sparte Streaming): ein kürzeres Formular** mit Beginn (vorgeschlagen als Tag nach dem aktuellen Ende), Tarifname, Zahlweise, Betrag je Zahlung und Ende. Streaming-Verträge sagen **Preis** statt „Abschlag“, haben keinen leeren Block „Einmalposten“ und keine doppelte Zeile „Abschlag / Jahr“. Alle anderen Sparten behalten ihr Formular.
- Das Panel ist in mehrere Dateien aufgeteilt (intern); lade nach dem Update die Browserseite einmal neu (Strg+F5).

### Fixed

- **Das Panel blieb leer, nachdem ein Vertrag angelegt oder geändert wurde** (gemeldet in #102): Ein Vertrag, der gerade eingerichtet wird, gehört jetzt zur Liste, die das Panel bekommt.
- **Das Panel blieb beim Öffnen schwarz**, bis ein anderes Dashboard und wieder zurück geöffnet wurde: Das Panel definiert sich jetzt sofort, übernimmt früher gesetzte Werte und zeichnet sich, sobald seine Teile da sind; lässt sich ein Teil nicht laden, erscheint eine Fehlermeldung.
- **Ein Pauschalvertrag mit jährlicher, halbjährlicher oder vierteljährlicher Zahlung fiel bei einem automatischen Wechsel auf monatlich zurück.** Die Zahlweise wird jetzt in die neue Laufzeit übernommen.

## [1.31.0] - 2026-11-17

Diese Version fasst alles zusammen, was in den Betas `1.31.0-beta.1` und `1.31.0-beta.2` getestet wurde. **Bestehende Verträge funktionieren ohne jede Änderung weiter.** Die neue Option ist standardmäßig aus.

### Added

- **PV-Autarkie in der Prognose der Endkosten** (gewünscht in #86) für Stromverträge (auch Zweizählertarif). Freiwillig und **standardmäßig aus: ohne sie ändert sich nichts**. Im Vertragsformular schaltest du sie ein und gibst die Quelle der Autarkie an, in dieser Reihenfolge: **(1) den Gesamtverbrauch des Hauses** als Sensor (beim Zweizählertarif freiwillig einen zweiten für die Niedertarif-Zeit; die genaueste Quelle, sie funktioniert mit Batterie), **(2) einen Autarkie-Sensor in %** (Monatsmittelwert des Vorjahres, zum Beispiel Fronius; ein Momentanwert, der einige Prozent vom Energie-Dashboard abweichen kann) oder **(3) eigene Werte in %** (**zwölf Werte**, Januar bis Dezember; sie füllen auch Monate ohne Daten und reichen allein, zum Beispiel im ersten Jahr einer PV-Anlage. Ohne Sensor müssen sich die Werte zwischen den Monaten unterscheiden: Ein Wert für alle Monate ändert nichts, weil die Prognose jeden Monat mit dem gemessenen Zeitraum vergleicht; das Formular weist darauf hin). Für jeden Monat der **Restlaufzeit** nimmt Tariffy den **gleichen Monat des Vorjahres** und rechnet die Autarkie aus (bei (1) `1 − Netzbezug / Gesamtverbrauch`, auf 0 bis 100 % begrenzt). Weil der Verbrauchssensor des Vertrags den Netzbezug misst, wird der tägliche Netzbezug bisher **saisonal normalisiert** (Autarkie des Monats gegen die Autarkie im gemessenen Zeitraum). Der bisherige Verbrauch bleibt unverändert; die Prognose zum Vertragsende, der empfohlene Abschlag und der hochgerechnete Verbrauch folgen den restlichen Monaten. Der Zweizählertarif wird je Tarif gerechnet (mit einem Gesamtverbrauchs-Sensor über beide zusammen, als Näherung gekennzeichnet). Fehlen die Daten für einen Monat, bleibt es für diesen Monat bei der linearen Hochrechnung; ohne jede Historie ändert sich nichts.
- Der Sensor "Guthaben/Nachzahlung (Vertragsende)" bekommt die Attribute `autarkie_variante`, `autarkie_monatswerte`, `autarkie_bisher`, `autarkie_naeherung` und `prognose_ohne_autarkie` (nur wenn die Autarkie gilt); das Panel zeigt die Prognose ohne sie und die Autarkie bisher. `autarkie_variante` nennt die Quelle (`gesamtverbrauch`, `entitaet`, `manuell`). Keine neuen Sensoren. Ein Tarifwechsel behält die Einstellung. Nicht enthalten: ein Verbrauchssensor, der den Gesamtverbrauch statt des Netzbezugs misst.

## [1.30.0] - 2026-11-16

Dieses Release fasst alles zusammen, was in den Betas `1.30.0-beta.1` und `1.30.0-beta.2` getestet wurde. **Bestehende Verträge laufen ohne jede Änderung weiter.** Die neue Sparte ist freiwillig; neue Sensoren gibt es nur für Kredite.

### Added

- **Neue Sparte "Kredit / Finanzierung"** (gewünscht in #61) für Annuitätendarlehen, Ratenkredite und Autofinanzierungen. Ein Kredit läuft **getrennt von den Verträgen**: Er hat im Panel eine eigene Gruppe (Übersicht, Kosten, Verträge) und zählt nicht in die Summen der Verträge und nicht in die Kostenaufteilung. Im Formular trägst du die Kreditsumme, den **Sollzins** und/oder den **effektiven Jahreszins**, die Laufzeit in Monaten, die Zahlweise (monatlich bis jährlich) und freiwillig die **Rate** (leer = Tariffy rechnet die Annuität aus; eine Rate, die nicht zum Zins passt, wird gemeldet), eine **Schlussrate / einen Restwert** und das **Datum der ersten Rate** ein (leer = ein Zahlungsintervall nach dem Beginn, bei monatlicher Zahlung: Ende des ersten Monats).
- Tariffy rechnet den **Tilgungsplan**: die **Restschuld**, **Gezahlt bisher** (Zinsen und Tilgung), die **Restsumme** bis zum Ende, Zinsen bisher und über die ganze Laufzeit, die gezahlten Raten, die nächste Rate mit der Aufteilung in Zins und Tilgung und den Fortschritt der Tilgung. Ein Kredit hat vier Sensoren (**Restschuld**, **Gezahlt bisher**, **Restsumme**, **Zinsen bisher**); andere Verträge bekommen keine.
- **Anschlussfinanzierung** mit dem vorhandenen Symbol "Vertrag verlängern": Die Restschuld wird als neue Summe vorgeschlagen, dazu neuer Zins und neue Laufzeit; die bisherige Laufzeit kommt in die Historie. Nicht enthalten: Sondertilgungen und ein wechselnder Zins innerhalb der Laufzeit.

### Changed

- **Der Block "Außenzähler" eines Wasservertrags** steht unter den anderen Blöcken, über die ganze Breite, mit den Zählern in mehreren Spalten nebeneinander (bis zu zehn passen). Die Aufteilung des Wassers (Gartenwasser, abwasserpflichtiger Verbrauch und die beiden Kosten) steht im Block "Verbrauch", neben "Bisher" und "Kosten bisher".

### Fixed

- **Außenzähler und Einmalposten ragten in den Vertragsdetails aus ihrer Spalte.** Eine lange Entity-ID eines Außenzählers schob die Werte aus dem Block heraus und über den Nachbarblock. Namen und Entity-IDs brechen jetzt um, auch eine lange Bezeichnung eines Einmalpostens bricht um.

## [1.29.1] - 2026-11-16

### Fixed

- **Beim Bearbeiten eines Vertrags gingen seine Einmalposten und seine Außenzähler verloren.** Das Speichern des Formulars "Vertrag bearbeiten" (im Panel oder in Home Assistant unter "Neu konfigurieren") hat die Einmalposten (Bonus, Rechnung) und die Außenzähler eines Wasservertrags entfernt, weil sie nicht auf der Liste der Werte standen, die eine Bearbeitung behält. Sie bleiben jetzt erhalten. Auch ein Tarifwechsel behält die Einmalposten des Vertrags. Verträge, die nie Einmalposten oder Außenzähler hatten, sind nicht betroffen. Wenn du mit 1.29.0 Posten oder Zähler eingetragen und den Vertrag danach bearbeitet hast, trage sie bitte neu ein.

## [1.29.0] - 2026-11-16

Dieses Release fasst alles zusammen, was in den Betas `1.28.0-beta.1` bis `1.28.0-rc.9` und `1.29.0-beta.1` bis `1.29.0-beta.3` getestet wurde (es gibt keine stabile 1.28.0; die Nummerierung geht bei 1.29.0 weiter, weil GitHub Nummern über 9 falsch sortiert, siehe "Beta-Releases" in der Dokumentation). **Bestehende Verträge laufen ohne jede Änderung weiter.** Alles Neue ist freiwillig und steht in den Vertragsdaten; neue Sensoren gibt es nur dort, wo es unten steht. Einige Zahlen ändern sich bei bestehenden Verträgen, sie stehen unter "Changed" und "Fixed".

### Added

- **Vertragshistorie und Archiv.** Wenn der Folgevertrag übernimmt, wird die alte Laufzeit gesichert (Zeitraum, Anbieter, Tarif, Preise, Abschlag, Kosten, Verbrauch und Saldo zum Ende; bis zu 50 Laufzeiten). Der neue Tab **Historie** zeigt die Laufzeiten unter jedem Vertrag. Ein abgelaufener Vertrag ohne Folgevertrag trägt das Badge **Abgelaufen** und lässt sich im Tab "Verträge" **archivieren** (und zurückholen); es wird nichts gelöscht und nichts von allein archiviert.
- **Alte Verträge von Hand eintragen** im Tab Historie (Administratoren): Verbrauch, Kosten, gezahlte Abschläge und Saldo werden aus den Langzeitstatistiken des Zählers automatisch ermittelt, und jeder Wert lässt sich selbst eintragen.
- **Sicherung und Wiederherstellung.** Der neue Tab **Sicherung** lädt alle Verträge als Datei herunter und stellt Verträge aus so einer Datei wieder her (nur Verträge, die es noch nicht gibt; die Datei wird streng geprüft; sie enthält persönliche Daten). **Gelöschte Verträge bleiben 30 Tage erhalten** und lassen sich zurückholen.
- **Der Name eines Vertrags lässt sich ändern**, beim Bearbeiten.
- **Zahlweise und Jahreswerte bei Pauschalverträgen** (monatlich, vierteljährlich, halbjährlich, jährlich) und eine optionale **erste Abbuchung**. Intern bleibt der Betrag pro Monat die Basis, bestehende Verträge bleiben also genau wie sie sind.
- **Pauschalverträge verlängern** (Versicherung, Internet, Mobilfunk, Streaming, Sonstiges) mit neuem Beginn, Ende und Betrag; die alte Laufzeit kommt in die Historie. Gedacht für einen Beitrag, der jedes Jahr steigt.
- **Gesamtkosten über alle Laufzeiten** eines Vertrags (Kachel, Zeile, Details, Tab Historie).
- **Einmalposten pro Vertrag** (Wechselbonus positiv, Maklerhonorar negativ): sie verändern den Saldo bisher und die Gesamtkosten.
- **Kostenaufteilung im Tab "Kosten"**: ein Ringdiagramm je Sparte (oder je Vertrag), umschaltbar zwischen "Kosten bisher" und "Pro Jahr", mit Jahresauswahl und einem Balken für Verbrauchs- gegen Pauschalverträge.
- **Kündigungsfrist und Mindestlaufzeit** pro Vertrag (freiwillig, in Monaten). Mit Kündigungsfrist zählt die Kündigungs-Erinnerung ab dem letzten Kündigungstag: Kündigungsfrist 3 Monate und Erinnerung "3 Monate vorher" heißt, die Meldung kommt 6 Monate vor dem Vertragsende. Ohne Kündigungsfrist ändert sich nichts.
- **Mehr Angaben bei Versicherungen**: Art der Versicherung und, bei einer Kfz-Versicherung, Kennzeichen, Kilometerstand und erlaubte Kilometer. Das Formular fragt nur nach dem, was zur Art passt.
- **Neue Sparte "Streaming"** für Abos (eine Pauschal-Sparte mit eigenem Symbol).
- **Außenzähler für einen Wasservertrag** (Garten, Pool, Bewässerung): Wasser über so einen Zähler wird ohne Abwasser berechnet (abwasserpflichtiger Verbrauch = Hauptzähler − Außenzähler, optional eigener Preis). Kosten, Prognose und empfohlener Abschlag rechnen mit dem gewichteten Preis. Ein Vertrag **mit** Außenzähler bekommt vier zusätzliche Sensoren; **Verträge ohne Außenzähler bekommen keinen neuen Sensor und keine andere Zahl**.
- Das Panel zeigt die Karten der Pauschalverträge auf breiten Bildschirmen vier nebeneinander.

### Changed

- **Die "Kosten bisher" von Pauschalverträgen zählen die gebuchten Raten** statt eines Anteils der Tage: Jede Rate zählt am Tag der Zahlung, eine monatliche Rate ab dem ersten Tag ihres Monats (17,99 € im Monat seit dem 1. April zeigen am 13. November 143,92 €, acht Raten). Die Jahreswerte, der Abschlag und alles bei Verbrauchsverträgen bleiben unverändert.

### Fixed

- **Ein Zähler, der in Wh oder MWh meldet, ergab einen 1000-fach zu hohen (oder zu niedrigen) Verbrauch.** Die Einheit des Verbrauchssensors wird jetzt gelesen und der Verbrauch in kWh gerechnet (Wh ÷ 1000, MWh × 1000); kWh und jede andere Einheit bleiben genau wie sie sind. Ein Template-Sensor als Umweg ist nicht mehr nötig. Gemeldet in #74.
- **Die "Kosten bisher" waren 0,00 €, wenn der Abschlag erst nach dem Anlegen des Vertrags eingetragen wurde.** Betroffene Verträge werden von allein korrigiert.
- Die Liste eines Auswahlfelds in den Dialogen des Panels war in manchen Browsern unlesbar, und Datumsfelder ragten auf dem iPhone aus dem Dialog.

## [1.27.3] - 2026-11-11

### Behoben

- **Das Seitenleisten-Panel war leer, wenn man nur Verträge einer Art hat** (zum Beispiel nur einen Strom-, Gas- oder Wasservertrag, oder nur Pauschalverträge wie Internet oder Mobilfunk). Die Übersicht brach mit „Failed to execute 'appendChild' on 'Node'" ab, weil sie eine Gruppe ohne Verträge einfügen wollte. Das Panel überspringt leere Gruppen jetzt. Gemeldet in #50.

## [1.27.2] - 2026-11-10

### Hinzugefügt

- **Diagnose-Download.** In Home Assistant unter Einstellungen > Geräte & Dienste > Tariffy > Menü des Vertrags > „Diagnose herunterladen" gibt es eine Datei mit den Einstellungen, den zuletzt berechneten Werten, ob das letzte Update geklappt hat, wie der Verbrauch ermittelt wurde (manueller Startwert oder Statistik, mit den Rohwerten) und dem Zustand des Zählersensors. Kundennummer, Zählernummer, Marktlokation (MaLo-ID) und Benachrichtigungsziel sind geschwärzt. Diese Datei bitte an eine Fehlermeldung anhängen.
- **Eine Zeile im Log, wenn der Verbrauch unbekannt wird.** Kann „Verbrauch (Bisher)" nicht berechnet werden, schreibt Tariffy eine Warnung mit dem Grund in das Home-Assistant-Protokoll (ohne Debug-Protokollierung), und eine Info-Zeile, sobald er wieder bekannt ist. Solange der Zustand gleich bleibt, wird nichts geloggt, das Protokoll läuft also nicht voll.

## [1.27.1] - 2026-11-10

### Behoben

- **Verbrauchs- und Guthaben-Sensoren fielen zeitweise auf "Unbekannt", wenn ein "Zählerstand bei Vertragsbeginn" eingetragen war und der Zähler kurz nicht verfügbar war** (Wasser, Gas, Strom, auch das Niedertarif-Register beim Zweizählertarif). Mit manuellem Startwert wurde nur der Live-Zustand des Zählers gelesen. Ist er `unavailable` oder `unknown`, wird jetzt der zuletzt aufgezeichnete Statistikwert verwendet. Ohne jeden Messwert bleiben die Sensoren wie bisher unbekannt. Gemeldet in #46.

## [1.27.0] - 2026-11-07

### Added

- **Seitenleisten-Panel "Tariffy".** Ein neuer Eintrag in der Seitenleiste zeigt alle Verträge auf einen Blick, mit Live-Werten, auf Deutsch und Englisch (dunkles, kartenbasiertes Design, kompakte aufklappbare Ansicht auf dem Handy). Es hat drei Ansichten: die **Übersicht** (vier Kopfkacheln mit den Abschlägen pro Monat, den Kosten bisher, der Prognose zum Vertragsende und den nächsten Terminen; darunter die Verbrauchsverträge und die Pauschalverträge mit je einer Karte), die **Kosten** (zwei Tabellen mit Summen) und die **Verträge** (Liste mit allen Details). Das Panel wird von der Integration mitgeliefert, nutzt die Systemschrift, braucht keinen Build-Schritt und keine zusätzlichen Entitäten. Alle, die Home Assistant benutzen dürfen, sehen die Werte; Kundennummern, Zählernummern, MaLo-ID und Benachrichtigungsziel werden nie an das Panel gesendet. Lässt sich das Panel nicht einrichten, steht eine Warnung im Log und die Integration arbeitet wie bisher. Siehe `docs/wiki/Panel.md` (deutsch) und `docs/wiki/English.md`.
- **Administratoren können Verträge im Panel bearbeiten**, im Tab "Verträge": die Abschlag-Warnung und die Kündigungs-Erinnerung bestätigen, den Folgevertrag planen, bearbeiten oder entfernen, einen Vertrag bearbeiten, einen neuen Vertrag anlegen und einen löschen. Alles läuft über die vorhandenen Dialoge von Home Assistant (Optionen, Neu konfigurieren, Einrichtung), Prüfung und Speicherung bleiben also unverändert, und jede Aktion fragt ein zweites Mal nach (zum Löschen muss der Vertragsname getippt werden). Ein "Jetzt wechseln" bietet das Panel nicht an: Der Vertrag wechselt am geplanten Datum von selbst. Benutzer ohne Administratorrechte sehen nur die Werte; das Backend prüft die Rechte zusätzlich.
- Die Vertragsdaten enthalten die bis heute fälligen Abschläge (`abschlag_bisher_gezahlt`; endet am Vertragsende und berücksichtigt eine Abschlagsänderung). Das ist nur ein Wert für das Panel: kein neuer Sensor, bestehende Installationen bekommen keine neuen Entitäten.

### Changed

- Deckt das Guthaben die Kosten bis zum Vertragsende schon ab, zeigt das Panel "Kein Abschlag nötig: Das Guthaben deckt die Kosten bis Vertragsende" statt einer negativen Empfehlung; sonst steht dort "Abschlag auf ... pro Monat erhöhen" oder "Abschlag könnte auf ... pro Monat sinken". Der Sensor "Abschlag-Anpassung (empfohlen)" selbst ist unverändert.
- Das Panel nennt "Saldo bisher" jetzt "Saldo heute" und erklärt, wenn der Saldo heute und die Prognose in verschiedene Richtungen gehen (zum Beispiel Rückstand heute, Guthaben am Ende).
- Pauschalverträge (Internet, Mobilfunk, Versicherung, Sonstiges) haben eigene Karten und eine eigene Tabelle. Ihre Kosten bisher sind die bis heute fälligen Abschläge.
- CI: Der Release-Workflow läuft auch auf dem Branch `beta` und veröffentlicht Vorabversionen wie `1.27.0-rc.1` (nie als "latest" markiert, damit HACS sie nur Nutzern anbietet, die Beta-Versionen eingeschaltet haben). Stabile Releases von `main` funktionieren wie bisher. Siehe `docs/beta-releases.md`.

### Fixed

- Beim Löschen eines Vertrags (im Panel oder in Home Assistant) werden jetzt auch seine offenen Kündigungs- und Abschlag-Benachrichtigungen entfernt. Bisher blieben sie dauerhaft in der Benachrichtigungsliste.
- Das Dropdown "Kündigungs-Erinnerung" zeigt "3 Monate vorher" statt einer nackten "3" (die Texte gab es schon, sie waren nur nicht verbunden). Die gespeicherten Werte bleiben unverändert.

## [1.26.7] - 2026-11-06

### Fixed

- **Beim Neukonfigurieren eines Vertrags gehen die Werte, die die Integration selbst führt, nicht mehr verloren.** Der Dialog "Neu konfigurieren" von Home Assistant ersetzt die gespeicherten Vertragsdaten durch das, was seine Formulare enthalten. Die Formulare enthalten die eigenen Werte der Integration nicht, deshalb kam nach jedem Neukonfigurieren eine bestätigte Kündigungs-Erinnerung oder Abschlag-Warnung wieder, eine schon gesendete Push-Nachricht konnte erneut gesendet werden, und der Verbrauch der letzten Laufzeit (Grundlage des empfohlenen Abschlags nach einem Tarifwechsel) ging verloren. Diese Werte bleiben jetzt erhalten. Die Kündigungs-Erinnerung beginnt nur dann neu, wenn sich Vertragsende oder Vorlaufzeit ändern. Sonst ändert sich nichts: Alle Felder der Formulare werden genau wie bisher gespeichert.

## [1.26.6] - 2026-11-05

### Behoben

- **„Guthaben/Nachzahlung (Vertragsende)“ (und damit die Abschlag-Warnung) war nach einer Abschlagsänderung mitten im Vertrag zu optimistisch.** Die Prognose nahm den aktuellen Abschlag für die ganze Laufzeit an, obwohl „Guthaben/Nachzahlung (Bisher)“ und die Abschlag-Empfehlung den früheren, anderen Abschlag bis zum Änderungsdatum richtig mitzählten. Beispiel: Abschlag im Juli von 40 € auf 100 € erhöht, der Sensor zeigte zum Vertragsende ein Guthaben, obwohl der Saldo bisher negativ war. Die Prognose rechnet jetzt mit den bisher tatsächlich gezahlten Abschlägen plus dem aktuellen Abschlag für die Restlaufzeit. Bei Verträgen, deren Abschlag nie geändert wurde, ist der Wert exakt derselbe wie bisher. „Abschlag (Vertragslaufzeit)“ bleibt der reine Zahlungsplan (Abschlag × Laufzeit).

### Geändert

- CI: Der Release-Workflow läuft jetzt auch auf dem Branch `beta` und veröffentlicht Versionen wie `1.27.0-beta.1` als GitHub-Pre-Release (nie als „latest“). HACS bietet sie nur Nutzern an, die Beta-Versionen aktiviert haben. Stabile Releases aus `main` funktionieren wie bisher. Siehe `docs/beta-releases.md`.

## [1.26.5] - 2026-11-05

### Behoben

- Fiel ein Tarifwechsel in den ersten Refresh nach einem Home-Assistant-Start, wurde der Verbrauch der beendeten Laufzeit nicht eingefroren, der neue Vertrag hatte dann keinen „Verbrauch (Letzte Laufzeit)“ und keinen empfohlenen Abschlag. Der Zählerstand zum Vertragsbeginn wird nun auch in diesem Fall gelesen. Verträge mit manuell eingetragenem Startwert bleiben unverändert.
- Nach einem Tarifwechsel (automatisch zum Stichtag oder über den Button „Jetzt wechseln“) lädt die Integration wieder neu, wie vor 1.26.3. Seit 1.26.3 wurde der Sensorsatz (Nachttarif, Staffelpreise) nach einem Wechsel nicht mehr neu aufgebaut. Ein Folgevertrag mit anderen Merkmalen bekam seine Sensoren daher erst nach einem Neustart von Home Assistant.

### Geändert

- Automatisierte Tests für Kosten- und Prognoseberechnung, Tarifwechsel, Kündigungserinnerung und Abschlag-Warnung ergänzt, inklusive Regressionstest für die fehlenden Sensoren nach einem Tarifwechsel. Die CI führt sie bei jedem Push und Pull Request aus.

## [1.26.4] - 2026-11-05

### Geändert

- `manifest.json` deklariert jetzt `recorder` in `after_dependencies`, da die Integration die Long-Term Statistics liest.
- Der Coordinator übergibt seinen Config Entry nun an `DataUpdateCoordinator` (`config_entry=`), wie es neuere Home-Assistant-Versionen erwarten.
- Eine ungenutzte Variable und zwei ungenutzte Imports entfernt.
- CI: `ruff` (nur Korrektheitsregeln) und die offizielle `hassfest`-Prüfung ergänzt.

## [1.26.3] - 2026-11-05

### Behoben

- **HA-Core-Warnung „custom integration 'tariffy' has an update listener and should use it for scheduling a reload"** (funktioniert ab Home Assistant 2026.12.0 nicht mehr, [#2](https://github.com/weskona/tariffy/issues/2)): der manuelle Update-Listener wurde durch `OptionsFlowWithReload` ersetzt, das Speichern des Options-Flows lädt den Eintrag weiterhin neu. Interne Datenänderungen (manueller Wechsel, Bestätigen von Kündigung/Abschlag-Warnung) lösen nun einen Coordinator-Refresh statt eines vollständigen Reloads aus. Mindestversion von Home Assistant in `hacs.json` auf 2025.8.0 angehoben.

## [1.26.2] - 2026-08-25

### Behoben

- **Preisfelder haben ihre konfigurierte Schrittweite stillschweigend ignoriert**: der interne Helfer `_preis()`, den rund zwei Dutzend Preisfelder im Config Flow nutzen (Arbeitspreise, Grundpreis, Abschlag, Abschlag-Warnschwelle), nahm zwar einen `step`-Parameter entgegen, gab ihn aber nie an den zugrundeliegenden Zahlen-Selector weiter — jedes Preisfeld nutzte immer die generische Schrittweite `"any"`, unabhängig von der eigentlich vorgesehenen Genauigkeit (z. B. 0,0001 für Arbeitspreise, 0,01 für Grundpreis/Abschlag, 1,0 für die Warnschwelle). Nutzt jetzt die übergebene Schrittweite — mit einer Ausnahme: die acht Arbeitspreis-Felder mit gewünschter Schrittweite 0,0001 bleiben bei `"any"`, weil Home Assistants `NumberSelector` jede Schrittweite unter 0,001 hart ablehnt (wirft beim Aufbau des Formulars, rundet nicht einfach) — es gibt dafuer schlicht keinen gueltigen feineren Wert. Grundpreis/Abschlag/Warnschwelle (0,01/1,0) bekommen jetzt korrekt eine echte Schrittweite.
- **"Nächster Vertrag" hatte keine NT-Felder für Zweizählertarif-Verträge (HT/NT)**: der Options-Flow zum Planen eines kommenden Tarifwechsels zeigte nur ein einzelnes Feld "Arbeitspreis neu" — auch für die Zweizählertarif-Sparte, die Hoch- und Niedertarif unabhängig erfasst. Ein Tarifwechsel für das NT-Register liess sich damit nicht planen. Ergänzt: "Arbeitspreis neu, Niedertarif / NT", "Verbrauchssensor neu, Niedertarif / NT" und "Zählernummer neu, Niedertarif / NT" — nur bei HT/NT-Verträgen sichtbar, direkt nach dem bestehenden Arbeitspreis-Feld.
- **Englische Übersetzungen waren massiv unvollständig — 311 von 470 Keys fehlten**: `translations/en.json` wurde nie mit `strings.json` synchron gehalten (die deutsche Datei, `translations/de.json`, hatte vollständige Parität). Komplett gefehlt haben: die gesamten Einrichtungsschritte "Wasser" und "Strom (Zweizählertarif, HT/NT)", die meisten Feld-Beschriftungen für Staffelpreise und Tag/Nacht-Tarife, jede einzelne Feld-Beschreibung (`data_description`) in allen Schritten, sowie zwei Dropdown-Options-Texte (die HT/NT-Sparte selbst und alle drei Abwasser-Preismodell-Optionen) — all das zeigte statt lesbarem Text nur den rohen internen Key. Aus `strings.json` (der massgeblichen englischen Quelle) ergänzt, ohne die 159 bereits korrekten Keys anzufassen — beide Dateien haben jetzt identische Struktur und Key-Menge. Zusätzlich zwei verwaiste Übersetzungs-Keys (`prognose`, `geschaetzte_jahreskosten`) aus `strings.json` entfernt, die von keinem Sensor im Code mehr referenziert werden.

## [1.26.1] - 2026-08-07

### Hinzugefügt

- **Zweizählertarif-Sparte (HT/NT — Hochtarif/Niedertarif)**: neue Sparte „Strom (Zweizählertarif, Hoch-/Niedertarif)" für einen echten Zweiregister-Stromzähler. Fügt einen zweiten Arbeitspreis, zweiten Verbrauchssensor, zweiten manuellen Zählerstand-Override und zweite Zählernummer für das Niedertarif-Register hinzu — komplett unabhängig vom Hochtarif-Register erfasst (eigener Long-Term-Statistics-Offset, eigener manueller Override-Fallback). Die bestehenden kombinierten Sensoren (Kosten/Guthaben/Prognose Bisher usw.) funktionieren wie bei jedem anderen Stromvertrag weiter — der Verbrauch beider Register wird summiert, und der von allen nachgelagerten Formeln verwendete Arbeitspreis wird automatisch zu einem gewichteten Durchschnitt beider Tarife. Vier neue eigene Sensoren zeigen die Aufschlüsselung je Register: Verbrauch Hochtarif/Niedertarif (Bisher) und Kosten Hochtarif/Niedertarif (Bisher) — Letztere sind die reinen verbrauchsbasierten Kosten dieses Registers, ohne Grundpreis-Anteil.

## [1.25.1] - 2026-07-30

### Behoben

- **"Verbrauch (Bisher)" konnte durch eine Anomalie in Home Assistants eigener Recorder-
  `sum`-Langzeitstatistik plötzlich einen viel zu hohen Wert zeigen**, obwohl der rohe
  Zählerstand des Sensors durchgehend korrekt und unauffällig weiterlief (beobachtet: die
  `sum`-Statistik sprang nach einem HA-Neustart innerhalb einer Stunde auf etwa das Doppelte,
  während sich der tatsächliche Zählerstand im selben Zeitraum nur um 0,1 kWh änderte). Die
  Berechnung liest jetzt zusätzlich zur `sum`-Statistik auch den zugehörigen rohen `state`-Wert
  mit und vergleicht beide: bleibt der aktuelle Zählerstand seit Vertragsbeginn nicht unter den
  Anfangswert gefallen (der Normalfall, kein echter Reset), wird die einfache, robuste
  State-Differenz verwendet statt der potenziell fehleranfälligen `sum`-Statistik. Ein echter
  Zählerstand-Reset (z. B. bei manchen Gaszählern üblich) wird weiterhin korrekt über die
  reset-sichere `sum`-Statistik aufgefangen. Dadurch behebt sich das in Issue #1 gemeldete
  Problem jetzt auch automatisch, ganz ohne den in 1.25.0 hinzugefügten manuellen Zählerstand-
  Fallback eintragen zu müssen — dieser bleibt als Option für den selteneren Fall erhalten, dass
  die Statistik-Historie eines Sensors tatsächlich nicht bis zum Vertragsbeginn zurückreicht.

## [1.25.0] - 2026-07-26

### Hinzugefügt

- **Optionaler manueller Zählerstand bei Vertragsbeginn** (Strom/Gas/Wasser): neues Feld
  "Zählerstand bei Vertragsbeginn", das den automatisch über Home Assistants Recorder-
  Langzeitstatistik ermittelten Referenzwert überschreibt, sobald gesetzt. Deckt den Fall ab,
  dass die Statistik-Historie des Verbrauchssensors nicht bis zum Vertragsbeginn zurückreicht
  (z.B. weil der Sensor zwischenzeitlich umbenannt oder neu angelegt wurde, auch wenn die reine
  Zustands-Historie durchgehend aussieht) — bislang führte das zu einer falschen Berechnung
  ("Verbrauch (Bisher)" zeigte dann den vollen Zählerstand statt der Differenz seit
  Vertragsbeginn). Wird der manuelle Wert genutzt, rechnet Tariffy bewusst gegen den rohen
  aktuellen Zählerstand statt gegen die reset-sichere `sum`-Statistik, da beide unterschiedliche
  (unbekannte) Referenzpunkte haben und sich nicht mischen lassen.

## [1.24.4] - 2026-07-26

### Behoben

- **"Unable to remove unknown job listener" beim Neuladen der Integration** (z.B. nach einer
  Options-Änderung, oder manuell über "Neu laden"): der `_startup_refresh`-Listener auf
  `EVENT_HOMEASSISTANT_STARTED` wird registriert, unabhängig davon ob HA bereits vollständig
  gestartet ist. Feuert dieses Event vor dem Neuladen schon (der Normalfall bei jedem Reload,
  der nicht direkt beim HA-Start passiert), entfernt sich der Listener selbst — der
  `entry.async_on_unload()`-Aufruf beim nächsten Unload versuchte trotzdem noch, ihn zu
  entfernen, was zu diesem Fehler im Log führte. Prüft jetzt `hass.is_running`: läuft HA
  bereits, wird der Refresh direkt ausgeführt statt auf ein Event zu warten, das nicht mehr
  kommt.

## [1.24.3] - 2026-07-14

### Behoben

- **1.24.2s `zip_release` hat HACS' Fähigkeit, das Release überhaupt zu sehen/installieren, komplett kaputt gemacht**: Das Release-Zip hatte alles unter `custom_components/tariffy/` (plus `hacs.json`/`README.md`/`LICENSE` im Root) verpackt, aber HACS' `zip_release`-Modus erwartet die Integrationsdateien direkt im Zip-Root (Byte für Byte gegen HACS' eigenes `hacs.zip`-Release-Asset verifiziert, das `manifest.json` etc. direkt oben liegen hat, ohne `custom_components/hacs/`-Wrapper). Der Release-Workflow zippt jetzt den *Inhalt* von `custom_components/tariffy/` direkt.

## [1.24.2] - 2026-07-14

### Behoben

- **HACS-Download-Zähler stand immer auf 0**: `hacs.json` hatte kein `zip_release`/`filename` gesetzt, wodurch HACS bei jedem Release still auf das automatisch von GitHub generierte Quellcode-Archiv auswich statt auf das von unserem Release-Workflow hochgeladene `tariffy.zip` — und GitHub zählt Downloads nur für tatsächlich hochgeladene Release-Assets, nicht für Auto-Archive. `"zip_release": true, "filename": "tariffy.zip"` ergänzt, damit HACS das getrackte Asset lädt.

## [1.24.1] - 2026-07-14

### Behoben

- **Einheiten zeigten "€/kWh" statt "EUR/kWh"**: Der in 1.23.0 eingeführte Code-zu-Symbol-Fix (`hass.config.currency` → "€") war eine Fehlinterpretation und genau verkehrt herum — gewünscht war durchgehend der rohe ISO-4217-Code (z. B. "EUR/kWh"), nicht das Symbol. Die Symbol-Umwandlung wurde vollständig entfernt; alle Kosten-Sensoren zeigen die Einheit wieder als Code an.

## [1.24.0] - 2026-07-14

### Hinzugefügt

- **Dynamischer Tarif für Strom (Börsen-/Spotpreis)**: neue optionale Felder „Preissensor für dynamischen Tarif" und „Aufschlag dynamischer Tarif" bei Strom-Verträgen. Statt eines festen Arbeitspreises kann jetzt ein bestehender HA-Sensor referenziert werden, der einen live Spotpreis liefert (z. B. von Tibber, aWATTar, Nordpool) — der Arbeitspreis wird dann als Durchschnitt dieses Sensors über die bisherige Vertragslaufzeit (+ fester Aufschlag) berechnet und fließt automatisch in alle bestehenden Berechnungen ein (Kosten bisher, Guthaben/Nachzahlung, Abschlag-Anpassungsempfehlung, Abrechnungsprognose). Der manuell eingegebene Arbeitspreis bleibt als Fallback erhalten, solange für den Sensor noch keine ausreichende Statistik-Historie vorliegt. Der aktuelle Live-Preis (Sensor + Aufschlag) wird zusätzlich als Attribut `arbeitspreis_aktuell` am Sensor „Arbeitspreis" angezeigt, der bei aktivem dynamischen Tarif außerdem ein eigenes Icon erhält.

## [1.23.0] - 2026-07-14

### Hinzugefügt

- **Neuer Sensor „Abschlag (Anpassung empfohlen)"**: berechnet fortlaufend, was der Abschlag ab jetzt bis Vertragsende sein müsste, um exakt auszugleichen — im Unterschied zu „Abschlag (Empfohlen)" (nur nach Tarifwechsel, auf Basis der eingefrorenen letzten Laufzeit). Die Abschlag-Warnung-Benachrichtigung nennt jetzt zusätzlich diesen konkreten Empfehlungswert statt nur "Abschlag erhöhen".

### Behoben

- **Einheiten zeigten "EUR" statt "€"**: `hass.config.currency` liefert den ISO-4217-Code ("EUR"), kein Symbol. Alle Kosten-Sensoren (Arbeitspreis, Grundpreis, Abschlag, Kosten, Guthaben/Nachzahlung, ...) zeigten deshalb z. B. "EUR/kWh" statt "€/kWh". Wird jetzt für die gängigsten Währungen (EUR, USD, GBP, JPY, CNY, KRW, INR, RUB, BRL, TRY, ILS, MYR, NGN, PHP, THB, TWD, VND) in das jeweilige Symbol umgewandelt; unbekannte Codes zeigen weiterhin den rohen Code als Fallback.
- **Abschlags-Änderung wurde rückwirkend auf die gesamte bisherige Vertragslaufzeit angewendet**: Erhöhte/verringerte man den Abschlag mitten im Vertrag, rechneten „Guthaben/Nachzahlung (Bisher)" und „Abschlag (Anpassung empfohlen)" fälschlich so, als hätte der NEUE Abschlag schon seit Vertragsbeginn gegolten. Tariffy merkt sich jetzt automatisch Datum und vorherigen Wert bei jeder Abschlags-Änderung (`config_flow.py::_stamp_abschlag_change`) und wendet den alten Abschlag korrekt nur bis zum Änderungsdatum an, den neuen erst danach. Mehrere Korrekturen am selben Tag zählen als eine einzige Änderung (kein rückwirkender Zwischenstand).

## [1.22.0] - 2026-07-14

### Hinzugefügt

- **Optionale Abschlag-Warnung** (pro Vertrag, nur Energie/Wasser mit `verbrauch_sensor`): warnt per `persistent_notification` (+ optional `notify.*`), wenn die Prognose zum Vertragsende (`prognose_real`) eine Nachzahlung über einer einstellbaren Schwelle (Default 50 €) erwarten lässt. Neuer Button „Abschlag-Warnung bestätigen" zum Entfernen der Meldung — verschlechtert sich die Prognose danach erneut, wird automatisch wieder gewarnt (kein dauerhaftes Stummschalten). Rohzustand zusätzlich als Attribut `abschlag_warnung_aktiv` am Sensor „Guthaben/Nachzahlung (Vertragsende)".

## [1.21.0] - 2026-07-14

### Behoben

- **"Expected str"-Fehler bei Brennwert/Zustandszahl beim Bearbeiten eines bestehenden Gas-Vertrags**: Der Schema-Default für diese Felder war ein `float` (der bereits gespeicherte Wert), obwohl `TextSelector` zwingend einen String erwartet. Sendete das Formular den unveränderten Vorbelegungswert unverändert ab, kam ein roher Float statt eines Strings an, und die Validierung schlug fehl — noch bevor die eigentliche Komma/Punkt-Normalisierung überhaupt lief. Erst durch aktives Ändern des Werts (z. B. auf ein Komma) wurde ein echter String übermittelt, der dann funktionierte. Schema-Defaults werden jetzt immer als String deklariert.
- **Brennwert/Zustandszahl fehlten komplett beim Planen eines Nachfolgevertrags (Gas)**: Beim automatischen Tarifwechsel wurde dadurch stillschweigend der alte Brennwert/die alte Zustandszahl übernommen, ohne Möglichkeit zur Korrektur für den neuen Anbieter. Felder (inkl. Gas-Einheit) jetzt im Options-Flow für Gas-Verträge ergänzt.

## [1.20.0] - 2026-07-12

### Behoben

- **README.md des Standalone-Repos (die von HACS/GitHub angezeigte Version) hatte die "vier Kosten-Sensoren"-Erklärung gar nicht**: Das ausführliche 2×2-Raster mit Rechenbeispiel für `jahreskosten`/`kosten_bisher`/`guthaben_bisher`/`prognose_real` war bisher nur in dieser separaten Dokumentations-Kopie enthalten, nie im eigentlichen Top-Level-README des Standalone-Repos. Jetzt in beiden Sprachabschnitten (Englisch + Deutsch) dort ergänzt.

## [1.19.0] - 2026-07-12

### Behoben

- **README.md/CHANGELOG.md wurden von HACS immer wieder gelöscht**: Beide lagen im Standalone-Repo bisher nur auf oberster Ebene, nicht innerhalb von `custom_components/tariffy/`. HACS synct diesen Ordner 1:1 vom Repo und entfernte deshalb bei jedem Update lokale Dateien, die dort nicht Teil des offiziellen Pakets waren. Liegen jetzt zusätzlich innerhalb von `custom_components/tariffy/` im Standalone-Repo, damit sie als Teil des Pakets erhalten bleiben.

## [1.18.0] - 2026-07-12

### Behoben

- **Falsche Einheit bei "Verbrauch (Bisher)"/"Verbrauch (Vertragslaufzeit hochgerechnet)" bei Gas/Wasser**: Diese Sensoren zeigten die Anzeige-Einheit aus `gas_einheit`/`wasser_einheit` (die eigentlich nur die Einheit der manuell eingetragenen Jahresverbrauchs-Schätzung beschreibt), obwohl der angezeigte Wert der rohe Zählerstand-Delta des echten Verbrauchssensors ist — bei m³-Zählern mit `gas_einheit: kWh` stand fälschlich "kWh" über einem m³-Wert. Zeigt jetzt die tatsächliche Einheit des konfigurierten `verbrauch_sensor` an (Fallback auf das Config-Feld, falls der Sensor nicht verfügbar ist).

### Geändert

- README grundlegend überarbeitet: alle Sensor-Erklärungen jetzt mit durchgerechneten Beispielen aus echten Live-Verträgen (Strom, Gas) statt nur abstrakten Formeln; Wasser/Tag-Nacht/Staffelpreis mit klar gekennzeichneten Beispielzahlen (keine echten Verträge dieser Art vorhanden).

## [1.17.0] - 2026-07-12

### Geändert

- **Zwei Kosten-Sensoren umbenannt**, um das Zusammenspiel der vier Guthaben/Kosten-Sensoren klarer zu machen (nur Anzeigename, `entity_id`/`unique_id` unverändert):
  - „Kosten (Vertragslaufzeit)" → „Abschlag (Vertragslaufzeit)" (`jahreskosten`) — macht deutlich, dass es der reine Zahlungsplan ist, keine Kosten-Prognose auf Basis des echten Verbrauchs.
  - „Kosten (Guthaben/Nachzahlung)" → „Guthaben/Nachzahlung (Vertragsende)" (`prognose_real`) — parallele Benennung zu „Guthaben/Nachzahlung (Bisher)".
- README komplett neu strukturiert: 2×2-Raster (Bisher/Vertragsende × reiner Betrag/Bilanz) plus durchgerechnetes Zahlenbeispiel für alle vier Sensoren.

## [1.16.0] - 2026-07-12

### Behoben

- **Manueller "Jetzt wechseln"-Button fror den Verbrauch der endenden Laufzeit nicht ein**: Der Button rief `_switch_now()` ohne den real gemessenen Verbrauch auf, im Unterschied zum automatischen Datumswechsel — `verbrauch_letzte_laufzeit` blieb dadurch leer oder veraltet, was `empfohlener_abschlag` beim nächsten Wechsel verfälscht hätte. Beide Wege nutzen jetzt dieselbe Berechnung (`_verbrauch_letzte_laufzeit_jetzt()`).

## [1.15.0] - 2026-07-12

### Geändert

- **Tarifwechsel reagiert jetzt exakt auf Datumswechsel**: bisher wurde das Wechseldatum nur beim naechsten regulaeren 6-Stunden-Poll geprueft, wodurch der Wechsel bis zu knapp 6 Stunden zu spaet greifen konnte. Neuer taeglicher Trigger um 00:00:01 Uhr (`async_track_time_change`) prueft und schaltet den Vertrag exakt bei Datumswechsel um. Der bestehende 6h-Poll und der HA-Start-Refresh bleiben als Fallback erhalten.

## [1.14.0] - 2026-07-11

### Hinzugefügt

- **Neuer Sensor „Guthaben/Nachzahlung (Bisher)"** (`guthaben_bisher`): `abschlag × vergangene_monate − kosten_bisher`. Beantwortet "bin ich mit meinem Abschlag bis heute im Plus oder Minus?", ohne Hochrechnung auf die volle Vertragslaufzeit (im Unterschied zu `prognose_real`). Gleiches dynamisches 👍/👎-Icon wie bei `prognose_real`. Nur Energie-Sparten, benötigt `verbrauch_sensor`.

## [1.13.0] - 2026-07-11

### Geändert

- **`prognose_real`-Sensor umbenannt**: „Kosten (Prognose Real)" → „Kosten (Guthaben/Nachzahlung)" (nur Anzeigename, `entity_id`/`unique_id` unverändert) — klarer als der bisherige Name, was der Sensor eigentlich beantwortet.
- **Dynamisches Icon für `prognose_real`**: zeigt jetzt `mdi:thumb-up` bei Guthaben (Wert ≥ 0), `mdi:thumb-down` bei Nachzahlung (Wert < 0), Fallback `mdi:calculator-variant` wenn der Wert unbekannt ist (z. B. ohne konfigurierten `verbrauch_sensor`).
- README um eine Übersichtstabelle der drei Kosten-Sensoren (`jahreskosten`, `kosten_bisher`, `prognose_real`) ergänzt, die Formel und Zweck auf einen Blick gegenüberstellt.

## [1.12.0] - 2026-07-09

### Geändert

- **Hochrechnung auf Vertragslaufzeit statt Kalenderjahr**: `verbrauch_hochgerechnet` rechnete bisher immer auf ein festes 365-Tage-Jahr hoch, unabhängig von der tatsächlichen Vertragsdauer. Rechnet jetzt auf `(ende − beginn)` Tage hoch — wichtig bei Verträgen, die unterjährig wechseln. 365 Tage bleibt Fallback für Verträge ohne `ende`.
- **Empfohlener Abschlag** nutzt jetzt die tatsächliche Dauer der letzten Vertragslaufzeit (`verbrauch_letzte_laufzeit_monate`, neu beim Tarifwechsel eingefroren) statt pauschal 12 Monate anzunehmen.
- **Verbrauchssensor umbenannt**: „Jahresverbrauch (Hochgerechnet)" → „Verbrauch (Vertragslaufzeit hochgerechnet)", passend zum bestehenden „Verbrauch (Bisher)"-Schema.
- **Verbrauch-Tracking auf `sum`-Statistik umgestellt**: `verbrauch_bisher` und der Offset zum Vertragsbeginn nutzen jetzt die reset-sichere `sum`-Spalte der Recorder-Langzeitstatistik statt des rohen `state`-Werts. Betrifft `_get_historic_value`, den aktuellen Sensorwert-Read sowie das Einfrieren von „Verbrauch (Letzte Laufzeit)" beim Tarifwechsel. Notwendig für Sensoren mit `state_class: total_increasing`, die erlaubterweise periodisch zurücksetzen (z. B. manche ESP-basierte Zähler) — die alte State-Differenz ergab dabei teils negative Werte.
- Für Sensoren, die regelmäßig zurücksetzen, wo möglich einen echten, nie zurücksetzenden Zählerstand-Sensor als `verbrauch_sensor` konfigurieren (z. B. ein separates Utility-Meter mit `cycle: none`), statt sich allein auf die `sum`-Statistik zu verlassen.

### Behoben

- **Absturz (500 Internal Server Error) beim Anlegen/Bearbeiten eines Gas-Vertrags**: Ein erster Versuch, Dezimalkomma-Eingabe (`11,2`) für Brennwert/Zustandszahl zu erlauben, ließ sich nicht zu JSON serialisieren (`voluptuous_serialize` kann keine eigenen Funktionen in `vol.All` konvertieren). Brennwert/Zustandszahl sind jetzt reine Textfelder im Schema; die Komma/Punkt-Normalisierung passiert nach der Formularvalidierung in der jeweiligen Step-Funktion, mit sauberer Fehlermeldung statt Absturz bei ungültiger Eingabe.
- **Brennwert/Zustandszahl akzeptieren Dezimalkomma**: `11,2` und `11.2` funktionieren jetzt beide (Ursprungsmeldung: HTML5-Zahlenfeld verarbeitet Komma je nach Browser/Locale nicht zuverlässig).

## Vor 1.12.0

Keine strukturierte Changelog-Historie vor dieser Version.

[Unreleased]: https://github.com/weskona/tariffy/compare/v1.27.0...HEAD
[1.27.0]: https://github.com/weskona/tariffy/compare/v1.26.7...v1.27.0
[1.26.7]: https://github.com/weskona/tariffy/compare/v1.26.6...v1.26.7
[1.26.6]: https://github.com/weskona/tariffy/compare/v1.26.5...v1.26.6
[1.26.5]: https://github.com/weskona/tariffy/compare/v1.26.4...v1.26.5
[1.26.4]: https://github.com/weskona/tariffy/compare/v1.26.3...v1.26.4
[1.26.3]: https://github.com/weskona/tariffy/compare/v1.26.2...v1.26.3
[1.26.2]: https://github.com/weskona/tariffy/compare/v1.26.1...v1.26.2
[1.26.1]: https://github.com/weskona/tariffy/compare/v1.25.1...v1.26.1
[1.25.1]: https://github.com/weskona/tariffy/compare/v1.25.0...v1.25.1
[1.25.0]: https://github.com/weskona/tariffy/compare/v1.24.4...v1.25.0
[1.24.4]: https://github.com/weskona/tariffy/compare/v1.24.3...v1.24.4
[1.24.3]: https://github.com/weskona/tariffy/compare/v1.24.2...v1.24.3
[1.24.2]: https://github.com/weskona/tariffy/compare/v1.24.1...v1.24.2
[1.24.1]: https://github.com/weskona/tariffy/compare/v1.24.0...v1.24.1
[1.24.0]: https://github.com/weskona/tariffy/compare/v1.23.0...v1.24.0
[1.23.0]: https://github.com/weskona/tariffy/compare/v1.22.0...v1.23.0
[1.22.0]: https://github.com/weskona/tariffy/compare/v1.21.0...v1.22.0
[1.21.0]: https://github.com/weskona/tariffy/compare/v1.20.0...v1.21.0
[1.20.0]: https://github.com/weskona/tariffy/compare/v1.19.0...v1.20.0
[1.19.0]: https://github.com/weskona/tariffy/compare/v1.18.0...v1.19.0
[1.18.0]: https://github.com/weskona/tariffy/compare/v1.17.0...v1.18.0
[1.17.0]: https://github.com/weskona/tariffy/compare/v1.16.0...v1.17.0
[1.16.0]: https://github.com/weskona/tariffy/compare/v1.15.0...v1.16.0
[1.15.0]: https://github.com/weskona/tariffy/compare/v1.14.0...v1.15.0
[1.14.0]: https://github.com/weskona/tariffy/compare/v1.13.0...v1.14.0
[1.13.0]: https://github.com/weskona/tariffy/compare/v1.12.0...v1.13.0
[1.12.0]: https://github.com/weskona/tariffy/releases/tag/v1.12.0
