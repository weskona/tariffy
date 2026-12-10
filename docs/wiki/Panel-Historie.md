🇩🇪 Deutsch · [🇬🇧 English](EN-Panel-History)

# Panel: Historie

Der Tab **Historie** zeigt, was früher war: die **früheren Laufzeiten** jedes Vertrags und die **archivierten Verträge**. Hier trägst Du als Administrator auch einen alten Vertrag von Hand nach. Ansehen dürfen den Tab alle Benutzer.

**Inhalt:**
- [Was der Tab zeigt](#was-der-tab-zeigt)
- [Frühere Laufzeiten](#frühere-laufzeiten)
- [Preisentwicklung bei Verbrauchsverträgen](#preisentwicklung-bei-verbrauchsverträgen)
- [Archivierte Verträge](#archivierte-verträge)
- [Alten Vertrag hinzufügen](#alten-vertrag-hinzufügen)
- [Kosten gesamt](#kosten-gesamt)
- [Beispiel: Strom Haus](#beispiel-strom-haus)
- [Wenn die Historie leer ist](#wenn-die-historie-leer-ist)
- [Auf dem Handy](#auf-dem-handy)
- [Siehe auch](#siehe-auch)

## Was der Tab zeigt

Oben links steht für Administratoren der Button **Alten Vertrag hinzufügen**. Darunter stehen zwei Gruppen: **Archivierte Verträge** und **Frühere Laufzeiten**. Jede Gruppe hat pro Vertrag eine aufklappbare Zeile mit Symbol, Name, Anbieter und Tarif, einer Angabe wie „2 frühere Laufzeiten" und den **Kosten gesamt** über alle Laufzeiten (hier 1.725 € und 2.667 €). Ein Klick auf die Zeile klappt den Vertrag auf und zeigt die Tabelle seiner Laufzeiten mit den Spalten **Laufzeit** (mit Anbieter und Tarif darunter), **Abschlag**, **Kosten**, **Verbrauch** und **Saldo**; bei Verbrauchsverträgen kommt der **Preis** hinzu (siehe unten). Administratoren sehen am Zeilenende einen Stift (**Laufzeit bearbeiten**) und im aufgeklappten Vertrag die passenden Aktionen, zum Beispiel **Zurückholen**.

<table align="center"><tr><td align="center" width="50%"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/desktop-history.png" alt="Tab Historie: oben der Button + Alten Vertrag hinzufügen, darunter die zugeklappten Zeilen des archivierten Vertrags Strom Altvertrag (1.725 € gesamt) und von Strom Haus mit zwei früheren Laufzeiten (2.667 € gesamt) (dunkles Design)" width="100%"><br><sub>Dunkel</sub></td><td align="center" width="50%"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/desktop-history-light.png" alt="Tab Historie: oben der Button + Alten Vertrag hinzufügen, darunter die zugeklappten Zeilen des archivierten Vertrags Strom Altvertrag (1.725 € gesamt) und von Strom Haus mit zwei früheren Laufzeiten (2.667 € gesamt) (helles Design)" width="100%"><br><sub>Hell</sub></td></tr></table>

*Abbildung: Der Tab Historie mit zugeklappten Verträgen (Beispieldaten vom 12.07.2026).*

## Frühere Laufzeiten

Wenn der Folgevertrag am geplanten Datum übernimmt, überschreibt Tariffy die Vertragsdaten. Die alte Laufzeit wird vorher als Eintrag gesichert, mit Zeitraum, Anbieter, Tarif, Preisen, Abschlag, den Kosten, dem Verbrauch und dem Saldo zum Ende, und steht dann hier unter dem Vertrag. Auch **Vertrag verlängern** bei Pauschalverträgen legt pro Verlängerung einen Eintrag an (Zeitraum, Anbieter, Tarif, Abschlag, gezahlte Abschläge), so siehst Du, wie der Beitrag steigt. Die Einträge stehen im aufgeklappten Vertrag, die neueste Laufzeit oben.

- Für Laufzeiten, die schon vorbei sind, gibt es keine Einträge; die Historie beginnt mit dem ersten Wechsel nach dem Update.
- Es werden höchstens 50 Laufzeiten je Vertrag gespeichert.
- Kunden- und Zählernummern stehen nicht darin.
- Die Farbe beim **Saldo** zeigt die Richtung: grün ist Guthaben (+37,50 €), rot ist Nachzahlung (−146,20 €).

## Preisentwicklung bei Verbrauchsverträgen

Bei **Strom, Strom HT/NT, Gas und Wasser** zeigt die Historie zusätzlich den **Preis je Einheit** und hat im aufgeklappten Vertrag einen Umschalter **Je Laufzeit | Je Kalenderjahr**.

- **Je Laufzeit:** Pro Laufzeit stehen der Zeitraum (mit Anbieter und Tarif darunter), der **Preis** je Einheit (bei Wasser mit dem Abwasserpreis darunter, bei HT/NT mit dem Niedertarif, dazu der **Grundpreis** pro Monat), die **Kosten**, der **Verbrauch**, der **Abschlag** und der **Saldo**. Die **laufende Laufzeit** steht als oberste Zeile mit dem Zusatz „läuft". So siehst Du in einer Tabelle, wie sich Preis, Verbrauch und Kosten von Laufzeit zu Laufzeit entwickelt haben.
- **Je Kalenderjahr:** Eine Zeile pro Jahr mit dem **Durchschnittspreis** (nach Verbrauch gewichtet), dem **Verbrauch** und den **Kosten**. Eine Laufzeit über den Jahreswechsel zählt **anteilig nach Tagen** in jedem der beiden Jahre, wie in der Kostenaufteilung, und ist mit „≈" gekennzeichnet. Bei Wasser, wo die Laufzeit meist das Kalenderjahr ist, ist beides fast dasselbe.
- **Abwasserpreis und Niedertarif:** Beides speichert Tariffy erst für Laufzeiten, die nach diesem Update in die Historie kommen. Bei älteren Laufzeiten bleibt der Wert leer. Fehlende Werte älterer Laufzeiten bleiben in der Jahresansicht außen vor.
- **Langzeitstatistik:** Die Preissensoren (Arbeitspreis, Grundpreis, Abwasserpreis) haben die `state_class: measurement`. Home Assistant führt dafür Langzeitstatistiken, die Du zum Beispiel mit der Karte **Statistik-Diagramm** als Kurve darstellen kannst.

## Archivierte Verträge

Ein Vertrag, dessen Ende vorbei ist und für den kein Folgevertrag geplant ist, bekommt in der Übersicht das Badge **Abgelaufen**. Im Tab [Panel-Vertraege](Panel-Vertraege) archivierst Du ihn mit dem Button **Archivieren** (Administratoren, mit Rückfrage). Danach steht er hier unter **Archivierte Verträge** mit dem Zusatz **Archiviert** (dazu „bis" und das Vertragsende); seine letzte Laufzeit steht schon in der Tabelle und wird nicht doppelt gezählt.

- Aus Übersicht, Verträgen und den Tabellen im Tab [Panel-Kosten](Panel-Kosten) und deren Summen verschwindet er; seine Erinnerungen und Warnungen sind aus. In der Kostenaufteilung zählen seine Laufzeiten bei „Monat" und „Jahr" weiter für ihre Tage mit.
- Es wird nichts gelöscht: Die Sensoren und ihre Statistik bleiben.
- Mit **Zurückholen** im aufgeklappten Vertrag (Administratoren, mit Rückfrage „Diesen Vertrag wieder in die Übersicht holen?" und **Ja, zurückholen**) ist der Vertrag wieder in der Übersicht.
- Nichts wird von allein archiviert.

Hintergründe in [Archiv-und-Historie](Archiv-und-Historie).

## Alten Vertrag hinzufügen

Mit dem Button **Alten Vertrag hinzufügen** (nur Administratoren) legst Du eine frühere Laufzeit an, zum Beispiel einen Vertrag von vor zwei Jahren. Der Stift in der Zeile der Laufzeit (**Laufzeit bearbeiten**) öffnet sie zum Bearbeiten; dort lässt sie sich mit **Laufzeit löschen** auch löschen („Diese Laufzeit aus der Historie löschen?" mit **Ja, löschen**). Oben im Dialog erklärt ein Hinweis, dass Du die grau hinterlegten Felder leer lassen kannst.

Du wählst den **Vertrag**, zu dem die Laufzeit gehört (Zähler und Sparte kommen von ihm), und trägst **Beginn** und **Ende** ein, dazu nach Wunsch **Anbieter**, **Tarif**, **Arbeitspreis je Einheit (€)**, **Grundpreis pro Monat (€)** und **Abschlag pro Monat (€)**. **Verbrauch, Kosten, gezahlte Abschläge und Saldo werden automatisch ermittelt**, soweit es geht:

| Wert | Woher er kommt |
|---|---|
| **Verbrauch** | Aus den Langzeitstatistiken des Zählers in Home Assistant, zwischen Beginn und Ende. Gibt es für den Zeitraum keine Statistik, trägst Du ihn selbst ein. |
| **Kosten (€)** | Aus Verbrauch, Arbeitspreis und Grundpreis (Gas mit Brennwert und Zustandszahl des Vertrags). Bei Pauschalverträgen sind die Kosten die gezahlten Abschläge. |
| **Gezahlte Abschläge (€)** | Aus Abschlag und Dauer. |
| **Saldo (€)** | Aus gezahlten Abschlägen und Kosten. |

Die grau hinterlegten Felder zeigen den berechneten Wert und woher er kommt („Automatisch aus den Statistiken von ...", „Berechnet", „Von dir eingetragen", „Keine Statistik für diese Laufzeit, bitte eintragen"). **In jedes Feld kannst Du selbst einen Wert eintragen**, er hat dann Vorrang und der Rest richtet sich danach. Beim Bearbeiten werden die Werte, die Du nicht selbst eingetragen hast, neu berechnet. Der Dialog speichert nichts, bis Du auf **Speichern** klickst.

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/term-dialog.png" alt="Dialog Alten Vertrag hinzufügen: Vertrag Strom Haus, Beginn 01.01.2024, Ende 31.12.2024, Arbeitspreis 0,30, Grundpreis 10, Abschlag 90, Verbrauch 3000 und die grau hinterlegten berechneten Felder Kosten, Gezahlte Abschläge und Saldo, darunter der Bereich Abschläge nach Zahlungen und die Buttons Speichern und Abbrechen" width="520"></p>

*Abbildung: Der Dialog „Alten Vertrag hinzufügen". Im Beispiel ist der Verbrauch 3000 eingetragen, Kosten, gezahlte Abschläge und Saldo sind berechnet.*

- Hatte der alte Vertrag einen anderen Tarifnamen oder andere Preise, trägst Du sie einfach ein.
- Staffelpreise, dynamische Preise und getrennte Preise für Hoch- und Niedertarif werden nicht berechnet; dort trägst Du die Kosten selbst ein.
- Unter den Feldern gibt es den Bereich **Abschläge nach Zahlungen (freiwillig)** mit einem Feld je Zahlung der Laufzeit (aus Beginn, Ende und der Zahlweise des Vertrags). Trägst Du dort etwas ein, werden **Gezahlt** und der **Saldo** der Laufzeit daraus berechnet (bei Verbrauchsverträgen anteilig nach Tagen, bei Pauschalverträgen Zahlung für Zahlung); ein selbst eingetragener Wert bei „Gezahlte Abschläge" hat Vorrang. Die Beträge bleiben gespeichert und erscheinen beim Bearbeiten wieder. Bleibt der Bereich leer, rechnet die Laufzeit mit dem einzelnen Abschlag. Mehr in [Abschlagsverlauf-und-Einmalposten](Abschlagsverlauf-und-Einmalposten).
- Mögliche Meldungen: „Das Ende darf nicht vor dem Beginn liegen.", „Die Historie ist voll (50 Laufzeiten).", „Diese Laufzeit gibt es nicht mehr.", „Eine der Zahlen ist nicht gültig."

## Kosten gesamt

Hat ein Vertrag eine Historie (weil Du ihn verlängert hast, der Folgevertrag übernommen hat oder Du alte Laufzeiten eingetragen hast), zeigt Tariffy die **Kosten gesamt** über alle Laufzeiten: die früheren Laufzeiten plus die laufende. Im Tab Historie steht die Zeile unter der Tabelle des aufgeklappten Vertrags („Kosten gesamt: … · seit <Datum> · n Laufzeiten"), die Summe außerdem rechts in der Zeile des Vertrags; dazu steht sie in der Übersicht und in den Vertragsdetails.

- Für eine frühere Laufzeit zählen ihre Kosten, wenn es sie gibt, sonst die gezahlten Abschläge.
- Fehlt bei einer Laufzeit beides, steht „mindestens ...", weil die Summe dann nicht vollständig ist.
- Bei einem archivierten Vertrag steht seine letzte Laufzeit schon in der Historie und wird nicht doppelt gezählt.
- Einmalposten (Bonus, Rechnung) fließen in die Kosten gesamt ein.
- Ohne Historie und ohne Einmalposten gibt es keine zusätzliche Anzeige.

## Beispiel: Strom Haus

In den Beispieldaten hat **Strom Haus** zwei frühere Laufzeiten. Klappst Du den Vertrag auf, zeigt die Tabelle **Je Laufzeit** (neueste zuerst):

| Laufzeit | Preis | Kosten | Verbrauch | Abschlag | Saldo |
|---|---|---|---|---|---|
| 01.01.2026 – 31.12.2026 (läuft) | 0,2977 €/kWh, Grundpreis 11,51 € / Mon | 513,54 € | 1.481 kWh | 40,00 € | −206,24 € |
| 01.01.2025 – 31.12.2025 | 0,2977 €/kWh, Grundpreis 11,51 € / Mon | 1.166,20 € | 3.340 kWh | 85,00 € | −146,20 € |
| 01.01.2024 – 31.12.2024 | 0,2815 €/kWh, Grundpreis 10,90 € / Mon | 1.042,50 € | 3.210 kWh | 90,00 € | +37,50 € |

Bei den früheren Laufzeiten ist der Saldo gezahlte Abschläge minus Kosten: 12 × 85,00 € = 1.020,00 € gezahlt gegen 1.166,20 € Kosten ergibt −146,20 €; 12 × 90,00 € = 1.080,00 € gegen 1.042,50 € ergibt +37,50 €. Unter der Tabelle steht „Kosten gesamt: 2.667,24 € · seit 01.01.2024 · 3 Laufzeiten". Das sind die beiden früheren Laufzeiten (1.166,20 € + 1.042,50 €) plus die laufende (513,54 €), abzüglich der Einmalposten dieses Vertrags (netto +55,00 €, also eine Gutschrift): 2.208,70 € + 513,54 € − 55,00 € = 2.667,24 €.

Der archivierte Vertrag **Strom Altvertrag** (Stadtwerke Süd) hat ebenso zwei Laufzeiten, zusammen 1.725,40 € („seit 01.01.2022 · 2 Laufzeiten"), und im aufgeklappten Vertrag den Button **Zurückholen**.

## Wenn die Historie leer ist

Wer noch keinen Folgevertrag hatte und keinen Vertrag archiviert hat, sieht „Noch keine Historie" mit dem Text „Die früheren Laufzeiten eines Vertrags erscheinen hier, sobald der Folgevertrag übernimmt. Archivierte Verträge erscheinen hier ebenfalls." Administratoren können trotzdem mit **Alten Vertrag hinzufügen** Laufzeiten nachtragen.

## Auf dem Handy

Auf dem Handy stehen die Verträge als Zeilen untereinander, Name, Anbieter und Zusammenfassung brechen um. Die Tabellen der aufgeklappten Verträge werden zu Karten mit einer Zeile je Spalte, der Button bleibt am Platz.

<table align="center"><tr><td align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/mobile-history.png" alt="Tab Historie auf dem Handy: archivierter Vertrag und frühere Laufzeiten untereinander (dunkles Design)" width="300"><br><sub>Dunkel</sub></td><td align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/mobile-history-light.png" alt="Tab Historie auf dem Handy: archivierter Vertrag und frühere Laufzeiten untereinander (helles Design)" width="300"><br><sub>Hell</sub></td></tr></table>

*Abbildung: Der Tab Historie auf dem Handy.*

## Siehe auch

- [Panel-Vertraege](Panel-Vertraege): Archivieren, Verlängern und Folgevertrag planen.
- [Archiv-und-Historie](Archiv-und-Historie): Archiv und Historie im Zusammenhang.
- [Folgevertrag-oder-Verlaengern](Folgevertrag-oder-Verlaengern): wann eine Laufzeit in die Historie kommt.
- [Abschlagsverlauf-und-Einmalposten](Abschlagsverlauf-und-Einmalposten): Abschläge nach Zahlungen und Einmalposten.
- [Panel-Sicherung](Panel-Sicherung): die Historie steckt auch in der Sicherung.
