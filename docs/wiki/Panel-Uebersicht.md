🇩🇪 Deutsch · [🇬🇧 English](EN-Panel-Overview)

# Panel: Übersicht

Das **Tariffy-Panel** ist eine eigene Seite in der Seitenleiste von Home Assistant. Diese Seite erklärt, wie das Panel aufgebaut ist und was der Tab **Übersicht** zeigt: drei Kacheln mit den Summen, Filter und Sortierung und darunter eine Karte pro Vertrag. Sie ist für alle gedacht, die das Panel zum ersten Mal öffnen.

**Inhalt:**
- [Panel öffnen](#panel-öffnen)
- [Die Tabs](#die-tabs)
- [Die drei Kacheln oben](#die-drei-kacheln-oben)
- [Filter, Sortierung und Ansicht](#filter-sortierung-und-ansicht)
- [Die Vertragskarten](#die-vertragskarten)
- [Vorzeichen und Farben](#vorzeichen-und-farben)
- [Beispiel: die Karte Strom Haus](#beispiel-die-karte-strom-haus)
- [Auf dem Handy](#auf-dem-handy)
- [Wenn etwas nicht stimmt](#wenn-etwas-nicht-stimmt)
- [Siehe auch](#siehe-auch)
- [Dashboard-Karte und Name in der Seitenleiste](#dashboard-karte-und-name-in-der-seitenleiste)

## Panel öffnen

In der Seitenleiste erscheint der Eintrag **Tariffy** (Symbol `mdi:view-dashboard-variant`), sobald mindestens ein Vertrag geladen ist. Den Namen kann ein Administrator ändern (siehe [Name in der Seitenleiste](#name-in-der-seitenleiste-ab-1335)). Es gibt nichts zu installieren oder einzurichten: Das Panel gehört zur Integration. Wer den Eintrag nicht in der Seitenleiste möchte, kann ihn im eigenen Profil ausblenden.

> **Hinweis (ab 1.34):** Das frühere Standard-Panel gibt es nicht mehr, Tariffy hat nur noch dieses Panel. Der Eintrag heißt jetzt **Tariffy** (vorher „Tariffy Glow“, wenn du keinen eigenen Namen gesetzt hast). Die alte Adresse `/tariffy` öffnet weiterhin dieses Panel. Deine Verträge und Sensoren ändern sich nicht.

Nach einem Update startest Du Home Assistant neu und lädst die Browserseite einmal **hart neu** (Strg+F5, am Handy: Seite neu laden oder den App-Cache leeren). Sonst zeigt der Browser noch die alte Panel-Datei.

Das Panel folgt der **Sprache** von Home Assistant (Deutsch, sonst Englisch). Das **Design** (hell, dunkel oder automatisch) stellst Du im Tab **Einstellungen** ein, siehe [Panel-Rechte-und-Design](Panel-Rechte-und-Design). Das Panel merkt sich im Browser Sortierung, Gruppierung und die Ansicht **Aktuell** oder **Erweitert**.

Alle Beispiele auf den Seiten zum Panel stammen aus Beispieldaten mit dem Stichtag 12.07.2026. Die Zahlen in Deinem Panel sehen anders aus.

## Die Tabs

Oben rechts steht die Tab-Leiste, links daneben der Name **Tariffy**. Der Tab **Einstellungen** erscheint nur für Administratoren.

| Tab | Wofür | Seite |
|---|---|---|
| **Übersicht** | Drei Kacheln mit den Summen, darunter eine Karte pro Vertrag. Ein Klick auf eine Karte öffnet die Details des Vertrags. | diese Seite |
| **Verträge** | Aufklappbare Zeilen mit allen Angaben pro Vertrag und alle Aktionen, die einen Vertrag ändern. | [Panel-Vertraege](Panel-Vertraege) |
| **Kosten** | Kostenaufteilung als Ringdiagramm und Tabellen je Vertragsart. | [Panel-Kosten](Panel-Kosten) |
| **Vorschau** | Die Kosten der nächsten Monate und die Termine im Zeitraum. | [Prognose](Prognose) |
| **Historie** | Frühere Laufzeiten und archivierte Verträge. | [Panel-Historie](Panel-Historie) |
| **Einstellungen** | Darstellung (Design, Farben und Symbole, Dashboard-Karte, Name in der Seitenleiste) und Sicherung (nur Administratoren). | [Panel-Rechte-und-Design](Panel-Rechte-und-Design), [Panel-Sicherung](Panel-Sicherung) |

<table align="center"><tr><td align="center" width="50%"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/desktop-overview.png" alt="Tab Übersicht auf dem Desktop: oben die Tab-Leiste mit Übersicht, Verträge, Kosten, Vorschau, Historie und Einstellungen, darunter die Kacheln Fixkosten pro Monat, Braucht dich und Nächste Termine, dann eine Karte je Vertrag (dunkles Design)" width="100%"><br><sub>Dunkel</sub></td><td align="center" width="50%"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/desktop-overview-light.png" alt="Tab Übersicht auf dem Desktop: oben die Tab-Leiste mit Übersicht, Verträge, Kosten, Vorschau, Historie und Einstellungen, darunter die Kacheln Fixkosten pro Monat, Braucht dich und Nächste Termine, dann eine Karte je Vertrag (helles Design)" width="100%"><br><sub>Hell</sub></td></tr></table>

*Abbildung: Der Tab Übersicht auf dem Desktop (Beispieldaten vom 12.07.2026).*

## Die drei Kacheln oben

Die Kacheln fassen alle Verträge zusammen.

| Kachel | Das steht darin |
|---|---|
| **Fixkosten pro Monat** | Die Summe pro Monat (im Beispiel 2.123,75 €), darunter der Jahreswert („≈ 25.485 € pro Jahr“) und ein Balken, der sich nach Gruppen aufteilt: Energie & Wasser 263,00 €, Telefon & Abos 77,97 €, Hauskosten 31,00 € und Kredite & Leasing 1.751,78 €. Mit **Anteilig** und **Fällig im Juli** wählst Du, wie gezählt wird, mit **Alles** und **Ohne Kredit & Leasing**, ob Kredite und Leasing mitzählen (die Auswahl erscheint nur, wenn es solche Verträge gibt). |
| **Braucht dich** | Alles, worum Du Dich kümmern solltest, höchstens fünf Einträge, die dringendsten zuerst (im Beispiel 5): eine drohende Nachzahlung („Abschlag auf 128 € erhöhen“), eine laufende Kündigungsfrist („Frist bis 30.06.2026“), Mehrkilometer beim Leasing und ein hinterlegter Wechsel („Neuer Tarif hinterlegt“). Ein Klick öffnet den Vertrag. Ist nichts zu tun, steht dort „Alles im grünen Bereich“. |
| **Nächste Termine** | Die nächsten vier Termine mit Datum: Kündigungsfrist, Wechsel auf den neuen Tarif und Vertragsende (im Beispiel 31.08. Gas Heizung, 30.09. Internet, 31.12. Strom Haus und 31.12. Wasser). Ohne Termine steht „Keine Termine in den nächsten Monaten.“ |

Bei **Anteilig** zählt jede Zahlung auf die Monate verteilt, für die sie gilt (jährlich ÷ 12, halbjährlich ÷ 6, vierteljährlich ÷ 3). Bei **Fällig im Juli** zählen nur die Zahlungen, die in diesem Monat fällig werden; darunter steht der Durchschnitt pro Monat.

> **Gut zu wissen:** Alle Werte sind dieselben wie bei den Sensoren (siehe [Sensoren-Referenz](Sensoren-Referenz)) und aktualisieren sich von selbst. Das Panel rechnet nichts selbst.

## Filter, Sortierung und Ansicht

Unter den Kacheln steht eine Leiste:

- **Filter-Chips:** **Alle** und je eine Gruppe (im Beispiel Energie & Wasser, Telefon & Abos, Hauskosten, Kredite & Leasing), jeweils mit der Zahl der Verträge. Haben Deine Verträge Labels, kommen sie als weitere Chips dazu.
- **+ Neuer Vertrag:** legt einen Vertrag an (nur Administratoren, siehe [Panel-Vertraege](Panel-Vertraege)).
- **Sortieren:** nach **Dringlichkeit** (Standard), **Abschlag**, **Gesamtkosten**, **Laufzeit**, **Restlaufzeit**, **Art des Vertrags**, **Name** oder **Reihenfolge der Integration**. Mit dem Knopf **⇅** drehst Du die Reihenfolge um. Bei den meisten Sortierungen steht auf der Karte eine zusätzliche Zeile mit dem Wert, zum Beispiel „Gesamt 2.667 €“ oder „Noch 172 Tage“.
- **Kompakt / Erweitert:** Bei **Erweitert** zeigt jede Karte bis zu vier weitere Werte (zum Beispiel Kosten bisher, Saldo heute und Restlaufzeit).

## Die Vertragskarten

Unter der Leiste steht je Vertrag eine Karte. Kredite und Leasing gehören in die Gruppe **Kredite & Leasing**, Hauskosten wie Abfallgebühren in **Hauskosten**; beide zählen in der Kachel **Fixkosten pro Monat** mit, solange Du sie nicht mit **Ohne Kredit & Leasing** ausblendest.

Eine Karte zeigt:

- das **Symbol** der Vertragsart, den **Namen** und darunter Anbieter (oder die Vertragsart) und Labels,
- den **Betrag pro Monat** groß (bei einem Kredit die Rate),
- einen **Balken** mit der verstrichenen Laufzeit (bei einem Kredit der getilgte Anteil),
- unten ein **Badge** mit dem Zustand und rechts daneben einen Wert: bei Verbrauchsverträgen die Prognose zum Vertragsende, sonst den Fortschritt in Prozent.

Die Karten sind nach dem Zustand getönt. Die Badges:

| Badge | Bedeutung |
|---|---|
| **Nachzahlung droht** | Die Prognose liegt unter null (oder die Warnschwelle ist erreicht). Rechts steht der Betrag, z. B. −495 €. |
| **Jetzt kündigen** | Die Kündigungsfrist läuft; rechts stehen die Tage bis zur Frist, oder, wenn sie schon vorbei ist, der Fortschritt der Laufzeit (z. B. 78 %). |
| **Mehrkilometer** / **Über der Erlaubnis** | Nur Leasing: Bei Rückgabe wäre die erlaubte Kilometerzahl überschritten (mit Nachzahlung ≈ 864 €) oder innerhalb der Toleranz. |
| **Wechsel am 01.01.2027** | Ein Folgevertrag ist geplant. |
| **Guthaben** / **Gutschrift erwartet** | Die Prognose liegt über null (z. B. +427 €) oder beim Leasing wird eine Gutschrift erwartet. |
| **Abgelaufen** | Das Vertragsende ist vorbei, siehe [Panel-Historie](Panel-Historie). |
| **8 % getilgt** / **… km gefahren** | Kredit und Leasing ohne Auffälligkeit. Mehr dazu in [Vertrag-Kredit](Vertrag-Kredit). |
| **Läuft** | Alles in Ordnung. |

Ein **Klick auf die Karte** öffnet ein Fenster mit allen Angaben des Vertrags: Block **Vertrag** (Anbieter, Tarif, Beginn, Ende, Restlaufzeit, Erinnerung), **Preise**, **Verbrauch** mit Kosten bisher, Saldo heute und Prognose, **Einmalposten**, **Gezahlte Abschläge** und der Hinweis zum Abschlag, bei Krediten und Leasing die passenden Werte. Administratoren finden dort auch die Aktionen (Bearbeiten, Folgevertrag planen, „Warnung bestätigen“ und mehr, siehe [Panel-Vertraege](Panel-Vertraege)).

> **Gut zu wissen:** Bei Pauschalverträgen sind die **Kosten bisher** die bis heute gebuchten Raten, nicht ein Tagesanteil. Wie Tariffy sie zählt, steht in [Abschlaege-und-Kosten](Abschlaege-und-Kosten). Eine Zeile **Kosten gesamt** erscheint nur, wenn es eine Historie oder Einmalposten gibt ([Abschlagsverlauf-und-Einmalposten](Abschlagsverlauf-und-Einmalposten)).

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/wide-overview.png" alt="Übersicht auf einem breiten Bildschirm: die drei Kacheln nebeneinander, darunter die Vertragskarten, acht pro Reihe" width="100%"></p>

*Abbildung: Auf einem breiten Bildschirm stehen mehr Karten nebeneinander (hier acht pro Reihe).*

## Vorzeichen und Farben

- **Plus** ist Guthaben, **Minus** ist Nachzahlung.
- „Zum Vertragsende“ ist aus dem bisherigen Verbrauch hochgerechnet.
- Deckt ein Guthaben die Kosten bis zum Vertragsende schon ab, steht beim empfohlenen Abschlag „0,00 €“ mit dem Hinweis „Guthaben deckt die Kosten“, nie ein negativer Betrag.

Grün steht für Guthaben, Rot für Nachzahlung, Orange für eine fällige Kündigung oder Mehrkilometer und Blau für einen geplanten Wechsel.

## Beispiel: die Karte Strom Haus

In den Beispieldaten hat der Vertrag **Strom Haus** (Stadtwerke Nord, Tarif Öko Fix 12, Abschlag 40,00 € im Monat) diese Werte:

| Anzeige | Wert | Bedeutung |
|---|---|---|
| Karte | 40,00 € / Mon, Badge **Nachzahlung droht**, −495 € | Bis 31.12.2026 wird eine Nachzahlung von etwa 495 € erwartet. |
| Kachel **Braucht dich** | „Abschlag auf 128 € erhöhen“ | Der Eintrag steht ganz oben, weil die Nachzahlung am dringendsten ist. |
| Saldo heute | −206,24 € | Heute liegen die Kosten (513,54 €) um diesen Betrag über den gezahlten Abschlägen. |
| Zum Vertragsende | −495,29 € | Die Prognose, aus dem bisherigen Verbrauch (1.481 kWh, hochgerechnet 2.808 kWh) berechnet. |
| Hinweis zum Abschlag | „Abschlag auf 127,66 € pro Monat erhöhen“ | Mit diesem Abschlag wäre die Prognose bis zum Vertragsende ausgeglichen. |
| Restlaufzeit | 172 Tage | Bis 31.12.2026; die Erinnerung zur Kündigung beginnt am 30.09.2026. |
| Einmalposten | +80,00 € und −25,00 € | Wechselbonus +80,00 € und Honorar Makler −25,00 €, zusammen +55,00 €. |

Die Karte ist rot getönt. Daneben steht **Gas Heizung** mit dem Badge **Guthaben** (+427 € zum Vertragsende): Dort steht beim Hinweis „Kein Abschlag nötig: Das Guthaben deckt die Kosten bis Vertragsende“. Die Werte siehst Du, wenn Du auf die Karte klickst. Wie Du den Abschlag änderst oder die Warnung bestätigst, steht in [Panel-Vertraege](Panel-Vertraege).

## Auf dem Handy

Ist das Panel schmal (unter etwa 600 Pixel Breite), stehen die Kacheln untereinander, die Filter-Chips umbrechen, und die Karten stehen in zwei Spalten, unter etwa 420 Pixel Breite (typisches Handy) in einer. Die Tab-Leiste lässt sich seitlich verschieben. Mit einem Tipp auf eine Karte öffnet sich dasselbe Fenster mit den Details wie am Desktop. Ist die Seitenleiste von Home Assistant ausgeblendet, öffnet sie ein Knopf mit drei Strichen links neben dem Namen (nur in Tariffy Glow) oder ein Wisch nach rechts wieder.

<table align="center"><tr><td align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/mobile-overview.png" alt="Übersicht auf dem Handy: die Kacheln Fixkosten pro Monat und Braucht dich untereinander, darunter Nächste Termine und die Vertragskarten (dunkles Design)" width="300"><br><sub>Dunkel</sub></td><td align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/mobile-overview-light.png" alt="Übersicht auf dem Handy: die Kacheln Fixkosten pro Monat und Braucht dich untereinander, darunter Nächste Termine und die Vertragskarten (helles Design)" width="300"><br><sub>Hell</sub></td></tr></table>

*Abbildung: Die Übersicht auf dem Handy.*

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/mobile-overview-open.png" alt="Übersicht auf dem Handy: das Detailfenster des Vertrags Gas Heizung" width="300"></p>

*Abbildung: Ein Tipp auf eine Karte öffnet die Details, hier von Gas Heizung.*

## Wenn etwas nicht stimmt

| Problem | Lösung |
|---|---|
| Kein Eintrag in der Seitenleiste | Home Assistant neu starten, Seite hart neu laden. Im Profil prüfen, ob der Eintrag ausgeblendet ist, und ob ein Administrator ihn umbenannt hat. Im Log nach Meldungen „Tariffy: panel“ suchen: Das Panel kann ausfallen, ohne die Verträge zu stören. |
| Panel zeigt die alte Oberfläche oder es fehlen Buttons | Seite hart neu laden (Strg+F5), der Browser hat die alte Datei zwischengespeichert. |
| Seite schwarz oder leer | Seite hart neu laden. Hilft das nicht, Home Assistant neu starten und im Log nach „Tariffy: panel“ suchen. Siehe auch [Panel-Rechte-und-Design](Panel-Rechte-und-Design) zu den Meldungen „Noch keine Verträge in Tariffy angelegt.“ und „Tariffy ist nicht erreichbar“. |
| Keine Buttons oder kein Tab Einstellungen zu sehen | Die Aktionen und der Tab Einstellungen sind nur für Administratoren. |

Weitere Hilfe: [Fehlerbehebung](Fehlerbehebung). Einen Fehler meldest Du mit dem [Fehlerformular](https://github.com/weskona/tariffy/issues/new/choose) und der genauen Version.

## Siehe auch

- [Panel-Vertraege](Panel-Vertraege): Vertragsdetails und alle Aktionen.
- [Panel-Kosten](Panel-Kosten): die Kostenaufteilung und die Tabellen.
- [Prognose](Prognose): die Methoden hinter dem Tab Vorschau.
- [Panel-Historie](Panel-Historie): frühere Laufzeiten und Archiv.
- [Panel-Sicherung](Panel-Sicherung): Sicherung und gelöschte Verträge im Tab Einstellungen.
- [Panel-Rechte-und-Design](Panel-Rechte-und-Design): Administratoren, Design, Farben und Symbole.
- [Sensoren-Referenz](Sensoren-Referenz): dieselben Werte als Sensoren.

## Dashboard-Karte und Name in der Seitenleiste

Das Panel ist Teil von Tariffy (übernommen aus dem Community-Projekt [glow-dashboard-tariffy](https://github.com/deepblue120/glow-dashboard-tariffy) von deepblue120, der in diesem Repository weiter an ihm arbeitet). Eine getrennte Installation ist nicht nötig, und eine getrennt installierte ältere Kopie der Karte wird nicht mehr gebraucht: Entferne sie, damit nicht zwei verschiedene Versionen laufen. Änderungen stehen in `docs/glow-card/CHANGELOG.md`. Fehlt Dir im Panel etwas, melde es als Issue.

### Dashboard-Karte auf eigenen Dashboards (ab 1.33.5)

Die Oberfläche lässt sich auch als normale Dashboard-Karte ohne das Panel nutzen: `type: custom:tariffy-glow`. Home Assistant kennt die Karte erst, wenn Tariffy sie lädt, deshalb ist das eine Option, die **standardmäßig aus** ist. Ein Administrator schaltet sie im Tab **Einstellungen** ein (Kachel *Glow-Karte in Dashboards bereitstellen*, **An** oder **Aus**); sie steht dann sofort als Dashboard-Karte zur Verfügung, und die Kartendatei (ca. 320 KB) wird, solange die Option an ist, einmal pro Seite geladen. Nach dem Ausschalten wird sie beim nächsten Neuladen der Seite nicht mehr geladen. Die Einstellung liegt in `.storage/tariffy.settings`.

### Name in der Seitenleiste (ab 1.33.5)

Der Seitenleisten-Eintrag heißt standardmäßig **Tariffy** und kann einen eigenen Namen bekommen, zum Beispiel „Haushaltskosten“ oder „Finanzen“. Ein Administrator gibt ihn im Tab **Einstellungen** ein (Kachel *Name in der Seitenleiste*, dann **Speichern**). Er gilt für **alle** Benutzer, weil Home Assistant einen Seitenleisten-Eintrag für alle hat (jeder Benutzer kann Einträge nur ausblenden oder umsortieren), und er ändert nur die Beschriftung, nicht die Funktion. Leer lassen oder **Standard** drücken ergibt wieder „Tariffy“. Der Name liegt in `.storage/tariffy.settings`, höchstens 40 Zeichen reiner Text.
