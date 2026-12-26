[🇩🇪 Deutsch](Home) · 🇬🇧 English

# Tariffy – Contract Management for Home Assistant

Tariffy manages your energy and service contracts in Home Assistant: electricity, gas, water, internet, mobile, streaming, insurance, loan, leasing, house costs and other. This wiki explains step by step how to set up and use Tariffy.

## What Tariffy does for you

- Every contract becomes its own Home Assistant device with sensors (costs, balance, forecast and more).
- With a meter sensor Tariffy measures the real consumption and derives the forecast and the recommended payment from it.
- Tariffy reminds you in time before the notice period ends and can take over the next tariff automatically on the switch date.
- The panel in the sidebar shows all contracts, costs and the history, also on a phone, in light and dark design.
- Backup and restore are built in; deleted contracts can be restored for 30 days.

<table align="center"><tr><td align="center" width="50%"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/english-overview.png" alt="Overview tab on the desktop: the tab bar with Overview, Contracts, Costs, Forecast, History and Settings on top, below it the tiles Fixed costs per month, Needs you and Next dates, then one card per contract (dark design)" width="100%"><br><sub>Dark</sub></td><td align="center" width="50%"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/english-overview-light.png" alt="Overview tab on the desktop: the tab bar with Overview, Contracts, Costs, Forecast, History and Settings on top, below it the tiles Fixed costs per month, Needs you and Next dates, then one card per contract (light design)" width="100%"><br><sub>Light</sub></td></tr></table>

*Figure: the overview in the panel (mock data, date 12 July 2026).*

## Quick start

1. [Getting started](EN-Getting-Started) – install, add the integration, first contract in five minutes.
2. [Creating contracts](EN-Creating-Contracts) – all contract types and their form fields.
3. [Measuring consumption](EN-Measuring-Consumption) – choose a meter sensor so forecasts become real.
4. [The panel](EN-Panel-Overview) – the five views.

## All pages

| Topic | Pages |
|---|---|
| Start | [Getting started](EN-Getting-Started) · [Creating contracts](EN-Creating-Contracts) |
| Contracts by type | [Electricity](EN-Contract-Electricity) · [Gas](EN-Contract-Gas) · [Water](EN-Contract-Water) · [Internet and mobile](EN-Contract-Internet-and-Mobile) · [Streaming](EN-Contract-Streaming) · [Insurance](EN-Contract-Insurance) · [Leasing](EN-Contract-Leasing) · [Loan](EN-Contract-Loan) · [House costs](EN-Contract-House-Costs) · [Other](EN-Contract-Other) · [Feed-in](EN-Contract-Feed-In) |
| Consumption | [Measuring consumption](EN-Measuring-Consumption) · [PV self-sufficiency](EN-PV-Self-Sufficiency) |
| Payments and costs | [Payments and costs](EN-Payments-and-Costs) · [Forecast](EN-Forecast) · [Payment history and one-off items](EN-Payment-History-and-One-off-Items) |
| Contract end and switching | [Contract end and switching](EN-Contract-End-and-Switching) · [Next contract or renew](EN-Next-Contract-or-Renew) · [Archive and history](EN-Archive-and-History) |
| Panel | [Overview](EN-Panel-Overview) · [Costs](EN-Panel-Costs) · [Contracts](EN-Panel-Contracts) · [History](EN-Panel-History) · [Tax](EN-Tax) · [Backup](EN-Panel-Backup) · [Permissions and design](EN-Panel-Permissions-and-Design) |
| Reference | [Sensors](EN-Sensor-Reference) · [Dashboard examples](EN-Dashboard-Examples) · [Automations](EN-Automations) |
| Operation | [Backup and migration](EN-Backup-and-Migration) · [FAQ](EN-FAQ) · [Troubleshooting](EN-Troubleshooting) |
| Project | [Releases and beta](EN-Releases-and-Beta) · [Development](EN-Development) |

## Version and status

# ⚠️ New in 1.34: the standard panel is gone – Tariffy has only the Glow panel

Also: the "Instalments paid" total in the history is now calculated from the entered payments. Details in the [changelog](https://github.com/weskona/tariffy/blob/main/CHANGELOG.md).

# ⚠️ New in 1.35: the sensors Customer number, Licence plate, Meter number and Meter number (NT) are gone

Automations, templates and dashboards that use them show "entity not found" afterwards. The values stay in the contract and in the panel, where only administrators see them. Details in the [changelog](https://github.com/weskona/tariffy/blob/main/CHANGELOG.md).

# New in 1.37: contract type Feed-in, special repayments for loans, credit per kWh for electricity, Home Assistant design

All of it is optional: contracts without the new features keep exactly their figures and sensors, nothing is removed. Details in the [changelog](https://github.com/weskona/tariffy/blob/main/CHANGELOG.md).

This wiki describes Tariffy **1.37.0** (stable). The sidebar panel exists since 1.27. New features arrive as a beta version first, see [Releases and beta](EN-Releases-and-Beta).

Source code, releases and changelog: [weskona/tariffy](https://github.com/weskona/tariffy) · [Changelog](https://github.com/weskona/tariffy/blob/main/CHANGELOG.md) · [Report a bug](https://github.com/weskona/tariffy/issues)
