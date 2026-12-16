[🇩🇪 Deutsch](Panel-Uebersicht) · 🇬🇧 English

# Panel: Overview

The **Tariffy panel** is a page of its own in the Home Assistant sidebar. This page explains how the panel is built and what the **Overview** tab shows: three tiles with the totals, filters and sorting, and below them one card per contract. It is for everyone who opens the panel for the first time.

**Contents:**
- [Open the panel](#open-the-panel)
- [The tabs](#the-tabs)
- [The three tiles on top](#the-three-tiles-on-top)
- [Filters, sorting and view](#filters-sorting-and-view)
- [The contract cards](#the-contract-cards)
- [Signs and colours](#signs-and-colours)
- [Example: the Strom Haus card](#example-the-strom-haus-card)
- [On a phone](#on-a-phone)
- [When something is wrong](#when-something-is-wrong)
- [See also](#see-also)
- [Dashboard card and name in the sidebar](#dashboard-card-and-name-in-the-sidebar)

## Open the panel

The entry **Tariffy** (icon `mdi:view-dashboard-variant`) appears in the sidebar as soon as at least one contract is loaded. An administrator can change the name (see [Name in the sidebar](#name-in-the-sidebar-from-1335)). There is nothing to install or set up: the panel is part of the integration. If you do not want the entry in the sidebar, you can hide it in your own profile.

> **Note (from 1.34):** The former standard panel is gone; Tariffy has only this panel now. The entry is now called **Tariffy** (it was "Tariffy Glow" if you had not set your own name). The old address `/tariffy` still opens this panel. Your contracts and sensors do not change.

After an update, restart Home Assistant and **hard-reload** the browser page once (Ctrl+F5; on a phone: reload the page or clear the app cache). Otherwise the browser still shows the old panel file.

The panel follows the **language** of Home Assistant (German, otherwise English). You set the **theme** (light, dark or automatic) in the **Settings** tab, see [Panel permissions and design](EN-Panel-Permissions-and-Design). The panel remembers in the browser the sorting, the grouping and the view **Current** or **Extended**.

All examples on the panel pages come from mock data dated 12 July 2026. The numbers in your panel look different.

## The tabs

The tab bar is at the top right, with the name **Tariffy** to its left. The **Settings** tab only appears for administrators.

| Tab | What it is for | Page |
|---|---|---|
| **Overview** | Three tiles with the totals, below them one card per contract. A click on a card opens the details of the contract. | this page |
| **Contracts** | Expandable rows with every detail per contract and every action that changes a contract. | [Panel contracts](EN-Panel-Contracts) |
| **Costs** | Cost split as a ring chart and tables per contract type. | [Panel costs](EN-Panel-Costs) |
| **Forecast** | The costs of the coming months and the dates in the period. | [Forecast](EN-Forecast) |
| **History** | Earlier terms and archived contracts. | [Panel history](EN-Panel-History) |
| **Settings** | Appearance (theme, colours and icons, dashboard card, name in the sidebar) and backup (administrators only). | [Panel permissions and design](EN-Panel-Permissions-and-Design), [Panel backup](EN-Panel-Backup) |

<table align="center"><tr><td align="center" width="50%"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/english-overview.png" alt="Overview tab on the desktop: the tab bar with Overview, Contracts, Costs, Forecast, History and Settings on top, below it the tiles Fixed costs per month, Needs you and Next dates, then one card per contract (dark design)" width="100%"><br><sub>Dark</sub></td><td align="center" width="50%"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/english-overview-light.png" alt="Overview tab on the desktop: the tab bar with Overview, Contracts, Costs, Forecast, History and Settings on top, below it the tiles Fixed costs per month, Needs you and Next dates, then one card per contract (light design)" width="100%"><br><sub>Light</sub></td></tr></table>

*Figure: The Overview tab on the desktop (mock data of 12 July 2026).*

## The three tiles on top

The tiles sum up all contracts.

| Tile | What it shows |
|---|---|
| **Fixed costs per month** | The sum per month (in the example 2,123.75 €), below it the yearly figure ("≈ 25,485 € per year") and a bar split by group: Energy & water 263.00 €, Phone & subscriptions 77.97 €, House costs 31.00 € and Loans & leasing 1,751.78 €. With **Prorated** and **Due in July** you choose how to count, with **All** and **Without loans & leasing** whether loans and leasing count (the choice only appears if there are such contracts). |
| **Needs you** | Everything you should take care of, at most five entries, the most urgent first (5 in the example): an impending balance due ("Raise instalment to 128 €"), a running notice period ("Deadline 30/06/2026"), extra kilometres on a lease and a saved switch ("New tariff saved"). A click opens the contract. If there is nothing to do, it says "All good". |
| **Next dates** | The next four dates with their day: notice period, switch to the new tariff and contract end (in the example 31/08 Gas Heizung, 30/09 Internet, 31/12 Strom Haus and 31/12 Wasser). Without dates it says "No dates in the next months." |

With **Prorated**, every payment is spread over the months it covers (yearly ÷ 12, half-yearly ÷ 6, quarterly ÷ 3). With **Due in July**, only the payments that fall due in that month count; below it stands the average per month.

> **Good to know:** All values are the same as those of the sensors (see [Sensor reference](EN-Sensor-Reference)) and update by themselves. The panel does not calculate anything itself.

## Filters, sorting and view

Below the tiles there is a bar:

- **Filter chips:** **All** and one per group (in the example Energy & water, Phone & subscriptions, House costs, Loans & leasing), each with the number of contracts. If your contracts have labels, they appear as further chips.
- **+ New contract:** creates a contract (administrators only, see [Panel contracts](EN-Panel-Contracts)).
- **Sort:** by **Urgency** (default), **Instalment**, **Total cost**, **Term**, **Remaining term**, **Type of contract**, **Name** or **Order of the integration**. The **⇅** button reverses the order. For most sort orders the card gets an extra line with the value, for example "Total 2,667 €" or "172 days left".
- **Current / Extended:** With **Extended**, every card shows up to four more values (for example cost so far, balance today and remaining term).

## The contract cards

Below the bar there is one card per contract. Loans and leasing belong to the group **Loans & leasing**, house costs such as waste fees to **House costs**; both count in the tile **Fixed costs per month** unless you hide them with **Without loans & leasing**.

A card shows:

- the **icon** of the contract type, the **name** and below it the provider (or the contract type) and labels,
- the **amount per month** big (for a loan the rate),
- a **bar** with the elapsed term (for a loan the repaid share),
- at the bottom a **badge** with the state and, to its right, a value: for metered contracts the forecast at contract end, otherwise the progress in percent.

The cards are tinted by their state. The badges:

| Badge | Meaning |
|---|---|
| **Balance due** | The forecast is below zero (or the warning threshold is reached). The amount is on the right, e.g. −495 €. |
| **Cancel now** | The notice period is running; on the right the days until the deadline or, if it has passed, the progress of the term (e.g. 78 %). |
| **Extra kilometres** / **Over the allowance** | Leasing only: at return the allowed mileage would be exceeded (with a payment of ≈ 864 €) or exceeded within the tolerance. |
| **Switch on 01/01/2027** | A next contract is planned. |
| **Credit** / **Credit expected** | The forecast is above zero (e.g. +427 €) or, for leasing, a credit is expected. |
| **Expired** | The contract end has passed, see [Panel history](EN-Panel-History). |
| **8 % repaid** / **… km driven** | Loan and leasing without anything unusual. More in [Contract loan](EN-Contract-Loan). |
| **Running** | Everything is fine. |

A **click on the card** opens a window with all details of the contract: the block **Contract** (provider, tariff, start, end, remaining term, reminder), **Prices**, **Usage** with cost so far, balance today and forecast, **One-time items**, **Instalments paid** and the note about the instalment, and the matching values for loans and leasing. Administrators also find the actions there (edit, plan a next contract, "Acknowledge warning" and more, see [Panel contracts](EN-Panel-Contracts)).

> **Good to know:** For flat-rate contracts the **Cost so far** are the payments booked until today, not a daily share. How Tariffy counts them is in [Payments and costs](EN-Payments-and-Costs). A **Total cost** line only appears when there is a history or one-off items ([Payment history and one-off items](EN-Payment-History-and-One-off-Items)).

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/wide-overview.png" alt="Overview on a wide screen: the three tiles side by side, below them the contract cards, eight per row" width="100%"></p>

*Figure: On a wide screen more cards stand side by side (here eight per row).*

## Signs and colours

- **Plus** is credit, **minus** is balance due.
- "At contract end" is projected from the consumption so far.
- If a credit already covers the costs until the contract ends, the recommended instalment shows "0.00 €" with the note "Credit covers the costs", never a negative amount.

Green stands for credit, red for balance due, orange for a due cancellation or extra kilometres, and blue for a planned switch.

## Example: the Strom Haus card

In the mock data the contract **Strom Haus** (Stadtwerke Nord, tariff Öko Fix 12, instalment 40.00 € per month) has these values:

| Display | Value | Meaning |
|---|---|---|
| Card | 40.00 € / mo, badge **Balance due**, −495 € | A balance due of about 495 € is expected by 31.12.2026. |
| Tile **Needs you** | "Raise instalment to 128 €" | The entry is at the top because the balance due is the most urgent. |
| Balance today | −206.24 € | Today the cost (513.54 €) is above what was paid by this amount. |
| At contract end | −495.29 € | The forecast, calculated from the consumption so far (1,481 kWh, projected 2,808 kWh). |
| Instalment note | "Raise the instalment to 127.66 € per month" | With this instalment the forecast would be balanced by the contract end. |
| Remaining term | 172 days | Until 31.12.2026; the reminder to cancel starts on 30.09.2026. |
| One-off items | +80.00 € and −25.00 € | Switching bonus +80.00 € and broker's fee −25.00 €, together +55.00 €. |

The card is tinted red. Next to it, **Gas Heizung** shows the badge **Credit** (+427 € at contract end): there the note says "No instalment needed: the credit covers the costs until the contract ends". You see the values when you click the card. How you change the instalment or acknowledge the warning is described in [Panel contracts](EN-Panel-Contracts).

## On a phone

When the panel is narrow (under about 600 pixels wide), the tiles stand one below the other, the filter chips wrap, and the cards stand in two columns, below about 420 pixels (a typical phone) in one. The tab bar can be scrolled sideways. A tap on a card opens the same details window as on the desktop. If the Home Assistant sidebar is hidden, a swipe to the right opens it.

<table align="center"><tr><td align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/mobile-overview.png" alt="Overview on a phone: the tiles Fixed costs per month and Needs you one below the other, below them Next dates and the contract cards (dark design)" width="300"><br><sub>Dark</sub></td><td align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/mobile-overview-light.png" alt="Overview on a phone: the tiles Fixed costs per month and Needs you one below the other, below them Next dates and the contract cards (light design)" width="300"><br><sub>Light</sub></td></tr></table>

*Figure: The overview on a phone (German labels in this screenshot).*

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/mobile-overview-open.png" alt="Overview on a phone: the detail window of the contract Gas Heizung" width="300"></p>

*Figure: A tap on a card opens the details, here of Gas Heizung (German labels in this screenshot).*

## When something is wrong

| Problem | Solution |
|---|---|
| No entry in the sidebar | Restart Home Assistant, hard-reload the page. Check in your profile whether the entry is hidden, and whether an administrator renamed it. Search the log for messages "Tariffy: panel": the panel can fail without disturbing the contracts. |
| Panel shows the old interface or buttons are missing | Hard-reload the page (Ctrl+F5), the browser cached the old file. |
| Page black or empty | Hard-reload the page. If that does not help, restart Home Assistant and search the log for "Tariffy: panel". See also [Panel permissions and design](EN-Panel-Permissions-and-Design) on the messages "No contracts created in Tariffy yet." and "Tariffy is not reachable". |
| No buttons or no Settings tab | The actions and the Settings tab are for administrators only. |

More help: [Troubleshooting](EN-Troubleshooting). Report a bug with the [bug form](https://github.com/weskona/tariffy/issues/new/choose) and the exact version.

## See also

- [Panel contracts](EN-Panel-Contracts): contract details and every action.
- [Panel costs](EN-Panel-Costs): the cost split and the tables.
- [Forecast](EN-Forecast): the methods behind the Forecast tab.
- [Panel history](EN-Panel-History): earlier terms and archive.
- [Panel backup](EN-Panel-Backup): backup and deleted contracts in the Settings tab.
- [Panel permissions and design](EN-Panel-Permissions-and-Design): administrators, theme, colours and icons.
- [Sensor reference](EN-Sensor-Reference): the same values as sensors.

## Dashboard card and name in the sidebar

The panel is part of Tariffy (taken over from the community project [glow-dashboard-tariffy](https://github.com/deepblue120/glow-dashboard-tariffy) by deepblue120, who keeps working on it in this repository). A separate installation is not needed, and a separately installed older copy of the card is no longer needed either: remove it to avoid two different versions. Changes are listed in `docs/glow-card/CHANGELOG.md`. If something is missing in the panel, report it as an issue.

### Dashboard card on your own dashboards (from 1.33.5)

The interface can also be used as a normal dashboard card, without the panel: `type: custom:tariffy-glow`. Home Assistant only knows the card once Tariffy loads it, so this is an option that is **off by default**. An administrator switches it on in the **Settings** tab (tile *Provide the Glow card in dashboards*, **On** or **Off**); the card is then available at once as a dashboard card, and the card file (about 320 KB) is loaded once on every page while it is on. After you switch it off, it is no longer loaded the next time the page is reloaded. The setting is stored in `.storage/tariffy.settings`.

### Name in the sidebar (from 1.33.5)

The sidebar entry is called **Tariffy** by default and can get your own name, for example "Household costs" or "Finances". An administrator enters it in the **Settings** tab (tile *Name in the sidebar*, then **Save**). It applies to **all** users, because Home Assistant has one sidebar entry for everybody (each user can only hide or reorder entries), and it only changes the label, not the function. Leave it empty or press **Default** for "Tariffy". The name is stored in `.storage/tariffy.settings`; at most 40 characters of plain text.
