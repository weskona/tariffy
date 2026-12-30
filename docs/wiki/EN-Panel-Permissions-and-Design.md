[🇩🇪 Deutsch](Panel-Rechte-und-Design) · 🇬🇧 English

# Panel: Permissions and design

This page explains **who sees and may do what in the Tariffy panel** (administrators and other users), how **theme, colours and icons** work in the Settings tab, what the **phone view** looks like, what you see when there are **no contracts** or **loading fails**, and what the panel deliberately does **not** do.

**Contents:**
- [Administrators and other users](#administrators-and-other-users)
- [Personal data](#personal-data)
- [Theme, colours and icons](#theme-colours-and-icons)
- [Phone view](#phone-view)
- [Empty state and error state](#empty-state-and-error-state)
- [Example: the same contract with two users](#example-the-same-contract-with-two-users)
- [What the panel does not do](#what-the-panel-does-not-do)
- [Troubleshooting](#troubleshooting)
- [See also](#see-also)

## Administrators and other users

**All users** of Home Assistant see the panel, but not everyone may do everything. What matters is whether the user account is an administrator in Home Assistant.

| | All users | Administrators only |
|---|---|---|
| View the tabs **Overview**, **Contracts**, **Costs**, **Forecast**, **History** | yes | yes |
| Tab **Settings** (theme, colours and icons, dashboard card, name in the sidebar, backup) | not visible | yes ([Panel backup](EN-Panel-Backup)) |
| Tab **Tax** (collect topics, deductible share and receipt) | not visible | yes ([Tax](EN-Tax)) |
| Contract details (click on a card or row) with the values of the contract | yes | yes |
| Customer number, meter number(s), MaLo ID with copy symbol | no | yes |
| Icons on the card and row (pencil, calendar, renew) and **"+ New contract"** | no | yes |
| **"Acknowledge warning"**, **"Acknowledge cancellation"**, Archive, Bring back | no | yes |
| **Add an old contract**, edit terms | no | yes |
| Change one-off items, instalments paid and outdoor meters | no | yes |
| Edit, delete, renew a contract, plan the next contract | no | yes |

The check exists twice: the panel hides the buttons and dialogs for other users, and the **backend checks it again**. A non-administrator cannot trigger the actions through the API either. For other users the block **One-time items** (and similarly the blocks Instalments paid and Outdoor meters) is only visible if there are entries.

> **Good to know:** If you see no buttons or no Settings tab, you are probably not signed in as an administrator. That is intended and not an error.

## Personal data

Personal details are only sent to administrators:

- **All users** do **not** get: customer number, meter numbers, MaLo ID, licence plate, notification target and internal markers. They are not even sent to the panel, other browsers never receive them.
- **Administrators** additionally see **customer number, meter number(s) and MaLo ID** in the block **Contract** of the contract details, each with a symbol to **copy** ("Copied" confirms it), provided they are entered on the contract. The **licence plate** and the **notification target** stay hidden even from them.
- The **backup file** contains personal data, see [Panel backup](EN-Panel-Backup).

## Theme, colours and icons

At the top of the **Settings** tab there is the section **Appearance** (administrators only). The tile **Appearance** has four buttons:

- **Auto:** The panel follows the **theme of Home Assistant** (light or dark, depending on profile, automatic switching or system setting). A change in Home Assistant applies at once, without reloading the page.
- **Light** and **Dark:** The panel stays in this theme, whatever Home Assistant is set to.
- **Home Assistant:** Like Auto, but it also takes the **background, tiles, lines and text colours** of your Home Assistant theme (`primary-background-color`, `ha-card-background`, `divider-color`, `primary-text-color`, `secondary-text-color`, `ha-card-border-radius`). The colours for credit, balance due and warnings stay fixed so they remain readable.

The choice is saved in your user account in Home Assistant and applies on all your devices. Whoever cannot change the setting (non-administrators) has **Auto**. The colours for credit, balance due and warnings are darker in the light theme so that they stay readable.

### Your own colours with a theme or card-mod

To set single colours yourself, define these variables in your Home Assistant theme (or with card-mod). Without an entry everything stays as before. The names apply in the light and the dark mode of the theme, and they also override the values from the **Home Assistant** button:

With glass themes that use semi-transparent cards, the **Home Assistant** mode also takes over the blur (`--ha-card-backdrop-filter`) for tiles and dialogs. Without a value in the theme nothing changes.

```yaml
my_theme:
  tariffy-bg: "#2b2019"          # background
  tariffy-tile: "#3a2d24"        # tile
  tariffy-tile-start: "#3f3027"  # tile gradient, start
  tariffy-tile-end: "#34281f"    # tile gradient, end
  tariffy-line: "rgba(255,255,255,.12)"
  tariffy-text: "#f1e6dc"
  tariffy-muted: "#b9a595"       # muted text
  tariffy-dim: "#8a7a6c"
  tariffy-field: "#3a2d24"       # input fields
  tariffy-radius: "14px"         # corners of the panel
  tariffy-green: "#6ee7b7"       # likewise tariffy-red, -orange, -blue, -gold, -cyan, -violet
```

The tile **Colours and icons** below it sets a **colour** and an **icon** for every contract type you use. The colour applies to icons, the cost split and legends, the icon to cards and rows; an icon you chose on the contract itself takes precedence. The **groups** (Energy & water, Phone & subscriptions and so on) colour the bar of the **Fixed costs per month** on the overview. **Reset all** sets everything back. For all users at once you enter colours and icons in the configuration of the dashboard card; **Copy as YAML** gives you the finished YAML for it.

Further down in the settings there are the tile for the dashboard card and the name in the sidebar (see [Panel overview](EN-Panel-Overview#dashboard-card-and-name-in-the-sidebar)) and the backup ([Panel backup](EN-Panel-Backup)).

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/english-costs.png" alt="Costs tab: the cost split with a ring chart and legend on top, below it the tables for metered contracts, flat-rate contracts and loans / financing (dark design)" width="100%"></p>

*Figure: The Costs tab in the dark theme.*

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/english-costs-light.png" alt="Costs tab: the cost split with a ring chart and legend on top, below it the tables for metered contracts, flat-rate contracts and loans / financing (light design)" width="100%"></p>

*Figure: The same tab in the light theme. The amounts for credit and balance due are tinted darker.*

## Phone view

The panel adapts to the width, not to the device: if it is narrow (under about 600 pixels, phone or narrow window), the tiles stand one below the other, the cards in two columns (below about 420 pixels in one), the tab bar can be scrolled sideways, and the tables become cards with one line per column. If the Home Assistant sidebar is hidden, a swipe to the right opens it. On a wide screen more cards stand side by side.

<table align="center"><tr><td align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/mobile-overview.png" alt="Overview on a phone: the tiles Fixed costs per month and Needs you one below the other, below them Next dates and the contract cards (dark design)" width="300"><br><sub>Dark</sub></td><td align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/mobile-overview-light.png" alt="Overview on a phone: the tiles Fixed costs per month and Needs you one below the other, below them Next dates and the contract cards (light design)" width="300"><br><sub>Light</sub></td></tr></table>

*Figure: The overview in the narrow view (German labels in this screenshot).*

You can see the individual tabs in the phone view on the pages [Panel overview](EN-Panel-Overview), [Panel costs](EN-Panel-Costs), [Panel contracts](EN-Panel-Contracts), [Panel history](EN-Panel-History) and [Panel backup](EN-Panel-Backup).

## Empty state and error state

While the panel is loading it says "Loading contracts …". Two states show that something is missing:

- **No contracts yet:** There is no contract. The panel shows "No contracts created in Tariffy yet." and, for administrators, the button **+ New contract**.
- **Loading error:** The panel shows "Tariffy is not reachable:" followed by the technical message from Home Assistant.

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/state-empty.png" alt="Panel without contracts: tab bar, below it the text No contracts created in Tariffy yet and the button New contract" width="100%"></p>

*Figure: The empty state (German labels in this screenshot).*

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/state-error.png" alt="Panel in the error state: the message that Tariffy cannot be reached with the reason Unknown command" width="100%"></p>

*Figure: The error state. In the screenshot it says "Unknown command." after it (a sample text from the test environment); in your Home Assistant the message that Home Assistant supplies is shown there.*

What you can do is in the section [Troubleshooting](#troubleshooting).

## Example: the same contract with two users

The contract **Strom Haus** shows the same for everybody in the overview: forecast −495 €, badge **Balance due**. The accounts differ like this:

| What | Administrator | Other user |
|---|---|---|
| Tab bar | Overview, Contracts, Costs, Forecast, History, **Settings** | Overview, Contracts, Costs, Forecast, History |
| Bar below the tiles | additionally **+ New contract** | only filters, sorting and view |
| Row Strom Haus in the Contracts tab | calendar and pencil icons before the arrow | only the arrow |
| Details window, block **Contract** | additionally customer number and meter number with copy symbol (if entered) | only provider, tariff, start, end, remaining term, reminder from |
| Block **One-time items** | items, pencils and **Add item** | only the items (switching bonus +80.00 €, broker's fee −25.00 €) |
| End of the details | **"Acknowledge warning"** | only the note "Raise the instalment to 127.66 € per month" |

## What the panel does not do

- It does not calculate anything itself but shows the values of the integration. All values are the same as those of the sensors ([Sensor reference](EN-Sensor-Reference)).
- It only writes through the dialogs of Home Assistant. These stay available unchanged under Settings → Devices & services → Tariffy; the sensors and buttons of the integration stay unchanged.
- There is no "Switch now" function: the switch to the next contract happens automatically on the planned date ([Panel contracts](EN-Panel-Contracts)).
- It does not archive or delete anything by itself.
- It does not send customer number, meter numbers, MaLo ID, licence plate and notification target to non-administrators.
- Only administrators change the theme (Auto, Light, Dark, Home Assistant) and the colours in the Settings tab; everybody else follows the theme of Home Assistant.
- The panel only exists once at least one contract exists.

## Troubleshooting

| Problem | Solution |
|---|---|
| No entry in the sidebar | Restart Home Assistant, hard-reload the page (Ctrl+F5). Check in your profile whether the entry is hidden, and whether an administrator renamed it (default: "Tariffy Glow"). Search the log for messages "Tariffy: panel": the panel can fail without disturbing the contracts. |
| Panel black or empty | Hard-reload the page (Ctrl+F5; on a phone: reload the page or clear the app cache). If that does not help: restart Home Assistant and search the log for "Tariffy: panel". |
| Panel shows the old interface or buttons are missing | Hard-reload the page, the browser cached the old file. |
| No buttons or no Settings tab | The actions and the Settings tab are for administrators only. |
| "The form could not be loaded" | Home Assistant was briefly unreachable or the contract is not loaded right now. Close the dialog and open it again. |
| "Tariffy is not reachable:" | Reload the page; if it persists, search the log for "Tariffy: panel" and report a bug. |
| Report a bug | With the [bug form](https://github.com/weskona/tariffy/issues/new/choose) and the exact version. |

More help in [Troubleshooting](EN-Troubleshooting) and [FAQ](EN-FAQ).

## See also

- [Panel overview](EN-Panel-Overview): the way into the panel.
- [Panel contracts](EN-Panel-Contracts): every action for administrators.
- [Panel backup](EN-Panel-Backup): backup and deleted contracts, administrators only.
- [Troubleshooting](EN-Troubleshooting): general help.
