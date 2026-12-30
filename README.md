<h1 align="center">
  <img src="docs/brand/readme-logo@2x.png" alt="Tariffy" width="380">
</h1>

<p align="center"><b>Contract Management for Home Assistant</b><br>Vertragsverwaltung für Home Assistant</p>

<div align="center">

[![HACS Default](https://img.shields.io/badge/HACS-Default-41BDF5.svg)](https://github.com/hacs/integration)
[![HA Version](https://img.shields.io/badge/Home%20Assistant-2026.6%2B-blue.svg)](https://www.home-assistant.io)
[![Version](https://img.shields.io/github/v/release/weskona/tariffy)](https://github.com/weskona/tariffy/releases)
[![Validate](https://github.com/weskona/tariffy/actions/workflows/validate.yml/badge.svg)](https://github.com/weskona/tariffy/actions/workflows/validate.yml)
[![Downloads](https://img.shields.io/github/downloads/weskona/tariffy/total)](https://github.com/weskona/tariffy/releases)
[![Downloads latest](https://img.shields.io/github/downloads/weskona/tariffy/latest/total)](https://github.com/weskona/tariffy/releases/latest)
[![Installations](https://img.shields.io/badge/dynamic/json?color=41BDF5&logo=home-assistant&label=installations&cacheSeconds=15600&query=%24.tariffy.total&url=https%3A%2F%2Fanalytics.home-assistant.io%2Fcustom_integrations.json)](https://analytics.home-assistant.io/custom_integrations)
[![Stars](https://img.shields.io/github/stars/weskona/tariffy?style=flat)](https://github.com/weskona/tariffy/stargazers)
[![Open issues](https://img.shields.io/github/issues/weskona/tariffy)](https://github.com/weskona/tariffy/issues)
[![License: MIT](https://img.shields.io/github/license/weskona/tariffy)](LICENSE)
![Languages](https://img.shields.io/badge/languages-DE%20%7C%20EN-informational.svg)

**[🇩🇪 Deutsche Version weiter unten](#-deutsch)**

</div>

---

<table align="center">
<tr>
<td align="center" width="50%"><img src="docs/panel-preview/desktop-overview.png" alt="Tariffy panel, overview tab with the tiles and one card per contract (dark design)" width="100%"><br><sub>Dark / Dunkel</sub></td>
<td align="center" width="50%"><img src="docs/panel-preview/desktop-overview-light.png" alt="Tariffy panel, overview tab with the tiles and one card per contract (light design)" width="100%"><br><sub>Light / Hell</sub></td>
</tr>
</table>

*Mock data. / Beispieldaten.*

---

## 🇬🇧 English

Tariffy manages your utility and service contracts in Home Assistant: electricity, gas, water, internet, mobile, streaming, insurance, leasing, loans and more. Each contract becomes its own device with sensors for cost, balance and forecast.

### Features

- **Contracts of all kinds** – electricity (also dual-tariff), gas, water, internet, mobile, streaming, insurance, leasing (with a kilometre forecast), house costs (waste fees, street cleaning, ...), loans and other
- **Real consumption** – connect your meter sensor; Tariffy works out the billing forecast (credit or balance due) and a recommended instalment from the measured consumption, with optional PV self-sufficiency
- **Instalments and costs** – instalments paid, balance so far, total cost over all terms, correctable instalment history, one-off items
- **Reminders and switching** – cancellation reminder before the contract ends, plan the next contract that takes over automatically on the switch date, or renew a contract
- **Panel in the sidebar** – all contracts, costs and history at a glance, on the phone too, in light and dark design (follows Home Assistant); administrators manage contracts there
- **Backup and restore** built in; deleted contracts stay restorable for 30 days
- **German and English**, an own icon for every contract

### Installation

Tariffy is in the HACS store. Search for **Tariffy** in HACS, or use the button:

<a href="https://my.home-assistant.io/redirect/hacs_repository/?owner=weskona&repository=tariffy&category=integration"><img src="https://my.home-assistant.io/badges/hacs_repository.svg" alt="Open your Home Assistant instance and open Tariffy inside the Home Assistant Community Store."></a>

Already installed? Jump straight to setup:

<a href="https://my.home-assistant.io/redirect/config_flow_start/?domain=tariffy"><img src="https://my.home-assistant.io/badges/config_flow_start.svg" alt="Open your Home Assistant instance and start setting up Tariffy."></a>

#### Install in HACS

1. HACS → Integrations → search **Tariffy** → **Download**
2. Restart Home Assistant
3. Settings → Devices & services → **Add integration** → **Tariffy**

Already added Tariffy as a custom repository? Nothing to do: updates keep coming, and you may remove the old entry. Beta versions: see [Getting started](https://github.com/weskona/tariffy/wiki/EN-Getting-Started).

Manual installation: copy `custom_components/tariffy` to `/config/custom_components/` and restart. Requires Home Assistant 2026.6 or newer. After an update reload the browser page once (Ctrl+F5).

### Documentation

**Everything is explained in the [Wiki](https://github.com/weskona/tariffy/wiki/EN-Home):** [Getting started](https://github.com/weskona/tariffy/wiki/EN-Getting-Started), every contract category, the panel, all sensors, automation examples, backup, FAQ and troubleshooting. Changes: [Changelog](CHANGELOG.md) · Problems and wishes: [Issues](https://github.com/weskona/tariffy/issues) (please name the version).

---

## 🇩🇪 Deutsch

Tariffy verwaltet Deine Energie- und Dienstleistungsverträge in Home Assistant: Strom, Gas, Wasser, Internet, Mobilfunk, Streaming, Versicherung, Leasing, Kredit und mehr. Jeder Vertrag wird ein eigenes Gerät mit Sensoren für Kosten, Saldo und Prognose.

### Funktionen

- **Verträge aller Art** – Strom (auch Zweitarif), Gas, Wasser, Internet, Mobilfunk, Streaming, Versicherung, Leasing (mit Kilometer-Prognose), Hauskosten (Abfallgebühren, Straßenreinigung, …), Kredit und Sonstiges
- **Echter Verbrauch** – Zähler-Sensor verbinden; Tariffy rechnet aus dem gemessenen Verbrauch die Prognose (Guthaben oder Nachzahlung) und einen empfohlenen Abschlag, optional mit PV-Autarkie
- **Abschläge und Kosten** – gezahlte Abschläge, Saldo, Gesamtkosten über alle Laufzeiten, korrigierbarer Abschlagsverlauf, Einmalposten
- **Erinnerung und Wechsel** – Kündigungserinnerung vor dem Vertragsende, Folgevertrag planen (wird zum Wechseldatum automatisch übernommen) oder Vertrag verlängern
- **Panel in der Seitenleiste** – alle Verträge, Kosten und Historie auf einen Blick, auch auf dem Handy, in hellem und dunklem Design (folgt Home Assistant); Administratoren verwalten dort die Verträge
- **Sicherung und Wiederherstellung** eingebaut; gelöschte Verträge bleiben 30 Tage wiederherstellbar
- **Deutsch und Englisch**, ein eigenes Symbol pro Vertrag

### Installation

Tariffy ist im HACS-Store. Suche in HACS nach **Tariffy** oder nutze den Button:

<a href="https://my.home-assistant.io/redirect/hacs_repository/?owner=weskona&repository=tariffy&category=integration"><img src="https://my.home-assistant.io/badges/hacs_repository.svg" alt="Öffnet Tariffy in HACS in deiner Home-Assistant-Instanz."></a>

Schon installiert? Direkt zur Einrichtung:

<a href="https://my.home-assistant.io/redirect/config_flow_start/?domain=tariffy"><img src="https://my.home-assistant.io/badges/config_flow_start.svg" alt="Startet die Einrichtung von Tariffy in deiner Home-Assistant-Instanz."></a>

#### In HACS installieren

1. HACS → Integrationen → nach **Tariffy** suchen → **Herunterladen**
2. Home Assistant neu starten
3. Einstellungen → Geräte & Dienste → **Integration hinzufügen** → **Tariffy**

Tariffy schon als benutzerdefiniertes Repository eingebunden? Du musst nichts tun: Updates kommen weiter, den alten Eintrag kannst Du entfernen. Beta-Versionen: siehe [Erste Schritte](https://github.com/weskona/tariffy/wiki/Erste-Schritte).

Manuell: `custom_components/tariffy` nach `/config/custom_components/` kopieren und neu starten. Benötigt Home Assistant 2026.6 oder neuer. Nach einem Update die Browserseite einmal neu laden (Strg+F5).

### Dokumentation

**Alles ist im [Wiki](https://github.com/weskona/tariffy/wiki) erklärt:** [Erste Schritte](https://github.com/weskona/tariffy/wiki/Erste-Schritte), jede Vertragssparte, das Panel, alle Sensoren, Automationsbeispiele, Sicherung, FAQ und Fehlerbehebung. Änderungen: [Changelog](CHANGELOG.md) · Probleme und Wünsche: [Issues](https://github.com/weskona/tariffy/issues) (bitte mit Versionsangabe).

---

## Lizenz / License

MIT © [weskona](https://github.com/weskona)
