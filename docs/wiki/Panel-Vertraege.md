🇩🇪 Deutsch · [🇬🇧 English](EN-Panel-Contracts)

# Panel: Verträge

Der Tab **Verträge** ist die Arbeitsfläche des Tariffy-Panels: Hier klappst Du die Details jedes Vertrags auf, und hier stehen **alle Aktionen, die einen Vertrag ändern**: anlegen, bearbeiten, Folgevertrag planen, verlängern, archivieren, löschen. Ansehen dürfen den Tab alle Benutzer, ändern nur Administratoren.

**Inhalt:**
- [Die Vertragsliste](#die-vertragsliste)
- [Die Vertragsdetails](#die-vertragsdetails)
- [Schaltflächen](#schaltflächen)
- [Bestätigen: Warnung und Kündigung](#bestätigen-warnung-und-kündigung)
- [Neuer Vertrag](#neuer-vertrag)
- [Vertrag bearbeiten](#vertrag-bearbeiten)
- [Folgevertrag planen](#folgevertrag-planen)
- [Pauschalvertrag verlängern](#pauschalvertrag-verlängern)
- [Gezahlte Abschläge](#gezahlte-abschläge)
- [Einmalposten](#einmalposten)
- [Außenzähler](#außenzähler)
- [Archivieren](#archivieren)
- [Vertrag löschen](#vertrag-löschen)
- [Beispiel: Einmalposten eintragen](#beispiel-einmalposten-eintragen)
- [Auf dem Handy](#auf-dem-handy)
- [Fehler und Hinweise](#fehler-und-hinweise)
- [Siehe auch](#siehe-auch)

## Die Vertragsliste

Oben stehen die Auswahl **Sortieren** (Dringlichkeit, Abschlag, Gesamtkosten, Laufzeit, Restlaufzeit, Art des Vertrags, Name, Reihenfolge der Integration) mit dem Knopf ⇅ zum Umkehren der Reihenfolge, die Auswahl **Gruppieren** (Nach Sparte, Nach Label, Ohne Gruppierung) und der Schalter **Aktuell | Erweitert**. Rechts davon steht der Button **+ Neuer Vertrag**.

Nach Sparte gruppiert stehen die Verträge in **Energie & Wasser**, **Telefon & Abos**, **Versicherung & Sonstiges**, **Hauskosten** und **Kredite & Leasing**. Jede Zeile zeigt Symbol, Name, Anbieter und Tarif, die Kennzeichnung (zum Beispiel **Nachzahlung droht**, **Guthaben**, **Jetzt kündigen**, **Wechsel am 01.01.2027**, **Läuft**) und rechts den Saldo zum Vertragsende (Verbrauch) oder den Betrag „39,99 € / Mon" (Pauschal), bei Krediten die Rate. Ein Klick auf die Zeile oder auf den Pfeil ganz rechts klappt die Details darunter auf.

Mit **Erweitert** zeigt jede Zeile schon zugeklappt die wichtigsten Werte des Vertrags (zum Beispiel Abschlag, Kosten bisher, Saldo heute, Zum Vertragsende, Verbrauch und Restlaufzeit); **Kompakt** zeigt nur die Zeile. Sortierung, Gruppierung und Schalter merkt sich der Browser.

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/list-1280.png" alt="Tab Verträge auf einem Bildschirm mit 1280 Pixel Breite: oben Sortierung, Gruppierung und der Button Neuer Vertrag, darunter die Verträge nach Sparte gruppiert, jeweils mit Kennzeichnung, Saldo und den Symbolen Folgevertrag, Bearbeiten und Pfeil für die Details" width="100%"></p>

*Abbildung: Der Tab Verträge mit zugeklappten Zeilen, nach Sparte gruppiert (Beispieldaten vom 12.07.2026).*

Als **Administrator** siehst Du in jeder Zeile Symbole vor dem Pfeil, von rechts nach links:

| Symbol | Name | Wo |
|---|---|---|
| Stift | Vertrag bearbeiten | jeder Vertrag |
| Kalender | Folgevertrag planen (oder Folgevertrag bearbeiten, wenn schon einer eingetragen ist) | jeder Vertrag außer Krediten |
| zwei Pfeile im Kreis | Vertrag verlängern (bei Krediten: Anschlussfinanzierung) | Pauschalverträge (auch Leasing) und Kredite, die sich verlängern lassen |

Andere Benutzer sehen die Liste ohne Symbole und ohne den Button **Neuer Vertrag**.

## Die Vertragsdetails

**Seit 1.38:** Bei Strom, Strom HT/NT, Gas und Wasser stehen die Details wie bei der Einspeisung in **drei Spalten**: *Vertrag und Preise (mit Folgevertrag)* | *Abrechnung, Abschlag, Gutschrift* | *Prognose zum Vertragsende mit Gesamt seit Beginn, Außenzähler, Preisverlauf, Einmalposten, Hinzufügen*. Leere Kacheln gibt es nicht: Preisverlauf und Einmalposten erscheinen nur mit Einträgen, die Knöpfe zum Eintragen (nur Admins) stehen in der Kachel **Hinzufügen**. Darunter listet **Frühere Laufzeiten** jede abgeschlossene Laufzeit mit Zeitraum, Verbrauch und Saldo; der Stift öffnet den Dialog der Laufzeit, **+ Laufzeit nachtragen** trägt eine alte Laufzeit ein. Der Abschnitt **Gesamt seit Beginn** erscheint, sobald es frühere Laufzeiten oder Einmalposten gibt. Auf dem Handy stehen die Spalten untereinander. Es ändert sich nur die Darstellung, alle Zahlen bleiben gleich.

Aufgeklappt zeigt ein Verbrauchsvertrag mehrere Blöcke nebeneinander (auf schmalen Bildschirmen untereinander):

| Block | Inhalt |
|---|---|
| **Vertrag** | Anbieter, Tarif, Beginn, Ende, Restlaufzeit mit Fortschrittsbalken; bei Bedarf Mindestlaufzeit, Kündigungsfrist, „Kündigen bis" und „Erinnerung ab". **Nur Administratoren** sehen hier zusätzlich Kundennummer, Zählernummer(n) und Marktlokations-ID, jeweils mit einem Symbol zum Kopieren. |
| **Preise** | Arbeitspreis, Grundpreis, Abschlag pro Monat und pro Jahr, der **Empfohlene Abschlag**, bei Verträgen mit Historie oder Einmalposten **Kosten gesamt**. |
| **Verbrauch** | Bisher, hochgerechnet auf die Laufzeit, Kosten bisher, **Saldo heute** (Guthaben/Nachzahlung bisher) und **Zum Vertragsende**. Mit Gesamtverbrauchs-Sensor kommen **Gesamtverbrauch**, **Durch PV gedeckt** und **Netzbezug (abgerechnet)** dazu, mit PV-Autarkie die Prognose **Ohne PV-Autarkie** ([PV-Autarkie](PV-Autarkie)). |
| **Prognose der Restlaufzeit** | Erscheint nur, wenn es eine Monatsprognose gibt: verwendete Methode, Verteilung auf die Monate, eine Preisänderung ab einem Datum und die Monate mit Verbrauch und Kosten. |
| **Einmalposten** | Gutschriften und Rechnungen, siehe [Einmalposten](#einmalposten). Für andere Benutzer nur sichtbar, wenn es Posten gibt. |
| **Gezahlte Abschläge** | Der Verlauf der wirklich gezahlten Beträge und die geplante Änderung, siehe [Gezahlte Abschläge](#gezahlte-abschläge). Kredite haben ihn nicht. |
| **Folgevertrag** | Erscheint, wenn ein Folgevertrag eingetragen ist: Beginn, Ende, Anbieter, Tarif, Arbeitspreis, Abschlag. |
| **Außenzähler** | Nur beim Wasser, siehe [Außenzähler](#außenzähler). |

Unter den Blöcken steht der Hinweis zum Abschlag, zum Beispiel „Beim aktuellen Verbrauch ist eine Nachzahlung von etwa 495 € zu erwarten. Abschlag auf 127,66 € pro Monat erhöhen." Darunter folgen die Buttons zum Bestätigen und Archivieren (nur für Administratoren, wenn sie zur Lage passen).

Bei Pauschalverträgen heißt der Block Verbrauch **Kosten**, es gibt keinen Verbrauch; bei Streaming heißt der Abschlag „Preis", bei Hauskosten „Betrag". Weitere Blöcke gibt es nur bei bestimmten Sparten: **Kilometer** und **Hochrechnung** beim Leasing ([Vertrag-Leasing](Vertrag-Leasing)) und die Blöcke **Restschuld**, **Zins**, **Nächste Rate** und **Verlauf** beim Kredit ([Vertrag-Kredit](Vertrag-Kredit)); der Außenzähler-Block gehört zum Wasser ([Vertrag-Wasser](Vertrag-Wasser)).

<table align="center"><tr><td align="center" width="50%"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/desktop-contracts.png" alt="Tab Verträge: oben Sortierung, Gruppierung und der Button Neuer Vertrag, darunter die Verträge nach Sparte gruppiert, jeweils mit Kennzeichnung, Saldo und den Symbolen Folgevertrag, Bearbeiten und Pfeil für die Details (dunkles Design)" width="100%"><br><sub>Dunkel</sub></td><td align="center" width="50%"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/desktop-contracts-light.png" alt="Tab Verträge: oben Sortierung, Gruppierung und der Button Neuer Vertrag, darunter die Verträge nach Sparte gruppiert, jeweils mit Kennzeichnung, Saldo und den Symbolen Folgevertrag, Bearbeiten und Pfeil für die Details (helles Design)" width="100%"><br><sub>Hell</sub></td></tr></table>

*Abbildung: Der Tab Verträge im dunklen und im hellen Design. Die Details klappen unter der Zeile auf; bei Strom Haus gehört dazu der Button „Warnung bestätigen".*

## Schaltflächen

Das sind alle Schaltflächen, die Verträge ändern, mit ihrem genauen Namen im Panel. Alle gibt es nur für Administratoren.

| Schaltfläche | Wo | Was sie tut | Nachfrage |
|---|---|---|---|
| "Neuer Vertrag" | oben im Tab Verträge | Öffnet das Formular von Home Assistant in einem Dialog, der Vertrag erscheint danach von selbst im Panel. | nein, der Dialog selbst ist der Schritt |
| "Vertrag bearbeiten" | Stift in der Zeile | Öffnet für jede Sparte Schritte mit Chips oben, mit den gespeicherten Werten gefüllt (Strom, Gas und Wasser wie beim Anlegen). | nein, mit **Speichern** |
| "Folgevertrag planen" | Kalender in der Zeile | Trägt einen künftigen Tarif ein, der am Wechseldatum von selbst übernimmt. | nein |
| "Folgevertrag bearbeiten" | Kalender in der Zeile, wenn schon einer eingetragen ist | Ändert den geplanten Folgevertrag. | nein |
| "Warnung bestätigen" | unter den aufgeklappten Details | Quittiert die Abschlag-Warnung. | ja |
| "Kündigung bestätigen" | unter den aufgeklappten Details | Quittiert die Kündigungs-Erinnerung. | ja |
| "Vertrag löschen" | im Bearbeiten-Dialog | Löscht den Vertrag. | ja, der Name muss getippt werden |
| "Endgültig löschen" | in der Löschabfrage | Führt das Löschen aus, erst aktiv, wenn der Name stimmt. | siehe oben |
| "Folgevertrag entfernen" | im Folgevertrag-Dialog (nur wenn einer eingetragen ist) | Löscht nur den Plan, nicht den aktuellen Vertrag. | ja |
| "Kündigung als erledigt markieren" | Häkchen im Folgevertrag-Dialog (nur wenn eine Kündigungs-Erinnerung fällig ist) | Bestätigt die Kündigung im selben Schritt wie das Speichern des Folgevertrags. | nein |

Weitere Schaltflächen mit Namen: **Vertrag verlängern** (Symbol, [siehe unten](#pauschalvertrag-verlängern)), **Archivieren** (nur wenn der Vertrag abgelaufen ist, [siehe unten](#archivieren)), **Gezahlte Abschläge eintragen** (später **Abschläge bearbeiten**), **Änderung planen**, **Posten hinzufügen** und **Außenzähler hinzufügen**.

## Bestätigen: Warnung und Kündigung

Die Übersicht zeigt nur den Hinweis mit dem Grund. Bestätigen kannst Du in den aufgeklappten Details der Verträge-Liste: Die Buttons stehen unter den Blöcken, je nach Lage:

- **"Warnung bestätigen"** quittiert die Abschlag-Warnung (wie der Button „Abschlag-Warnung bestätigen"). Der Button erscheint nur, wenn die Warnung in den Vertragsdaten eingeschaltet ist und die Prognose die Schwelle unterschreitet.
- **"Kündigung bestätigen"** quittiert die Kündigungs-Erinnerung (wie der Button „Kündigung bestätigen"). Er erscheint, solange die Erinnerung aktiv ist.

Beide fragen **ein zweites Mal** nach, damit nichts aus Versehen ausgelöst wird: Beim Warnungs-Button lautet die Frage „Abschlag-Warnung bestätigen? Sie wird für diesen Vertrag erst wieder gemeldet, wenn sich die Prognose zwischendurch erholt hat.", beim Kündigungs-Button „Kündigungs-Erinnerung bestätigen? Die Erinnerung wird für diesen Vertrag ausgeblendet." Du antwortest mit **Ja, bestätigen** oder **Abbrechen**. Mehr zur Erinnerung in [Vertragsende-und-Wechsel](Vertragsende-und-Wechsel).

## Neuer Vertrag

Der Button **"Neuer Vertrag"** (mit Plus, oben im Tab Verträge) öffnet einen Dialog im Panel: Zuerst wählst Du die Sparte (Kacheln). Für **Strom, Strom HT/NT, Gas und Wasser** führt Dich danach ein Assistent in sechs Schritten durch das Anlegen: Anbieter und Tarif (mit Zählernummer, Marktlokations-ID und Kontaktdaten), Vertragskonditionen (Ende und Erinnerungstext werden berechnet), Preise, Verbrauch sowie Darstellung und Erinnerung. Pflichtfelder sind mit * markiert, **Weiter** bleibt bis dahin gesperrt. Alle anderen Sparten zeigen wie bisher das Formular von Home Assistant: erst Name, Sparte und Anbieter (mit **Weiter**), dann die Daten der Sparte. Das Bild zeigt den zweiten Schritt für eine Gas-Sparte (Gaseinheit, Arbeitspreis, Brennwert, Zustandszahl und weitere Felder). Mit **Speichern** legst Du den Vertrag an („Der Vertrag wurde angelegt."), er erscheint von selbst im Panel. Die Felder sind dieselben wie bei der Einrichtung unter Einstellungen → Geräte & Dienste, siehe [Vertraege-Anlegen](Vertraege-Anlegen).

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/new-contract-dialog.png" alt="Dialog Neuer Vertrag für Gas, Schritt 4 von 6 „Preise“: Arbeitspreis und Monatlicher Abschlag als Pflichtfelder, Grundpreis, ein eingeklappter Block Abschlag-Warnung, unten Zurück und Weiter" width="520"></p>

*Abbildung: Der Dialog „Neuer Vertrag", hier der Schritt „Preise“ der Sparte Gas.*

## Vertrag bearbeiten

**"Vertrag bearbeiten"** (Stift) öffnet bei **jeder Sparte** Schritte, schon mit den gespeicherten Werten gefüllt. **Strom, Strom HT/NT, Gas und Wasser:** Anbieter und Tarif (mit Vertragsname, Zählernummer, Marktlokations-ID und Kontaktdaten), Konditionen, Preise, Verbrauch, Darstellung und, bei Strom und Gas mit einem Preis, **Preisanpassung eintragen** (ein angekündigter neuer Arbeitspreis ab einem Datum, er wirkt auf die Prognose). **Internet, Mobilfunk, Streaming und Sonstiges:** Anbieter und Tarif, Konditionen, Kosten, Darstellung. **Versicherung:** dazu der Schritt *Versicherung* (die Art) und bei einer Kfz-Versicherung *Fahrzeug*; die Seite kommt und geht mit der gewählten Art. **Hauskosten:** der Schritt *Hauskosten* (die Art). **Leasing:** der Schritt *Kilometer*. **Kredit:** *Bank*, Konditionen, *Kredit*, Darstellung. Über die Chips oben springst Du zu jedem Schritt, **Speichern** gibt es auf jedem Schritt, **Vertrag löschen** auf dem letzten. Die Sparte lässt sich nicht ändern. Im Hintergrund läuft dasselbe Formular von „Neu konfigurieren"; ein Fehler springt zum Schritt mit dem Feld. Alles, was die Formulare enthalten, wird durch das ersetzt, was Du speicherst. Nur der **Folgevertrag** („nächsten Vertrag planen") hat weiter seinen eigenen Dialog; enthält das Formular etwas Unerwartetes, öffnet sich ebenfalls der frühere Dialog.

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/edit-contract-dialog.png" alt="Dialog Vertrag bearbeiten für Strom Haus, Schritt Preise: oben die Chips der Schritte, darunter Arbeitspreis, Grundpreis, monatlicher Abschlag und weitere Felder, unten Abbrechen, Zurück, Weiter und Speichern" width="520"></p>

*Abbildung: Der Dialog „Vertrag bearbeiten" für Strom Haus, Schritt „Preise“. „Vertrag löschen“ steht auf dem letzten Schritt.*

- Bestätigte Erinnerungen, „Benachrichtigung gesendet" und der eingefrorene Verbrauch der letzten Laufzeit bleiben erhalten. Die Kündigungs-Erinnerung beginnt nur dann neu, wenn sich das Vertragsende oder die Vorlaufzeit ändert.
- Ändert sich der Abschlag, merkt sich Tariffy das Änderungsdatum, damit die Berechnung für die Zeit davor mit dem alten Abschlag weiterläuft.
- Ein leeres optionales Feld entfernt den Wert.
- **Der Name** des Vertrags steht als erstes Feld im ersten Schritt und lässt sich ändern (leer lassen = der Name bleibt). Er ändert den Namen des Vertrags und seines Geräts; Sensoren, Entity-IDs und Vertragsdaten bleiben.
- **Pauschalverträge** (Internet, Mobilfunk, Streaming, Versicherung, Sonstiges): Im Kosten-Schritt wählst Du die **Zahlweise** (monatlich, vierteljährlich, halbjährlich, jährlich) und trägst den **Betrag pro Zahlung** ein, bei einer Versicherung also zum Beispiel den Jahresbeitrag. Tariffy rechnet intern weiter mit dem Betrag pro Monat (600 € jährlich sind 50 € im Monat); bestehende Verträge sind monatlich und bleiben unverändert. Eine Änderung nur der Zahlweise gilt nicht als Preisänderung. Steigt der Beitrag, trägst Du den neuen Betrag ein (gilt ab dem Tag des Speicherns) oder verlängerst den Vertrag.
- **Kosten bisher bei Zahlung im Voraus:** Wird nicht monatlich gezahlt, zählen die **Abbuchungen**, nicht ein monatlicher Anteil: Eine Versicherung, die kurz nach Beginn mit 896,63 € bezahlt wurde, zeigt 896,63 € bei „Kosten bisher", nach einem Jahr kommt die zweite Abbuchung dazu. Die erste Abbuchung nimmt Tariffy am **Vertragsbeginn** an; das tatsächliche Datum trägst Du im Feld **Erste Abbuchung am** ein. Die Vertragsdetails zeigen die erste und die **nächste Zahlung**. Abbuchungen nach dem Vertragsende gehören schon zur nächsten Laufzeit. Bei monatlicher Zahlweise bleibt alles wie bisher. Details: [Abschlaege-und-Kosten](Abschlaege-und-Kosten).
- Erhöhungen mitten in der Laufzeit eines Verbrauchsvertrags trägst Du hier ein (der neue Abschlag gilt ab dem Tag des Speicherns).

## Folgevertrag planen

**"Folgevertrag planen"** (Kalender-Symbol; **"Folgevertrag bearbeiten"**, wenn schon einer eingetragen ist) öffnet dasselbe Formular wie „Konfigurieren" in Home Assistant, in Schritten mit Chips oben (wie beim Bearbeiten): *Wechsel* (Wechseldatum, Vertragsende), *Neuer Tarif* (Anbieter, Tarif, Kundennummer), *Fahrzeug* (nur Kfz-Versicherung: Schadenfreiheitsklassen, Kasko, Selbstbeteiligung …), *Preise* (je nach Sparte Arbeitspreis, Grundpreis, Abschlag …) und, wenn es etwas zu übernehmen gibt (Saldo, Kündigung), *Übernahme*. Nur das **Wechseldatum** ist Pflicht (*); unter den Feldern steht, was bisher gilt. **Speichern** gibt es auf jedem Schritt. Ein leeres Wechseldatum entfernt den Plan nicht mehr, dafür gibt es den Button unten. Felder, die Du leer lässt, behalten den aktuellen Wert. Zum Wechseldatum übernimmt Home Assistant den Folgevertrag von selbst (siehe [Vertragsende-und-Wechsel](Vertragsende-und-Wechsel) und [Folgevertrag-oder-Verlaengern](Folgevertrag-oder-Verlaengern)).

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/next-contract-dialog.png" alt="Dialog Folgevertrag für Internet, Schritt Preise: oben die Chips Wechsel, Neuer Tarif, Preise und Übernahme, darunter Abschlag neu und Grundpreis neu mit dem Hinweis, was bisher gilt, unten Abbrechen, Zurück, Weiter und Speichern" width="520"></p>

*Abbildung: Der Dialog „Folgevertrag" für den Vertrag Internet, Schritt „Preise“. Das Häkchen „Kündigung als erledigt markieren“ steht auf dem Schritt „Übernahme“.*

- Ist eine Kündigungs-Erinnerung fällig, gibt es das Häkchen **"Kündigung als erledigt markieren"** (standardmäßig an). Es bestätigt die Kündigung im selben Schritt, in dem Du den Folgevertrag speicherst. Schlägt das fehl, steht dort der Hinweis, stattdessen „Kündigung bestätigen" zu benutzen.
- **"Folgevertrag entfernen"** (auf dem letzten Schritt) löscht nur den Plan, nicht den aktuellen Vertrag. Es fragt vorher nach („Den geplanten Folgevertrag entfernen? Der aktuelle Vertrag bleibt unverändert." mit **Ja, entfernen**).
- Einen Wechsel „jetzt" gibt es im Panel absichtlich nicht: Er würde den aktuellen Vertrag sofort ersetzen, obwohl der neue erst am geplanten Datum beginnt. Der Wechsel passiert zum Datum automatisch.

## Pauschalvertrag verlängern

Bei Verträgen ohne Verbrauch (Versicherung, Internet, Mobilfunk, Streaming, Sonstiges) steht in der Zeile ein Symbol **Vertrag verlängern** (zwei Pfeile im Kreis; das gilt auch für Hauskosten und Leasing). Der Dialog schlägt vor: Beginn am Tag nach dem bisherigen Ende, neues Ende ein Jahr später (bei einem Vertrag **ohne Ende**: Beginn heute, Ende leer; der Vertrag läuft nach einer Preisanpassung ohne Ende weiter), Zahlweise und Betrag wie bisher. Du trägst zum Beispiel den neuen Beitrag ein, und der Dialog zeigt sofort, um wie viel Prozent der Vertrag teurer oder günstiger wird (verglichen pro Monat). Mit **Verlängern** passiert Folgendes:

- Die bisherige Laufzeit kommt in die **Historie** (Zeitraum, Anbieter, Tarif, Abschlag, gezahlte Abschläge). So entsteht pro Jahr ein Eintrag und man sieht, wie der Beitrag steigt.
- Der Vertrag läuft mit dem neuen Beginn, Ende und Betrag weiter. Anbieter, Tarif, Kundennummer und alles andere bleiben.
- Bestätigte Kündigungs-Erinnerungen und der Zeitpunkt einer früheren Abschlagsänderung gelten nur für die alte Laufzeit und beginnen neu; die Erinnerung richtet sich nach dem neuen Ende.

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/renew-dialog.png" alt="Dialog Vertrag verlängern für Internet: Beginn, Ende, Zahlweise jährlich, Betrag pro Zahlung 432 mit dem Hinweis 10,0 Prozent günstiger, Erste Abbuchung optional" width="520"></p>

*Abbildung: „Vertrag verlängern": Bei jährlicher Zahlung von 432 € zeigt der Dialog „10,0 % günstiger (36,00 € statt 39,99 € pro Monat)".*

Verbrauchsverträge (Strom, Gas, Wasser) haben dafür den **Folgevertrag**, der am geplanten Datum von selbst übernimmt. Kredite haben statt des Verlängerns die **Anschlussfinanzierung** (dasselbe Symbol; der Dialog fragt Beginn, neue Kreditsumme, Zins, Laufzeit und Zahlweise, siehe [Vertrag-Kredit](Vertrag-Kredit)).

## Gezahlte Abschläge

Ändert der Versorger den Abschlag von sich aus, rechnet Tariffy mit dem neuen Betrag rückwirkend, solange Du nichts einträgst. Jeder Vertrag mit Abschlag (nicht der Kredit) hat deshalb den Block **Gezahlte Abschläge**. Ohne Eintrag steht dort „Noch kein Verlauf: Der aktuelle Abschlag gilt für die ganze Laufzeit.", danach eine Zeile „Ab <Datum>" je Änderung, die letzte mit „aktuell". Du trägst ein, **was ab wann gezahlt wurde**, zum Beispiel bei Gas Monat 1–7 178 €, Monat 8 174,41 €, Monat 9–11 215 €:

| Monat | Abschlag |
|-------|----------|
| März bis Juli | 178,00 € |
| August | 174,41 € |
| September bis heute | 215,00 € |

- Der Dialog „Gezahlte Abschläge" öffnet sich mit **Gezahlte Abschläge eintragen** (später heißt der Button **Abschläge bearbeiten**; bei Streaming und Hauskosten „Gezahlte Beträge eintragen" und „Beträge bearbeiten") und hat **ein Feld je Zahlung der Laufzeit**, passend zur **Zahlweise**: bei monatlicher Zahlung ein Feld je Monat, bei vierteljährlicher vier im Jahr, bei halbjährlicher zwei, bei jährlicher eines. Bei Zahlungen, die nicht monatlich sind, steht das Datum der Abbuchung vor dem Feld, und Du gibst den Betrag **je Zahlung** ein. Zahlungen, die **noch nicht fällig waren, sind gesperrt** und zeigen den aktuellen Abschlag. Hat der Vertrag kein Ende, stehen die Zahlungen bis heute da. Speichern gilt für alle Zahlungen zusammen.
- Eine Änderung gilt **auch für die folgenden Zahlungen, die noch denselben Betrag haben**: Du trägst 178 im März ein, 174,41 im August und 215 im September; mehr ist nicht zu tun. Ein leeres Feld übernimmt den Betrag der Zahlung davor.
- Die **letzte Zahlung ist der aktuelle Abschlag**: Tariffy übernimmt ihren Betrag als Abschlag des Vertrags. Der Vertrag braucht einen Beginn.
- Gespeichert werden nur die Zahlungen, bei denen sich der Betrag ändert (höchstens 60).
- Mit dem Verlauf rechnen **Saldo heute**, die Prognose **Zum Vertragsende** und der **Empfohlene Abschlag** mit den Beträgen, die wirklich galten. Ohne Zeilen gilt wie bisher der aktuelle Abschlag.
- Mit **Änderung planen** (später **Geplante Änderung bearbeiten**) trägst Du eine **künftige** Änderung ein, zum Beispiel eine vom Anbieter angekündigte Preiserhöhung: den **Tag** und den neuen **Betrag je Zahlung**. Der Tag muss in der Zukunft und vor dem Vertragsende liegen. Bis dahin ändert sich nichts, am Tag übernimmt Tariffy den Betrag von selbst, die Zahlungen davor behalten den alten. Im Block steht die Änderung mit „geplant"; **Plan entfernen** im Dialog nimmt sie zurück.
- Beim **Verlängern** eines Pauschalvertrags und bei einem **Tarifwechsel** beginnt die neue Laufzeit ohne den alten Verlauf; die alte Laufzeit steht mit ihren Werten in der Historie.

Die Rechenregeln stehen in [Abschlagsverlauf-und-Einmalposten](Abschlagsverlauf-und-Einmalposten).

## Einmalposten

Jeder Vertrag hat in den Details den Block **Einmalposten**. Dort trägst Du einmalige Beträge ein, die nicht zum Abschlag gehören, mit **Bezeichnung**, **Betrag** und **Datum** (das Datum ist freiwillig):

- ein **positiver** Betrag ist eine **Gutschrift**, zum Beispiel ein Wechselbonus,
- ein **negativer** Betrag ist eine **Rechnung**, zum Beispiel das Honorar eines Maklers.

Mit **Posten hinzufügen** legst Du einen Posten an, der Stift in der Zeile bearbeitet ihn (dort lässt er sich mit **Posten löschen** und der Rückfrage „Ja, löschen" auch entfernen). Ab zwei Posten zeigt die Zeile **Summe über alle Laufzeiten** unter den Posten die Summe. Ein Posten mit einem Datum vor dem Beginn der laufenden Laufzeit trägt den Zusatz „frühere Laufzeit“; er zählt nur in den Kosten über alle Laufzeiten, nicht im Saldo des laufenden Vertrags. Ein Posten zählt ab seinem Datum (ohne Datum sofort). Er verändert den **Saldo heute** und die **Kosten gesamt** über alle Laufzeiten: ein Bonus senkt die Kosten, eine Rechnung erhöht sie. **Die Prognose Zum Vertragsende und die Warnung bei zu niedrigem Abschlag hängen weiter nur vom Verbrauch ab**, außer bei einem Posten mit dem Häkchen **In der Prognose berücksichtigen** im Dialog: Der Posten trägt dann den Zusatz „In der Prognose berücksichtigt" und zählt auch in der Prognose (gedacht für ein mitgenommenes Guthaben oder eine Nachzahlung, siehe [Abschlagsverlauf-und-Einmalposten](Abschlagsverlauf-und-Einmalposten)). Die Einmalposten gelten für jede Art von Vertrag, bleiben beim Verlängern und beim Tarifwechsel erhalten und stehen in der Sicherung. Bei der Sparte Streaming erscheint der Block nicht, solange der Vertrag keine Einmalposten hat. Das Feld **Neukundenbonus** im Vertragsformular bleibt wie es war und wird nur angezeigt.

## Preisverlauf (Vorschau)

Bei **Strom, Strom HT/NT, Gas und Wasser** gibt es in den Details den eingeklappten Block **Preisverlauf**. Dort hältst Du fest, **ab wann sich ein Preis ändert**, zum Beispiel eine vom Anbieter angekündigte Erhöhung zum 1. Januar. Ohne Einträge steht dort „Noch nichts eingetragen: Es gilt der aktuelle Preis.“ und es ändert sich nichts.

Mit **Preis ab Datum eintragen** öffnet sich ein Dialog: **Gilt ab** (der Tag, auch in der Zukunft) und die Preise, die sich ändern (Arbeitspreis, bei HT/NT auch Niedertarif, bei Wasser auch der Abwasserpreis, und der Grundpreis). **Leere Felder bleiben unverändert.** Jeder Tag gilt nur einmal, höchstens 40 Einträge. Der Stift in der Zeile bearbeitet einen Eintrag, dort lässt er sich auch löschen. Ein Eintrag mit einem Tag in der Zukunft trägt den Zusatz „geplant“. Nur Administratoren tragen ein.

> **So wird gerechnet:** Die **Kosten bisher** teilen die Laufzeit an jedem Eintrag und rechnen jeden Zeitraum mit dem Preis, der damals galt (Verbrauch aus der Statistik des Zählers, Grundpreis je Zeitraum). **Vor dem ersten Eintrag gilt der Preis des Vertrags**, trage den früheren Preis also ab Vertragsbeginn mit ein, zum Beispiel „ab 01.01.2026: 0,30“ und „ab 01.06.2026: 0,35“. Der Saldo bisher folgt den neuen Kosten. Einträge mit einem Tag in der Zukunft ändern die **Kosten bisher** noch nicht. Bei Börsenpreis-Tarifen, Staffelpreisen, Tag/Nacht-Tarif, Wasser mit Außenzählern, manuellem Startwert oder fehlender Zählerstatistik rechnet Tariffy wie bisher mit dem aktuellen Preis; der Block sagt dann „Für diesen Vertrag noch nicht berechenbar“. **Prognose und Abschlag-Empfehlung nutzen den Verlauf ebenfalls:** der Rest der Laufzeit teilt sich an jedem Eintrag, jedes Stück rechnet mit dem Preis, der dann gilt (auch der Grundpreis), der erwartete Verbrauch kommt wie bisher aus der gewählten Prognose-Methode. Ein im Vertrag eingetragener „Preis ab Datum“ (Preisanpassung) zählt dabei wie ein Eintrag des Verlaufs; steht für denselben Tag ein Eintrag im Verlauf, gilt dieser. Einträge nach dem Ende der Laufzeit ändern nichts. Ist der Verlauf für den Vertrag nicht eindeutig anwendbar (siehe oben, bei HT/NT und Wasser auch mit der Prognose-Methode „Historie“), bleibt die Prognose wie bisher. Rückwirkende Einträge ändern auch die Kosten der Vergangenheit. Der Preisverlauf gehört zur Laufzeit: Beim Tarifwechsel beginnt er neu, beim Bearbeiten bleibt er erhalten, und er steht in der Sicherung.

## Außenzähler

Beim **Wasser** gibt es in den Details den Block **Außenzähler**. Er erfasst Wasser, das nicht in die Kanalisation fließt (Garten, Pool, Bewässerung): Sein Verbrauch ist im Hauptzähler enthalten und wird ohne Abwasser berechnet. Jede Zeile zeigt Name, Sensor sowie Verbrauch und Kosten („12,0 m³ · 23,40 €"). Mit **Außenzähler hinzufügen** legst Du einen an, der Stift in der Zeile bearbeitet ihn.

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/outdoor-meters-layout.png" alt="Details des Vertrags Wasser: Blöcke Vertrag, Preise, Verbrauch, Einmalposten und Gezahlte Abschläge nebeneinander, darunter der Block Außenzähler mit dem Zähler Garten und dem Button Außenzähler hinzufügen" width="100%"></p>

*Abbildung: Die Details des Vertrags Wasser mit dem Block Außenzähler (Zähler „Garten", 12,0 m³ · 23,40 €).*

Im Dialog trägst Du **Name**, **Verbrauchssensor** (ein Sensor, nicht der Hauptzähler), einen **Startwert** (freiwillig) und einen **Eigenen Preis je Einheit** (freiwillig) ein. Es sind höchstens 10 Außenzähler möglich; Löschen geht im Bearbeiten-Dialog mit **Zähler löschen** und der Rückfrage „Ja, löschen". Mehr dazu in [Vertrag-Wasser](Vertrag-Wasser).

## Archivieren

Ein Vertrag, dessen Ende vorbei ist und für den kein Folgevertrag geplant ist, bekommt das Badge **Abgelaufen**. In den Details steht der Button **Archivieren** (mit Rückfrage „Ja, archivieren"). Danach verschwindet der Vertrag aus Übersicht, Kosten und Verträgen und aus den Summen, steht in der **Historie**, und seine Erinnerungen und Warnungen sind aus. Es wird nichts gelöscht; mit **Zurückholen** in der Historie ist er wieder da. Nichts wird von allein archiviert. Mehr in [Panel-Historie](Panel-Historie) und [Archiv-und-Historie](Archiv-und-Historie).

## Vertrag löschen

**"Vertrag löschen"** steht im Bearbeiten-Dialog. Weil das nicht rückgängig zu machen ist, erscheint im Dialog die Frage „Den Vertrag ... endgültig löschen? Das lässt sich nicht rückgängig machen. Zur Bestätigung den Namen eintippen." mit einem Eingabefeld. Der Button **"Endgültig löschen"** wird erst aktiv, wenn Du den **Namen des Vertrags** eintippst.

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/delete-contract-dialog.png" alt="Löschabfrage im Dialog Vertrag bearbeiten für Strom Haus: Hinweis zum endgültigen Löschen, Eingabefeld für den Namen, in das erst Strom getippt ist, und der noch ausgegraute Button Endgültig löschen" width="520"></p>

*Abbildung: Die Löschabfrage. Solange der Name nicht stimmt (hier erst „Strom" statt „Strom Haus"), bleibt „Endgültig löschen" gesperrt.*

- Sensoren, Buttons und Gerät des Vertrags werden entfernt, ebenso offene Benachrichtigungen zu Kündigung und Abschlag. Die Langzeit-Statistiken, die Home Assistant schon aufgezeichnet hat, bleiben in der Datenbank. Sie lassen sich in den Entwicklerwerkzeugen unter Statistiken entfernen.
- Tariffy merkt sich den gelöschten Vertrag **30 Tage** und bietet ihn im Tab **Einstellungen** im Bereich **Sicherung** zum Zurückholen an ([Panel-Sicherung](Panel-Sicherung)).
- Löschst Du den **letzten** Vertrag, verschwindet das Panel aus der Seitenleiste. Einen neuen Vertrag legst Du dann unter Einstellungen → Geräte & Dienste → Tariffy → Hinzufügen an.

## Beispiel: Einmalposten eintragen

Du hast beim Vertrag **Strom Haus** noch eine Gebühr von 12,50 € zu verbuchen. In den Beispieldaten stehen dort schon der Wechselbonus (+80,00 €, 15.01.2026) und das Honorar Makler (−25,00 €, 20.01.2026), die Zeile **Summe über alle Laufzeiten** zeigt +55,00 €.

1. Tab **Verträge**, Zeile **Strom Haus** aufklappen (Klick auf die Zeile oder den Pfeil).
2. Im Block **Einmalposten** auf **Posten hinzufügen** klicken.
3. Im Dialog „Einmalposten hinzufügen" bei **Bezeichnung** „Gebühr" eintragen, bei **Betrag (+ Gutschrift, − Rechnung)** „-12,5", das **Datum** nach Wunsch; das Häkchen **In der Prognose berücksichtigen** bleibt aus.
4. **Speichern**.

Danach steht der Posten in der Liste, und **Summe über alle Laufzeiten** zeigt +42,50 € (55,00 € − 12,50 €). Rechnerisch sinkt auch **Saldo heute** von −206,24 € auf −218,74 €, denn der Posten zählt ab seinem Datum im Saldo. Die Prognose **Zum Vertragsende** (−495 €) und der empfohlene Abschlag (127,66 €) ändern sich nicht, weil sie nur vom Verbrauch abhängen.

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/once-dialog.png" alt="Dialog Einmalposten hinzufügen für Strom Haus: Bezeichnung Gebühr, Betrag minus 12,5, Datum leer, Buttons Speichern und Abbrechen" width="520"></p>

*Abbildung: Der Dialog „Einmalposten hinzufügen" mit dem Beispiel „Gebühr", −12,5.*

## Auf dem Handy

Auf dem Handy bleiben die Symbole rechts in der Zeile, Name, Anbieter und Kennzeichnung brechen um, und die Details-Blöcke klappen untereinander auf. Die Leiste mit Sortierung und Gruppierung ist schmaler als der Bildschirm, **Neuer Vertrag** steht darunter. Alles andere funktioniert wie am Desktop.

<table align="center"><tr><td align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/mobile-contracts.png" alt="Tab Verträge auf dem Handy: oben der Button Neuer Vertrag, darunter die Verträge als Karten mit den Symbolen Verlängern, Folgevertrag, Bearbeiten und Pfeil (dunkles Design)" width="300"><br><sub>Dunkel</sub></td><td align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/mobile-contracts-light.png" alt="Tab Verträge auf dem Handy: oben der Button Neuer Vertrag, darunter die Verträge als Karten mit den Symbolen Verlängern, Folgevertrag, Bearbeiten und Pfeil (helles Design)" width="300"><br><sub>Hell</sub></td></tr></table>

*Abbildung: Der Tab Verträge auf dem Handy (dunkel und hell).*

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/list-390.png" alt="Tab Verträge bei 390 Pixel Breite: Neuer Vertrag oben, jede Karte mit Kennzeichnung, Saldo und den Symbolen Verlängern, Folgevertrag, Bearbeiten und Pfeil" width="300"></p>

*Abbildung: Dieselbe Liste bei 390 Pixel Breite.*

## Fehler und Hinweise

Schlägt eine Aktion fehl, erscheint die Fehlermeldung in Rot unter den Buttons der Zeile. In einem Dialog heißt sie beim Speichern „Speichern fehlgeschlagen: ..." und beim Löschen „Löschen fehlgeschlagen: ...".

| Meldung oder Problem | Lösung |
|---|---|
| „Das Formular konnte nicht geladen werden: ..." | Home Assistant war kurz nicht erreichbar oder der Vertrag ist gerade nicht geladen. Dialog schließen und neu öffnen. |
| „Dieses Formular enthält Felder, die die Karte noch nicht anzeigen kann. Bitte die Einrichtung von Home Assistant benutzen." | Den Vertrag unter Einstellungen → Geräte & Dienste → Tariffy bearbeiten. |
| Keine Buttons oder Symbole zu sehen | Die Aktionen gibt es nur für Administratoren ([Panel-Rechte-und-Design](Panel-Rechte-und-Design)). |
| Alte Oberfläche, Buttons fehlen | Seite hart neu laden (Strg+F5). |

## Siehe auch

- [Panel-Uebersicht](Panel-Uebersicht) und [Panel-Kosten](Panel-Kosten): die Ansichten ohne Aktionen.
- [Panel-Historie](Panel-Historie): frühere Laufzeiten, Archiv, alte Verträge von Hand eintragen.
- [Panel-Sicherung](Panel-Sicherung): der Bereich Sicherung im Tab Einstellungen, gelöschte Verträge zurückholen.
- [Vertraege-Anlegen](Vertraege-Anlegen): die Felder beim Anlegen.
- [Abschlaege-und-Kosten](Abschlaege-und-Kosten), [Abschlagsverlauf-und-Einmalposten](Abschlagsverlauf-und-Einmalposten), [Vertragsende-und-Wechsel](Vertragsende-und-Wechsel), [Folgevertrag-oder-Verlaengern](Folgevertrag-oder-Verlaengern): die Hintergründe zu den Aktionen.
