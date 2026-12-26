🇩🇪 Deutsch · [🇬🇧 English](EN-Tax)

# Panel: Steuer

Der Tab **Steuer** sammelt für ein Kalenderjahr, was Du selbst als steuerrelevant markiert hast, sortiert nach **Themen** wie „Handwerkerleistungen“, „Versicherungen“ oder „Arbeitsmittel“. So findest Du im Januar auf einer Seite alles für die Steuererklärung.

> **Wichtig:** Tariffy gibt keine Steuerberatung und kennt keine Steuerregeln. Es rechnet nichts nach und prüft nichts, es sammelt und sortiert nur, was Du einträgst. Was absetzbar ist, entscheidest Du (oder Dein Steuerprogramm).

**Inhalt:**
- [Wer den Tab sieht](#wer-den-tab-sieht)
- [Einmalposten mit Thema](#einmalposten-mit-thema)
- [Verträge markieren](#verträge-markieren)
- [Was im Tab steht](#was-im-tab-steht)
- [Siehe auch](#siehe-auch)

## Wer den Tab sieht

Nur **Administratoren**. Thema, absetzbarer Anteil und Beleg gehen nie an andere Benutzer und erscheinen nie als Sensor oder Attribut. Auch in der Diagnose sind sie geschwärzt.

## Einmalposten mit Thema

Im Dialog eines [Einmalpostens](Abschlagsverlauf-und-Einmalposten) gibt es vier freiwillige Felder:

- **Thema für die Steuer:** ein freier Text. Ohne Thema erscheint der Posten nicht im Tab.
- **Davon absetzbar** und **Absetzbar in:** ein Betrag in € oder ein Prozentsatz (0 bis 100). Ohne Angabe zählt der volle Betrag.
- **Beleg:** nur ein Text, zum Beispiel der Dateiname der Rechnung. Es gibt keinen Upload.

Eine Rechnung (negativer Betrag) zählt als Kosten, eine Gutschrift mindert sie. Ein Posten ohne **Datum** hat kein Jahr und erscheint nicht; der Tab weist darauf hin.

## Verträge markieren

Im Tab **Steuer** steht unten die Liste **Verträge**. Der Stift öffnet den Dialog **Vertrag für die Steuer markieren**:

- **Thema:** leer lassen heißt „nicht steuerrelevant“. Ein leeres Thema entfernt eine Markierung wieder.
- **Absetzbar (% der gezahlten Beträge):** Standard 100.

Als Kosten eines Vertrags im Jahr zählt, **was in diesem Kalenderjahr tatsächlich gezahlt wurde**:

| Vertragsart | Betrag im Kalenderjahr |
| --- | --- |
| Internet, Versicherung, Streaming, Hauskosten und andere Pauschalverträge | die Zahlungen des Jahres am Zahltag (wie „Kosten bisher“), nur bis heute |
| Strom, Gas, Wasser | die gezahlten Abschläge des Jahres (wie „Abschläge gezahlt“), nur bis heute |
| Frühere Laufzeiten | der gezahlte Betrag der Laufzeit, anteilig nach Tagen auf die Kalenderjahre verteilt |

Strom ohne Abschlag (monatliche Abrechnung) hat keinen Betrag und erscheint nicht. **Kredit, Leasing und Einspeisung** lassen sich noch nicht markieren. Die Markierung gehört zum Vertrag: Sie bleibt beim Bearbeiten und bei einem Folgevertrag erhalten. An den Zahlen und Sensoren des Vertrags ändert sie nichts.

## Was im Tab steht

Oben wählst Du das **Jahr**. Darunter steht je Thema eine Karte mit der Summe, dem absetzbaren Teil und den einzelnen Positionen (Einmalposten mit Datum und Beleg, Verträge mit ihrem Prozentsatz). Der Stift an einer Position öffnet den Dialog. Unten steht die **Summe absetzbar** des Jahres.

## Siehe auch

- [Abschlagsverlauf und Einmalposten](Abschlagsverlauf-und-Einmalposten): Einmalposten anlegen.
- [Panel: Rechte und Design](Panel-Rechte-und-Design): wer was sieht.
