🇩🇪 Deutsch · [🇬🇧 English](EN-Panel-Costs)

# Panel: Kosten

Der Tab **Kosten** zeigt oben, wie sich Deine Kosten auf Sparten, Verträge oder Labels verteilen, und darunter Tabellen für Verbrauchs- und Pauschalverträge, Hauskosten, Gruppen sowie Kredite und Leasing. Er ist nur zum Ansehen: Bearbeiten kannst Du im Tab [Panel-Vertraege](Panel-Vertraege).

**Inhalt:**
- [Zeitraum und Modus](#zeitraum-und-modus)
- [Kostenaufteilung](#kostenaufteilung)
- [Die Tabellen](#die-tabellen)
- [Gruppen](#gruppen)
- [Kredite und Leasing](#kredite-und-leasing)
- [Beispiel: Anteil von Gas](#beispiel-anteil-von-gas)
- [Auf dem Handy](#auf-dem-handy)
- [Siehe auch](#siehe-auch)

<table align="center"><tr><td align="center" width="50%"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/desktop-costs.png" alt="Tab Kosten für Juli 2026: oben Zeitraum, Modus und Kostenaufteilung mit Ringdiagramm und Legende, darunter die Tabellen Verbrauchsverträge, Pauschalverträge, Hauskosten, Gruppe, Kredite & Leasing und die Gesamtkachel (dunkles Design)" width="100%"><br><sub>Dunkel</sub></td><td align="center" width="50%"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/desktop-costs-light.png" alt="Tab Kosten für Juli 2026: oben Zeitraum, Modus und Kostenaufteilung mit Ringdiagramm und Legende, darunter die Tabellen Verbrauchsverträge, Pauschalverträge, Hauskosten, Gruppe, Kredite & Leasing und die Gesamtkachel (helles Design)" width="100%"><br><sub>Hell</sub></td></tr></table>

*Abbildung: Der Tab Kosten auf dem Desktop (Beispieldaten vom 12.07.2026, Monat Juli 2026, Modus Anteilig).*

## Zeitraum und Modus

Ganz oben im Tab stellst Du ein, was gezählt wird. Die Auswahl gilt für die Kostenaufteilung und für die Tabellen darunter.

| Auswahl | Werte | Wirkung |
|---|---|---|
| **Zeitraum** | **Monat** / **Jahr** / **Gesamt** / **Plan** | „Monat" und „Jahr" zeigen einen Kalendermonat oder ein Kalenderjahr, „Gesamt" alles seit Vertragsbeginn („bisher"), „Plan" rechnet die Kosten auf ein Jahr hoch (zum Beispiel Gas Heizung 140,00 € × 12 = 1.680,00 €). |
| **Modus** | **Anteilig** / **Fällig** / **Verbrauch** | Nur bei „Monat" und „Jahr". Er legt fest, wie die Zahlungen dem Zeitraum zugeordnet werden (siehe unten). |
| Navigation | Pfeile links und rechts | Nur bei „Monat" und „Jahr". Mit den Pfeilen blätterst Du zum vorigen oder nächsten Zeitraum, dazwischen steht der Name (zum Beispiel „Juli 2026"). Nach vorn geht es nur bis zum aktuellen Monat oder Jahr, zurück bis zum frühesten Vertragsbeginn, auch aus der Historie. |

Die drei Modi:

- **Anteilig:** Jede Zahlung zählt auf die Monate verteilt, für die sie gilt (jährlich ÷ 12, halbjährlich ÷ 6, vierteljährlich ÷ 3).
- **Fällig:** Es zählen die Zahlungen, die in diesem Zeitraum tatsächlich anfallen (monatlich, vierteljährlich, halbjährlich, jährlich).
- **Verbrauch:** Bei Strom, Gas und Wasser zählen die Verbrauchskosten, sonst die Abschläge anteilig auf die Tage. Kredite zählen anteilig.

Eine Laufzeit über mehrere Zeiträume zählt anteilig nach Tagen in jedem davon. Bei „Monat" und „Jahr" zählen auch frühere Laufzeiten und archivierte Verträge mit, soweit ihre Laufzeit in den Zeitraum fällt.

## Kostenaufteilung

Die **Kostenaufteilung** zeigt ein **Ringdiagramm** mit der Gesamtsumme in der Mitte und darunter dem Zeitraum (zum Beispiel 2.124 € im „Juli 2026"). Daneben steht eine Legende mit Betrag und Anteil je Eintrag. Unter dem Ring zeigt ein Balken die Aufteilung nach **Verbrauchsverträgen** (12,4 %), **Pauschalverträgen** (3,7 %), **Hauskosten** (1,5 %) und **Krediten & Leasing** (82,5 %). Mit **Je Sparte**, **Je Vertrag** und **Je Label** wählst Du, wonach das Diagramm gruppiert:

| Gruppierung | Wirkung |
|---|---|
| **Je Sparte** | Zählt Verträge gleicher Sparte zusammen (zwei Internet-Verträge werden zu „Internet (2)"). |
| **Je Vertrag** | Zeigt jeden Vertrag einzeln, die Farben einer Sparte in Abstufungen. |
| **Je Label** | Gruppiert nach den Labels, die Du in Home Assistant am Gerät des Vertrags vergibst; Verträge ohne Label stehen unter „Ohne Label". Hat ein Vertrag mehrere Labels, wählst Du mit **Voll zählen** (er zählt bei jedem Label voll, die Prozente ergeben dann mehr als 100 %) oder **Teilen** (seine Kosten werden gleichmäßig aufgeteilt). Gibt es noch keine Labels, steht ein Hinweis, wie Du sie vergibst. |

Unter den Umschaltern steht der Hinweis zum gewählten Modus. Ist im Zeitraum nichts angefallen, steht „In diesem Zeitraum fallen keine Kosten an."

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/cost-chart-sparte.png" alt="Kostenaufteilung je Sparte für Gesamt (bisher): Kredit, Leasing, Gas, Strom, Strom HT/NT, Internet und weitere mit Betrag und Prozent, in der Mitte 46.701 €" width="100%"></p>

*Abbildung: Zeitraum „Gesamt" und „Je Sparte": die Kosten seit Vertragsbeginn, Verträge der gleichen Sparte werden zusammengezählt. Gas steht mit 991,76 € (2,1 %) in der Legende.*

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/cost-chart.png" alt="Kostenaufteilung je Vertrag für das Jahr 2026: Baufinanzierung, Auto-Leasing, Gas Heizung, Strom Wohnung und weitere Verträge mit Betrag und Prozent, in der Mitte 24.696 €" width="100%"></p>

*Abbildung: Zeitraum „Jahr" (2026), Modus „Anteilig" und „Je Vertrag": jeder Vertrag einzeln, für das ganze Kalenderjahr.*

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/cost-chart-year.png" alt="Kostenaufteilung je Vertrag für das Jahr 2025 mit dem früheren Strom Altvertrag und den anteilig gezählten Laufzeiten, in der Mitte 20.351 €" width="100%"></p>

*Abbildung: Mit den Pfeilen ein Jahr zurück (2025): Die Kosten des Kalenderjahres zählen auch frühere Laufzeiten und den archivierten Vertrag Strom Altvertrag mit.*

## Die Tabellen

Unter dem Diagramm stehen die Tabellen. Alle haben dasselbe Spaltenraster, die Spalten stehen also genau untereinander. Bei „Monat" und „Jahr" gibt es zusätzlich die Spalte **Im Zeitraum** mit den Kosten des gewählten Zeitraums nach dem gewählten Modus (in der Abbildung oben im Juli 2026: Strom Haus 40,00 €).

**Verbrauchsverträge:**

| Spalte | Bedeutung |
|---|---|
| **Vertrag** | Name und Anbieter. |
| **Im Zeitraum** | Die Kosten im gewählten Monat oder Jahr (nur bei „Monat" und „Jahr"). |
| **Kosten** | Die Kosten bis heute, aus dem gemessenen Verbrauch. |
| **Saldo heute** | Guthaben (plus, grün) oder Nachzahlung (minus, rot) bis heute. |
| **Zum Vertragsende** | Die Prognose zum Vertragsende, aus dem bisherigen Verbrauch hochgerechnet. |
| **Abschlag** | Der aktuelle Abschlag pro Monat. |
| **Empfohlen** | Der empfohlene Abschlag. Deckt ein Guthaben die Kosten schon ab, steht „kein Abschlag nötig". |

Bei einem Zweitarifzähler (Strom HT/NT) stehen unter dem Vertrag zwei Zeilen, **Hochtarif** und **Niedertarif**, mit Verbrauch und Kosten (900 kWh = 288,00 € und 600 kWh = 126,00 €).

**Pauschalverträge:** **Kosten** (die bis heute fälligen Raten), **Restlaufzeit**, **Ende** und **Abschlag** (mit dem Jahreswert darunter, zum Beispiel „480 € / Jahr"). Saldo und Prognose gibt es dort nicht. Hat ein Vertrag kein Ende, steht „Kein Vertragsende".

**Hauskosten** (zum Beispiel Abfallgebühren oder Grundsteuer) stehen in einer eigenen Tabelle mit denselben Spalten, nur dass der Abschlag dort **Betrag** heißt. Sie sind Pauschalverträge und zählen in den Summen mit.

Jede Tabelle hat eine Zeile **Gesamt**. Unter den Tabellen erinnert ein Hinweis an die Vorzeichen: „Positiv ist Guthaben, negativ ist Nachzahlung. „Zum Vertragsende" ist aus dem bisherigen Verbrauch hochgerechnet." Ganz unten fasst die Kachel **Gesamt** drei Werte zusammen: die Kosten im gewählten Zeitraum (bei „Monat" und „Jahr"), die Kosten **bisher** (46.701,00 €) und die Kosten **diesen Monat anteilig** (2.123,75 €). Sind im Zeitraum Kosten archivierter Verträge enthalten, steht ein Hinweis darunter.

> **Gut zu wissen:** Wie die Kosten bei Pauschalverträgen mit Zahlung im Voraus (vierteljährlich, halbjährlich, jährlich) gezählt werden, steht in [Abschlaege-und-Kosten](Abschlaege-und-Kosten). Einmalposten fließen in die Kosten gesamt ein, nicht in die Prognose ([Abschlagsverlauf-und-Einmalposten](Abschlagsverlauf-und-Einmalposten)).

## Gruppen

Gibst Du mehreren Verträgen im Formular (Feld **Gruppe**) denselben Gruppennamen, erscheint unter den Tabellen zusätzlich eine Tabelle **Gruppe: <Name>** mit diesen Verträgen und einer Zeile **Gesamt** für **Kosten**, **Saldo heute**, **Zum Vertragsende** und **Abschlag**. Das ist nur eine gemeinsame Ansicht: Die Verträge bleiben eigenständig und stehen weiter in den Tabellen oben, die Gesamtsumme zählt sie deshalb nur einmal. Eine Gruppe erscheint ab zwei Verträgen. Pauschalverträge und Hauskosten haben keinen Saldo und keine Prognose, dort steht ein Strich. In den Beispieldaten bilden **Wasser** und **Abfallgebühren** die Gruppe „Stadt Musterstadt" (zusammen 447,69 € Kosten und 59,00 € Abschlag).

Ein Beispiel ist eine städtische Wasserrechnung aus mehreren Teilen: ein Wasservertrag für Frischwasser und Schmutzwasser, ein zweiter nur für das Zisternenwasser (siehe [Vertrag-Wasser](Vertrag-Wasser#beispiel-zisternenwasser-nur-schmutzwasser)) und ein Hauskosten-Vertrag für das Niederschlagswasser. Eine gemeinsame Vorauszahlung gibt es nicht: Trage den Gesamtabschlag bei einem Vertrag ein und bei den anderen 0 (ein Abschlag von 0 ist möglich), dann stimmt die Summe.

## Kredite und Leasing

Kredite und Leasing stehen in einer **eigenen Tabelle** „Kredite & Leasing". Die Kredittabelle hat die Spalten **Gezahlt**, **Restschuld**, **Restsumme**, **Rate** und **Zinsen gesamt**, die Leasingtabelle **Kosten**, **Restlaufzeit**, **Ende**, **Rate** und **Kilometer** (gefahren und erlaubt, dazu die Hochrechnung). Der Hinweis darunter sagt: „Die Summen der Tabellen darüber zählen ohne Kredite und Leasing. Die Kostenaufteilung und die Gesamtkachel enthalten sie." Mehr zum Kredit in [Vertrag-Kredit](Vertrag-Kredit).

## Beispiel: Anteil von Gas

In den Beispieldaten sind die Kosten seit Vertragsbeginn („Gesamt") 46.701 €, davon fast alles Kredit und Leasing. Der Gasvertrag **Gas Heizung** hat 991,76 € Kosten bisher:

1. Du öffnest den Tab **Kosten**.
2. Du wählst den Zeitraum **Gesamt** und **Je Sparte**.
3. In der Legende steht „Gas 991,76 € 2,1 %". Das ist 991,76 € ÷ 46.701 € = 2,1 %.

Mit dem Zeitraum **Plan** siehst Du dagegen den Abschlag auf ein Jahr gerechnet: Gas Heizung kostet bei 140,00 € im Monat 1.680,00 € im Jahr, 6,6 % der 25.485 € des Plans. Im **Monat** Juli 2026 zählt der Gasvertrag 140,00 € von 2.124 € (ebenfalls 6,6 %).

## Auf dem Handy

Auf schmalen Bildschirmen stehen die Umschalter untereinander, die Legende unter dem Ring, und jeder Vertrag der Tabellen wird zu einer Karte mit einer Zeile je Spalte (Im Zeitraum, Kosten, Saldo heute, Zum Vertragsende, Abschlag, Empfohlen). Die Summen stehen als eigene Zeilen darunter.

<table align="center"><tr><td align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/mobile-costs.png" alt="Tab Kosten auf dem Handy: Umschalter, Kostenaufteilung und Tabellen als Karten untereinander (dunkles Design)" width="300"><br><sub>Dunkel</sub></td><td align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/mobile-costs-light.png" alt="Tab Kosten auf dem Handy: Umschalter, Kostenaufteilung und Tabellen als Karten untereinander (helles Design)" width="300"><br><sub>Hell</sub></td></tr></table>

*Abbildung: Der Tab Kosten auf dem Handy.*

## Siehe auch

- [Panel-Uebersicht](Panel-Uebersicht): die Kacheln und Karten.
- [Panel-Vertraege](Panel-Vertraege): Details und Aktionen.
- [Abschlaege-und-Kosten](Abschlaege-und-Kosten): wie die Kosten gezählt werden.
- [Sensoren-Referenz](Sensoren-Referenz): dieselben Werte als Sensoren.
