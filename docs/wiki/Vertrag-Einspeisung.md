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

## Jahreswechsel

Der Vertrag läuft über die ganze Laufzeit **weiter**: Es gibt keinen Folgevertrag und kein Verlängern. Jedes fertige Abrechnungsjahr kommt **automatisch abgeschlossen** in die Historie (auch wenn Home Assistant zum Jahreswechsel aus war). Mit **Saldo übernehmen** wird der Saldo als Übertrag ins neue Jahr gebucht. Jahre vor dem ersten Lauf von Tariffy werden nicht nachgetragen. Das letzte Vertragsjahr kommt wie bei jedem Vertrag beim Archivieren in die Historie.

## Siehe auch

- [Verträge anlegen](Vertraege-Anlegen) · [Vertrag: Strom](Vertrag-Strom) · [PV-Autarkie](PV-Autarkie) · [Sensoren](Sensoren-Referenz)
