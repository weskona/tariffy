# Changelog

Alle Änderungen der Karte. Format nach [Keep a Changelog](https://keepachangelog.com/de/1.1.0/), Versionen nach [SemVer](https://semver.org/lang/de/). Jede Version hat ein Git-Tag `vX.Y.Z`.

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
