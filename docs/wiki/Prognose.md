🇩🇪 Deutsch · [🇬🇧 English](EN-Forecast)

# Prognose

Diese Seite zeigt auf einen Blick, wie Tariffy den Verbrauch und die Kosten bis zum Vertragsende vorhersagt, welche Methoden es gibt, was bei fehlenden Daten passiert und wie Du die Monatsliste und eine Preisänderung innerhalb der Laufzeit nutzt. Die Rechnung im Detail steht auf [Abschläge und Kosten](Abschlaege-und-Kosten#prognose-aus-der-zähler-historie-optional).

**Inhalt:**
- [Die Methoden](#die-methoden)
- [Was sich nie ändert](#was-sich-nie-ändert)
- [Rückfall auf linear](#rückfall-auf-linear)
- [Monatsliste](#monatsliste)
- [Preisänderung innerhalb der Laufzeit](#preisänderung-innerhalb-der-laufzeit)
- [Wo Du es siehst](#wo-du-es-siehst)

## Die Methoden

Die Methode stellst Du im Vertragsformular bei **Prognose-Methode** ein (Strom, Strom mit Hoch-/Niedertarif, Gas, Wasser). Ohne Auswahl gilt **Linear**.

| Methode | Was sie tut | Braucht |
|---|---|---|
| **Linear** (Voreinstellung) | Rechnet den bisherigen Verbrauch gleichmäßig auf die Laufzeit hoch. | Nichts. |
| **Aus der Zähler-Historie des Vorjahres** | Nimmt den Rest der Laufzeit aus demselben Zeitraum des Vorjahres, skaliert danach, wie viel Du jetzt gegenüber damals verbrauchst. | Langzeitstatistik des Verbrauchssensors. |
| **Mittel der letzten zwei / drei Jahre** | Wie oben, über mehrere Vorjahre gemittelt. | Statistik der Vorjahre (Jahre ohne vollständige Statistik zählen nicht). |
| **Jahresverbrauch mit Monatsprofil** | Verteilt den eingetragenen Jahresverbrauch nach einem Profil auf die Monate. | Das Feld **Jahresverbrauch**; keine Statistik. |

Ein Beispiel für Strom: Bis zum 1. Juli hast Du 1.800 kWh verbraucht, im Vorjahr waren es im selben Zeitraum 1.200 kWh und danach 800 kWh. Linear ergibt 3.620 kWh für die ganze Laufzeit. Aus der Historie ergibt sich 1.800 + 800 × 1,3 = 2.840 kWh, weil das Vorjahr zeigt, dass der Verbrauch im zweiten Halbjahr deutlich niedriger war.

## Was sich nie ändert

- **Ohne gewählte Methode** bleibt alles wie bisher: dieselben Zahlen, dieselben Sensoren, dieselben Attribute.
- **Kosten bisher**, **Verbrauch bisher** und der **Saldo heute** hängen nie von der Prognose ab; nur die Zahlen zum Vertragsende und der **Abschlag (Anpassung empfohlen)** tun es.
- Mit **PV-Autarkie** gilt die PV-Autarkie, nicht diese Methoden.

## Rückfall auf linear

Fehlt etwas, rechnet Tariffy **automatisch linear** und bricht nie ab:

| Situation | Ergebnis |
|---|---|
| Keine oder unvollständige Statistik für das Vorjahr | Linear. Beim Mittel zählen nur die Jahre mit vollständiger Statistik; mit einem Jahr entspricht es der einfachen Historie. |
| Zähler jünger als ein Jahr, im Vorjahr nichts gezählt | Linear. |
| Laufzeit über ein Jahr oder ohne Ende und älter als ein Jahr | Linear. |
| Monatsprofil ohne **Jahresverbrauch** | Linear. |
| Monatsprofil bei Hoch-/Niedertarif oder Wasser mit Außenzählern | Linear. |
| Hoch-/Niedertarif: ein Register ohne Statistik | Linear. |

Welche Methode wirklich gerechnet hat, steht im Attribut `prognose_methode_verwendet`.

## Monatsliste

Mit einer gewählten Methode (oder einer Preisänderung) bekommt der Sensor **Guthaben/Nachzahlung zum Vertragsende** das Attribut `prognose_monate`: für jeden Monat der **Restlaufzeit** der erwartete Verbrauch (in der Einheit Deines Zählers) und die **Arbeitskosten** (ohne Grundpreis). Der laufende Monat zählt ab heute. Das Attribut `prognose_verteilung` nennt, wie der Rest auf die Monate verteilt wurde: `historie` (nach dem Verlauf des Vorjahres), `profil` (nach dem Monatsprofil) oder `linear` (nach Tagen, auch als Rückfall, wenn für einzelne Monate keine Statistik da ist). Das Attribut ist die Basis für Diagramme, zum Beispiel mit einer ApexCharts-Karte.

## Preisänderung innerhalb der Laufzeit

Steht eine Preisänderung mitten in der Laufzeit fest (Preisanpassung des Versorgers), trägst Du im Vertragsformular **Preisänderung während der Laufzeit: ab** und **Neuer Arbeitspreis** ein, beide zusammen. Tariffy teilt die Prognose an diesem Tag: Der Verbrauch davor wird zum alten, der danach zum neuen Preis gerechnet. Die Kosten zum Vertragsende nutzen den daraus entstehenden **Durchschnittspreis**; er steht im Attribut `prognose_preiswechsel` (`datum`, `arbeitspreis_neu`, `arbeitspreis_gemischt`). Die Monatsliste teilt den Monat des Wechsels am Wechseltag.

Das gilt für **Strom und Gas mit einem Preis**. Es gilt nicht bei Staffelpreisen, dynamischem Tarif, Hoch-/Niedertarif, Wasser und PV-Autarkie, und nicht, wenn das Datum schon vorbei oder nach dem Vertragsende liegt; dort wird es ignoriert. **Kosten bisher** rechnen weiter mit dem aktuellen Preis. Nach dem Wechsel trägst Du den neuen Preis einfach als Arbeitspreis ein.

## Vertrag ohne Ende, älter als ein Jahr

Hat ein Vertrag **kein Vertragsende** und läuft schon **länger als ein Jahr**, ist der Verbrauch bisher größer als ein Jahresverbrauch. Tariffy rechnet dann nicht mehr mit dem Mittel seit Vertragsbeginn (das verzerrt die Jahreszeiten), sondern nimmt den **echten Verbrauch der letzten 365 Tage** (bis gestern) aus der Langzeitstatistik des Verbrauchssensors. Bei Hoch-/Niedertarif zählen beide Register. Fehlt die Statistik oder wurde nichts gezählt, bleibt es bei der bisherigen Rechnung. Mit PV-Autarkie und bei Verträgen mit Ende ändert sich nichts. Für die **Abschlagsempfehlung** gibt es bei einem solchen Vertrag nach dem ersten Jahr keine Restlaufzeit mehr, auf die sich der Unterschied verteilen ließe. Tariffy empfiehlt dann den Abschlag, der zu den **Kosten eines Jahres** passt (Kosten der letzten 365 Tage durch 12). Im ersten Jahr bleibt es bei der Rechnung bis zum Ende des Vertragsjahres; in den letzten Wochen davor nennt das Panel den Betrag für das nächste Jahr. Das Panel nennt diesen Wert dann **„Letzte 365 Tage“** (ein rollierendes Jahr) statt „Hochgerechnet auf die Laufzeit“; „Verbrauch bisher“ bleibt der Verbrauch seit dem Vertragsbeginn und ist deshalb größer.

## Wo Du es siehst

- Im **Panel** im Tab **Verträge** in den Details des Vertrags: der Block **Prognose der Restlaufzeit** mit Methode, Verteilung, Preisänderung und den Monaten.
- Als **Attribute** am Sensor **Guthaben/Nachzahlung zum Vertragsende** (siehe [Sensoren Referenz](Sensoren-Referenz)).
