🇩🇪 Deutsch · [🇬🇧 English](EN-Panel-Permissions-and-Design)

# Panel: Rechte und Design

Diese Seite erklärt, **wer im Tariffy-Panel was sieht und darf** (Administratoren und andere Benutzer), wie **Design, Farben und Symbole** im Tab Einstellungen funktionieren, wie die **Handy-Ansicht** aussieht, was Du siehst, wenn es **keine Verträge** gibt oder das **Laden fehlschlägt**, und was das Panel bewusst **nicht** tut.

**Inhalt:**
- [Administratoren und andere Benutzer](#administratoren-und-andere-benutzer)
- [Persönliche Daten](#persönliche-daten)
- [Design, Farben und Symbole](#design-farben-und-symbole)
- [Handy-Ansicht](#handy-ansicht)
- [Leerer Zustand und Fehlerzustand](#leerer-zustand-und-fehlerzustand)
- [Beispiel: derselbe Vertrag mit zwei Benutzern](#beispiel-derselbe-vertrag-mit-zwei-benutzern)
- [Was das Panel nicht tut](#was-das-panel-nicht-tut)
- [Fehlerbehebung](#fehlerbehebung)
- [Siehe auch](#siehe-auch)

## Administratoren und andere Benutzer

Das Panel sehen **alle Benutzer** von Home Assistant, aber nicht alle dürfen alles. Entscheidend ist, ob das Benutzerkonto in Home Assistant Administrator ist.

| | Alle Benutzer | Nur Administratoren |
|---|---|---|
| Tabs **Übersicht**, **Verträge**, **Kosten**, **Vorschau**, **Historie** ansehen | ja | ja |
| Tab **Einstellungen** (Design, Farben und Symbole, Dashboard-Karte, Name in der Seitenleiste, Sicherung) | nicht sichtbar | ja ([Panel-Sicherung](Panel-Sicherung)) |
| Tab **Steuer** (Themen, absetzbarer Anteil und Beleg sammeln) | nicht sichtbar | ja ([Steuer](Steuer)) |
| Vertragsdetails (Klick auf eine Karte oder Zeile) mit den Werten des Vertrags | ja | ja |
| Kundennummer, Zählernummer(n), Marktlokations-ID mit Kopieren-Symbol | nein | ja |
| Symbole an Karte und Zeile (Stift, Kalender, Verlängern) und **„+ Neuer Vertrag“** | nein | ja |
| **„Warnung bestätigen“**, **„Kündigung bestätigen“**, Archivieren, Zurückholen | nein | ja |
| **Alten Vertrag hinzufügen**, Laufzeiten bearbeiten | nein | ja |
| Einmalposten, gezahlte Abschläge und Außenzähler ändern | nein | ja |
| Vertrag bearbeiten, löschen, verlängern, Folgevertrag planen | nein | ja |

Die Prüfung gibt es doppelt: Das Panel blendet die Buttons und Dialoge für andere Benutzer aus, und das **Backend prüft es zusätzlich**. Ein Nicht-Administrator kann die Aktionen auch über die Schnittstelle nicht auslösen. Für andere Benutzer ist der Block **Einmalposten** (und ähnlich die Blöcke Gezahlte Abschläge und Außenzähler) nur sichtbar, wenn es Einträge gibt.

> **Gut zu wissen:** Siehst Du keine Buttons oder keinen Tab Einstellungen, bist Du wahrscheinlich nicht als Administrator angemeldet. Das ist Absicht und kein Fehler.

## Persönliche Daten

Persönliche Angaben werden nur an Administratoren geschickt:

- **Alle Benutzer** bekommen **nicht**: Kundennummer, Zählernummern, Marktlokations-ID, Kennzeichen, Benachrichtigungs-Ziel und interne Markierungen. Sie werden gar nicht erst ans Panel gesendet, andere Browser bekommen sie nie.
- **Administratoren** sehen zusätzlich **Kundennummer, Zählernummer(n) und Marktlokations-ID** im Block **Vertrag** der Vertragsdetails, jeweils mit einem Symbol zum **Kopieren** („Kopiert“ bestätigt es), sofern sie beim Vertrag eingetragen sind. **Kennzeichen** und **Benachrichtigungs-Ziel** bleiben auch für sie verborgen.
- Die **Sicherungsdatei** enthält persönliche Daten, siehe [Panel-Sicherung](Panel-Sicherung).

## Design, Farben und Symbole

Im Tab **Einstellungen** steht oben der Abschnitt **Darstellung** (nur für Administratoren). Die Kachel **Design** hat vier Knöpfe:

- **Auto:** Das Panel folgt dem **Design von Home Assistant** (hell oder dunkel, je nach Profil, automatischer Umschaltung oder Systemeinstellung). Ein Wechsel in Home Assistant gilt sofort, ohne die Seite neu zu laden.
- **Hell** und **Dunkel:** Das Panel bleibt in diesem Design, egal was Home Assistant einstellt.
- **Home Assistant:** Wie Auto, übernimmt aber zusätzlich **Hintergrund, Kacheln, Linien und Textfarben** Deines Home-Assistant-Themes (`primary-background-color`, `ha-card-background`, `divider-color`, `primary-text-color`, `secondary-text-color`, `ha-card-border-radius`). Die Farben für Guthaben, Nachzahlung und Warnungen bleiben fest, damit sie lesbar bleiben.

Die Wahl wird in Deinem Benutzerkonto in Home Assistant gespeichert und gilt auf allen Deinen Geräten. Wer die Einstellung nicht ändern kann (Nicht-Administratoren), hat **Auto**. Die Farben für Guthaben, Nachzahlung und Warnungen sind im hellen Design dunkler, damit sie lesbar bleiben.

### Eigene Farben per Theme oder card-mod

Wer einzelne Farben selbst festlegen will, setzt in seinem Home-Assistant-Theme (oder mit card-mod) diese Variablen. Ohne Eintrag bleibt alles wie bisher. Die Namen gelten im hellen und im dunklen Modus des Themes, und sie überschreiben auch die Werte aus dem Knopf **Home Assistant**:

Bei Glas-Themes mit halbtransparenten Karten übernimmt der Modus „Home Assistant“ auch den Weichzeichner (`--ha-card-backdrop-filter`) für Kacheln und Dialoge. Ohne Wert im Theme ändert sich nichts.

```yaml
my_theme:
  tariffy-bg: "#2b2019"          # Hintergrund
  tariffy-tile: "#3a2d24"        # Kachel
  tariffy-tile-start: "#3f3027"  # Verlauf der Kachel, Anfang
  tariffy-tile-end: "#34281f"    # Verlauf der Kachel, Ende
  tariffy-line: "rgba(255,255,255,.12)"
  tariffy-text: "#f1e6dc"
  tariffy-muted: "#b9a595"       # gedämpfter Text
  tariffy-dim: "#8a7a6c"
  tariffy-field: "#3a2d24"       # Eingabefelder
  tariffy-radius: "14px"         # Ecken des Panels
  tariffy-green: "#6ee7b7"       # ebenso tariffy-red, -orange, -blue, -gold, -cyan, -violet
```

Die Kachel **Farben und Symbole** darunter stellt für jede Vertragsart, die Du nutzt, eine **Farbe** und ein **Symbol** ein. Die Farbe gilt für Symbole, Kostenaufteilung und Legenden, das Symbol für Karten und Zeilen; ein Symbol, das Du am Vertrag selbst gewählt hast, hat Vorrang. Die **Gruppen** (Energie & Wasser, Telefon & Abos und so weiter) färben den Balken der **Fixkosten pro Monat** in der Übersicht. Mit **Alle auf Standard** setzt Du alles zurück. Für alle Benutzer zugleich trägst Du Farben und Symbole in der Konfiguration der Dashboard-Karte ein; das fertige YAML dafür bekommst Du mit **Als YAML kopieren**.

Weiter unten in den Einstellungen stehen die Kachel zur Dashboard-Karte und der Name in der Seitenleiste (siehe [Panel-Uebersicht](Panel-Uebersicht#dashboard-karte-und-name-in-der-seitenleiste)) und die Sicherung ([Panel-Sicherung](Panel-Sicherung)).

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/desktop-costs.png" alt="Tab Kosten: oben die Kostenaufteilung mit Ringdiagramm und Legende, darunter die Tabellen Verbrauchsverträge, Pauschalverträge und Kredite / Finanzierungen (dunkles Design)" width="100%"></p>

*Abbildung: Der Tab Kosten im dunklen Design.*

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/desktop-costs-light.png" alt="Tab Kosten: oben die Kostenaufteilung mit Ringdiagramm und Legende, darunter die Tabellen Verbrauchsverträge, Pauschalverträge und Kredite / Finanzierungen (helles Design)" width="100%"></p>

*Abbildung: Derselbe Tab im hellen Design. Die Beträge für Guthaben und Nachzahlung sind dunkler getönt.*

## Handy-Ansicht

Das Panel passt sich der Breite an, nicht dem Gerät: Ist es schmal (unter etwa 600 Pixel, Handy oder schmales Fenster), stehen die Kacheln untereinander, die Karten in zwei Spalten (unter etwa 420 Pixel in einer), die Tab-Leiste lässt sich seitlich verschieben, und die Tabellen werden Karten mit einer Zeile je Spalte. Ist die Seitenleiste von Home Assistant ausgeblendet, öffnet sie ein Knopf mit drei Strichen links neben dem Namen (nur in Tariffy Glow) oder ein Wisch nach rechts wieder. Auf einem breiten Bildschirm stehen mehr Karten nebeneinander.

<table align="center"><tr><td align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/mobile-overview.png" alt="Übersicht auf dem Handy: die Kacheln Fixkosten pro Monat und Braucht dich untereinander, darunter Nächste Termine und die Vertragskarten (dunkles Design)" width="300"><br><sub>Dunkel</sub></td><td align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/mobile-overview-light.png" alt="Übersicht auf dem Handy: die Kacheln Fixkosten pro Monat und Braucht dich untereinander, darunter Nächste Termine und die Vertragskarten (helles Design)" width="300"><br><sub>Hell</sub></td></tr></table>

*Abbildung: Die Übersicht in schmaler Ansicht.*

Die einzelnen Tabs in der Handy-Ansicht siehst Du auf den Seiten [Panel-Uebersicht](Panel-Uebersicht), [Panel-Kosten](Panel-Kosten), [Panel-Vertraege](Panel-Vertraege), [Panel-Historie](Panel-Historie) und [Panel-Sicherung](Panel-Sicherung).

## Leerer Zustand und Fehlerzustand

Während das Panel lädt, steht „Verträge werden geladen …“. Zwei Zustände zeigen, dass etwas fehlt:

- **Noch keine Verträge:** Es gibt keinen Vertrag. Das Panel zeigt „Noch keine Verträge in Tariffy angelegt.“ und für Administratoren den Button **+ Neuer Vertrag**.
- **Fehler beim Laden:** Das Panel zeigt „Tariffy ist nicht erreichbar:“ und dahinter die technische Meldung von Home Assistant.

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/state-empty.png" alt="Panel ohne Verträge: Tab-Leiste, darunter der Text Noch keine Verträge in Tariffy angelegt und der Button Neuer Vertrag" width="100%"></p>

*Abbildung: Der leere Zustand.*

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/state-error.png" alt="Panel im Fehlerzustand: die Meldung, dass Tariffy nicht erreichbar ist, mit dem Grund Unknown command" width="100%"></p>

*Abbildung: Der Fehlerzustand. Im Screenshot steht dahinter „Unknown command.“ (ein Beispieltext aus der Testumgebung); in Deinem Home Assistant steht dort die Meldung, die Home Assistant liefert.*

Was Du tun kannst, steht im Abschnitt [Fehlerbehebung](#fehlerbehebung).

## Beispiel: derselbe Vertrag mit zwei Benutzern

Der Vertrag **Strom Haus** zeigt in der Übersicht für alle dasselbe: −495 € Prognose, Badge **Nachzahlung droht**. Die Konten unterscheiden sich so:

| Was | Administrator | Anderer Benutzer |
|---|---|---|
| Tab-Leiste | Übersicht, Verträge, Kosten, Vorschau, Historie, **Einstellungen** | Übersicht, Verträge, Kosten, Vorschau, Historie |
| Leiste unter den Kacheln | zusätzlich **+ Neuer Vertrag** | nur Filter, Sortierung und Ansicht |
| Zeile Strom Haus im Tab Verträge | Symbole Kalender und Stift vor dem Pfeil | nur der Pfeil |
| Fenster mit den Details, Block **Vertrag** | zusätzlich Kundennummer und Zählernummer mit Kopieren-Symbol (wenn eingetragen) | nur Anbieter, Tarif, Beginn, Ende, Restlaufzeit, Erinnerung ab |
| Block **Einmalposten** | Posten, Stifte und **Posten hinzufügen** | nur die Posten (Wechselbonus +80,00 €, Honorar Makler −25,00 €) |
| Am Ende der Details | **„Warnung bestätigen“** | nur der Hinweis „Abschlag auf 127,66 € pro Monat erhöhen“ |

## Was das Panel nicht tut

- Es rechnet nichts selbst, sondern zeigt die Werte der Integration. Alle Werte sind dieselben wie bei den Sensoren ([Sensoren-Referenz](Sensoren-Referenz)).
- Es schreibt nur über die Dialoge von Home Assistant. Diese bleiben unter Einstellungen → Geräte & Dienste → Tariffy unverändert verfügbar; die Sensoren und Buttons der Integration bleiben unverändert.
- Es gibt keine Funktion „Jetzt wechseln“: Der Wechsel zum Folgevertrag passiert zum geplanten Datum automatisch ([Panel-Vertraege](Panel-Vertraege)).
- Es archiviert und löscht nichts von allein.
- Es schickt Kundennummer, Zählernummern, Marktlokations-ID, Kennzeichen und Benachrichtigungs-Ziel nicht an Nicht-Administratoren.
- Das Design (Auto, Hell, Dunkel, Home Assistant) und die Farben ändern nur Administratoren im Tab Einstellungen; alle anderen folgen dem Design von Home Assistant.
- Es gibt das Panel erst, wenn mindestens ein Vertrag existiert.

## Fehlerbehebung

| Problem | Lösung |
|---|---|
| Kein Eintrag in der Seitenleiste | Home Assistant neu starten, Seite hart neu laden (Strg+F5). Im Profil prüfen, ob der Eintrag ausgeblendet ist, und ob ein Administrator ihn umbenannt hat (Standard: „Tariffy Glow“). Im Log nach Meldungen „Tariffy: panel“ suchen: Das Panel kann ausfallen, ohne die Verträge zu stören. |
| Panel schwarz oder leer | Seite hart neu laden (Strg+F5, am Handy: Seite neu laden oder App-Cache leeren). Hilft das nicht: Home Assistant neu starten und im Log nach „Tariffy: panel“ suchen. |
| Panel zeigt alte Oberfläche oder fehlende Buttons | Seite hart neu laden, der Browser hat die alte Datei zwischengespeichert. |
| Keine Buttons oder kein Tab Einstellungen zu sehen | Die Aktionen und der Tab Einstellungen sind nur für Administratoren. |
| „Das Formular konnte nicht geladen werden“ | Home Assistant war kurz nicht erreichbar oder der Vertrag ist gerade nicht geladen. Dialog schließen und neu öffnen. |
| „Tariffy ist nicht erreichbar:“ | Seite neu laden, bei Dauerfehler im Log nach „Tariffy: panel“ suchen und einen Fehler melden. |
| Einen Fehler melden | Mit dem [Fehlerformular](https://github.com/weskona/tariffy/issues/new/choose) und der genauen Version. |

Mehr Hilfe in [Fehlerbehebung](Fehlerbehebung) und [FAQ](FAQ).

## Siehe auch

- [Panel-Uebersicht](Panel-Uebersicht): der Einstieg ins Panel.
- [Panel-Vertraege](Panel-Vertraege): alle Aktionen für Administratoren.
- [Panel-Sicherung](Panel-Sicherung): Sicherung und gelöschte Verträge, nur für Administratoren.
- [Fehlerbehebung](Fehlerbehebung): allgemeine Hilfe.
