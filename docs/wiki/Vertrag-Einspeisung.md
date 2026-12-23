🇩🇪 Deutsch · [🇬🇧 English](EN-Contract-Feed-In)

# Vertrag: Einspeisung

Die Sparte **Einspeisung** verfolgt die **Einspeisevergütung** deiner Solaranlage: Wie viel kWh hast Du eingespeist, was bekommst Du dafür und was bleibt nach dem Messstellenbetrieb übrig. Sie ist eine **Einnahme**, keine Kostenposition: Sie zählt nicht in die Kosten der anderen Verträge.

**Inhalt:**
- [Was die Einspeisung kann](#was-die-einspeisung-kann)
- [Schritt für Schritt](#schritt-für-schritt)
- [Vorzeichen](#vorzeichen)
- [Vergütungssatz aus einem Sensor](#vergütungssatz-aus-einem-sensor)
- [Jahreswechsel](#jahreswechsel)
- [Siehe auch](#siehe-auch)

## Was die Einspeisung kann

- **Ein Zähler, ein Satz:** Du wählst den Sensor mit der eingespeisten Energie (kWh, zählend) und den Vergütungssatz in €/kWh. Mehr braucht ein einfacher Einspeisevertrag nicht.
- **Zwei Stufen (optional):** Mit **Anlagengröße (kWp)**, **Grenze der ersten Stufe (kWp)** und **Satz der zweiten Stufe** rechnet Tariffy mit dem nach kWp gewichteten Satz.
- **Messstellenbetrieb (optional):** Kosten je Tag (€), werden von der Vergütung abgezogen.
- **Abrechnungsjahr:** **Kalenderjahr** (Standard) oder **Vertragsjahr**.
- **Prognose:** Die Einspeisung des ganzen Jahres wird nach dem Anteil des Vorjahres geschätzt, sonst linear (erst nach 14 Tagen).
- **Zählerschutz:** Zähler-Resets, ein nicht erreichbarer Sensor (es gelten die Langzeitstatistiken) und unmögliche Sprünge (mehr als Anlagengröße × 24 h × Tage) werden abgefangen; dann steht ein Hinweis in der Karte.

## Schritt für Schritt

1. Im Panel **Neuer Vertrag**, Sparte **Einspeisung**.
2. **Anbieter** (Netzbetreiber), **Tarif**, **Vertragsbeginn** und **Vertragsende** (die festgeschriebene Laufzeit, zum Beispiel 20 Jahre).
3. **Vergütung:** Einspeise-Sensor und Satz. Gibt es genau einen Strom-Vertrag mit **Einspeisevergütung**, ist der Satz vorgefüllt (nur eine Kopie).
4. **Abrechnung:** Messstellenbetrieb, **Ohne Abschlag** oder Abschlag, **Saldo ins nächste Jahr übernehmen**.

## Vorzeichen

**Plus** heißt: Du bekommst Geld. **Minus** heißt: Du musst zahlen (zum Beispiel, wenn der Messstellenbetrieb die Vergütung übersteigt).

## Vergütungssatz aus einem Sensor

Der Satz kann aus einem Sensor kommen (zum Beispiel bei einer Direktvermarktung). Ein ungültiger Wert (nicht verfügbar, unbekannt, leer, keine Zahl, negativ oder über 1 €/kWh) wird verworfen. Dann gilt der **zuletzt gültige Wert**, sonst der **feste Satz**, sonst ist er **unbekannt** (die Werte sind dann leer, nie 0) und die Karte weist darauf hin.

## Jahresablesung

Meist rechnet der Netzbetreiber nicht bis zum 31.12. ab, sondern bis zum **Zählerstand vom Ablesetag** (im Dezember, jedes Jahr ein anderer Tag). Was danach bis zum 31.12. eingespeist wird, gehört ins **nächste** Abrechnungsjahr. Trage deshalb die **Jahresablesung** ein:

1. Im Panel den Vertrag öffnen und unter **Jahresablesung** auf **Jahresablesung eintragen** klicken (oder in Home Assistant am Vertrag auf **Konfigurieren**).
2. **Tag der Ablesung** (vorgefüllt mit heute) und den gemeldeten **Zählerstand in kWh** eintragen. Der Zählerstand ist mit dem Wert des Einspeise-Sensors vorgefüllt, bitte mit dem Zähler vergleichen.
3. Das Abrechnungsjahr endet jetzt an diesem Tag (Vergütung und Messstellenbetrieb bis zum Ablesetag), kommt in die Historie, und das neue Jahr beginnt am Tag danach mit dem Ablesestand.

Ab dem 1. Dezember zeigt die Karte **Jahresablesung fällig**, solange nichts eingetragen ist (es gibt keine Benachrichtigung). Ohne Eintrag gilt der automatische Abschluss zum 31.12. Trägst Du die Ablesung erst nach dem Jahreswechsel ein (zum Beispiel im Januar), korrigiert Tariffy das schon abgeschlossene Jahr und den Anfang des neuen Jahres. Der Tag muss im Abrechnungsjahr und darf nicht in der Zukunft liegen; der Zählerstand darf nicht negativ sein. Mit demselben Dialog kannst Du den Eintrag ändern oder löschen.

**Nachträglich für ein gebuchtes Jahr:** Trägst Du die Ablesung für ein schon gebuchtes Jahr nachträglich ein (zum Beispiel über den Stift bei „Frühere Abrechnungsjahre“), rechnet Tariffy dieses Jahr aus Deinem Stand neu (Menge, Vergütung, Saldo). Jahre mit Werten laut Abrechnung des Netzbetreibers werden nie überschrieben.

**Zähler und Sensor weichen ab:** Maßgeblich ist immer der Stand des Netzbetreibers, der Sensor misst am Wechselrichter und ist nur eine Gegenprobe (1–2 % Abweichung sind normal). Im Dialog siehst Du beim Eintippen den Sensorstand am gewählten Tag und die Abweichung. Bis max(50 kWh, 3 %) wird einfach Dein Stand gespeichert. Bei größerer Abweichung fragt Tariffy mit den Zahlen nach, und Du speicherst mit **Trotzdem speichern**. Gerechnet wird mit Deinem Stand: Menge des Jahres = gemeldeter Stand − Stand zum Jahresanfang, das Folgejahr startet beim gemeldeten Stand. Unter jedem früheren Abrechnungsjahr und in der Kachel steht, wie der Sensor vom Zähler abweicht (nur Anzeige).

## Vorjahre aus der Sensor-Historie berechnen

Hast Du den Vertrag erst später in Tariffy angelegt, fehlen die früheren Abrechnungsjahre. In der Historie (und im Block **Frühere Abrechnungsjahre**) findest Du als Admin die Schaltfläche **Vorjahre aus der Sensor-Historie berechnen**. Du siehst zuerst eine **Vorschau**, gespeichert wird erst mit **N Jahre übernehmen**:

- Aus den Langzeitstatistiken des Einspeisezählers rechnet Tariffy für jedes Abrechnungsjahr seit Vertragsbeginn bis zum Vorjahr die eingespeiste Menge (reset-sicher).
- Die Vergütung nutzt den **aktuellen** abgesicherten Satz, der Messstellenbetrieb gilt bis zum Jahresende. Die Abschläge sind unbekannt und bleiben leer; der Saldo ist Vergütung minus Messstellenbetrieb.
- Jahre, für die der Zähler keine Statistik hat, sind gesperrt (**keine Statistik**). Beginnt die Statistik mitten im ersten Jahr, rechnet Tariffy ab diesem Tag und zeigt **(ab 02.03.)**.
- Übernommene Jahre sind mit **berechnet** gekennzeichnet. Vorhandene Jahre (automatisch abgeschlossen oder abgelesen) werden **nie** überschrieben oder doppelt angelegt; die Funktion kann beliebig oft laufen.

### Ablesetag für ein früheres Jahr nachtragen

Neben jedem Jahr der Historie steht der Stift **✎**. Er öffnet **Jahresablesung \<Jahr\>** mit Ablesetag und Zählerstand. Der Stand wird aus der Sensor-Historie für den gewählten Tag vorgeschlagen; vergleiche ihn mit dem gemeldeten Stand. Mit dem Speichern endet das Jahr am Ablesetag (Kennzeichnung **abgelesen 04.12.2025**), das Folgejahr beginnt am Tag danach und alle folgenden Jahre werden passend neu berechnet. Der Tag muss im Abrechnungsjahr und darf nicht in der Zukunft liegen; der Stand darf nicht unter dem Stand am Jahresanfang und nicht über dem Stand des Folgejahres liegen.

## Korrekturen und Zusätze (1.36.0-rc.2)

- **Ende und Mindestlaufzeit sind optional.** Ohne Ende läuft der Vertrag unbefristet; Restlaufzeit und Erinnerung gibt es dann nicht.
- **Abschlag ab Datum:** Ändert sich dein Abschlag, trage ihn mit Datum ein. Jahresabschluss und Vorjahre-Vorschau rechnen je Jahr mit dem damals gültigen Abschlag.
- **Jahresabrechnung:** Der Stift ✎ je Jahr öffnet einen Dialog für Ablesetag, Zählerstand, eingespeiste kWh, Vergütung, Messstellenbetrieb und ausgezahlte Abschläge laut Abrechnung. Leere Felder bleiben berechnet. Das Jahr ist als „laut Abrechnung“ gekennzeichnet, wird nie automatisch überschrieben und lässt sich zurücksetzen.
- **Erstes Vorjahr:** Mit gesetztem Startwert gilt Stand am Jahresende minus Startwert, geprüft gegen die Statistik (Hinweis bei Abweichung). Ohne Startwert und mit später beginnender Statistik wird das Jahr als „(ab dd.mm.)“ markiert.
- **Gesamt seit Beginn:** eigene Kachel und Sensor *Einspeisung gesamt*.

## Jahreswechsel

Der Vertrag läuft über die ganze Laufzeit **weiter**: Es gibt keinen Folgevertrag und kein Verlängern. Jedes fertige Abrechnungsjahr kommt **automatisch abgeschlossen** in die Historie (auch wenn Home Assistant zum Jahreswechsel aus war). Mit **Saldo übernehmen** wird der Saldo als Übertrag ins neue Jahr gebucht. Jahre vor dem ersten Lauf von Tariffy werden nicht nachgetragen. Das letzte Vertragsjahr kommt wie bei jedem Vertrag beim Archivieren in die Historie.

## Siehe auch

- [Verträge anlegen](Vertraege-Anlegen) · [Vertrag: Strom](Vertrag-Strom) · [PV-Autarkie](PV-Autarkie) · [Sensoren](Sensoren-Referenz)
