# Changelog

All notable changes to Tariffy are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.37.0-rc.8] - 2026-12-22

### Added
- **Price history:** if a contract counts its consumption from a meter reading at the start of the contract, the "Price history" tile and the "Price from date" dialog now say that the price history does not yet apply to "Costs so far", balance and forecast in that case (Tariffy does not know how the consumption is spread over the price periods; it calculates with the contract price). Display only, nothing is calculated differently. Card 0.40.4.

## [1.37.0-rc.7] - 2026-12-21

### Fixed
- **Feed-in:** the annual reading dialog says "matches your reading" instead of "equal than your reading" when the sensor shows exactly your value. Card 0.40.3.

### Added
- **Design "Home Assistant":** tiles and dialog now take over `--ha-card-backdrop-filter` of the HA theme (blur for glass themes with semi-transparent cards). Without a value in the theme nothing changes.

## [1.37.0-rc.6] - 2026-12-21

### Fixed
- **Feed-in:** an annual reading entered afterwards for an already booked year (e.g. via the pencil in "Earlier billing years") is now applied: the year is recalculated from the reported reading (quantity, remuneration, balance) and shows the reading. Before, the reading was saved but the booked year stayed "calculated". Years with the network operator's bill figures are never overwritten. Card 0.40.2: the sensor difference line under a billing year is left-aligned under the year; when the annual reading is due, the tile button reads "+ Enter annual reading" and opens a new reading (the last one is changed under "Earlier billing years").


## [1.37.0-rc.5] - 2026-12-21

### Fixed
- **Feed-in:** entering an annual reading no longer fails on small differences between the meter and the sensor. The grid operator's meter reading counts, the sensor is only a cross-check with a tolerance of max(50 kWh, 3 %) in both directions. Only clearly wrong values (negative, not a number, date in the future or outside the contract) are still blocked. For a larger difference Tariffy asks with the figures and saves on "Save anyway". The calculation is unchanged: the year's amount is the reported reading minus the reading at the start of the year, and the next year starts at the reported reading.

### Added
- **Feed-in:** the sensor difference is shown: under every past billing year with a reading ("Meter 3,716 kWh · Sensor 3,692 kWh · Sensor 24 kWh lower (-0.6 %)", between two readings also the annual amount per sensor), live in the "Enter annual reading" dialog and in the "Annual reading" tile. Display only, nothing is calculated differently. Card 0.40.0.
## [1.37.0-rc.4] - 2026-12-21

### Added
- Glow card: new design choice **Home Assistant** (Settings → Design, fourth button; card configuration `theme: ha`). Like Auto it follows light/dark of Home Assistant, and it also takes background, tiles, lines, text colours and corner radius from your Home Assistant theme. The colours for credit, balance due and warnings stay fixed (issue 219).
- Glow card: the colours can be set from outside with CSS variables `tariffy-bg`, `tariffy-tile`, `tariffy-tile-start`, `tariffy-tile-end`, `tariffy-line`, `tariffy-text`, `tariffy-muted`, `tariffy-dim`, `tariffy-field`, `tariffy-radius` and the accents `tariffy-green`, `-red`, `-orange`, `-blue`, `-gold`, `-cyan`, `-violet`, in a theme or with card-mod. Without an entry the card looks exactly as before. Glow card 0.39.0.

## [1.37.0-rc.3] - 2026-12-20

### Changed
- Loan: a **special repayment works from the first rate after the end of its month** (issue 214). The rate of the same month still charges its interest on the old balance, as banks do (cut-off at month end). Example: a payment on 10th, 15th or 20th December counts from the January rate. The **remaining debt today** and "Repaid so far" still count it from its date. Applies to entered and planned special repayments, the repayment end, the interest and the preview. Contracts without special repayments are unchanged. The earlier rule (from the rate on or after the date) charged one monthly interest on the amount too little, about 25 EUR for 10,000 EUR at 3 %.

### Fixed
- Glow card (issue 183): fields that accept negative amounts (e.g. one-time items) have a **± button**, because the decimal keypad of the iPhone has no minus sign.
- Glow card (issue 183): the price history dialog and its tile labelled gas prices with **EUR/m³** when the gas meter counts in m³. Gas and electricity are priced per kWh, only water uses the unit of its meter. Glow card 0.38.1.

## [1.37.0-rc.2] - 2026-12-20

### Added
- Electricity and electricity HT/NT: **credit per kWh from a sensor** (issue 215), e.g. the Octopus SmartConnect bonus for smart-charged energy. Enter a cumulative kWh sensor and a rate (€/kWh) in the wizard (step "Prices", section "Credit per kWh"). The credit is quantity × rate, lowers the cost so far, the balance today and the forecast at the end of the term, and is shown as its own lines and tiles. A rate can apply **from a date**: new rates are added with "+ Enter a rate from a date" in the contract details (administrators only), each period uses the rate that applied then.
- The credited quantity is never counted higher than your consumption; the forecast uses the daily average of the quantity since the first rate and caps it at the projected consumption.
- Two new sensors **Credit (so far)** and **Credit quantity**, only for contracts with a credit sensor. A follow-up contract keeps the sensor and the latest rate.

### Changed
- Without a credit sensor every value is exactly as before. Glow card 0.38.0.

## [1.37.0-rc.1] - 2026-12-20

### Added
- Loan: **special repayments** (issue 214). A new tile in the contract details lists them; add, edit and delete them (administrators only) with a live preview of the remaining debt and the new repayment end. A special repayment lowers the remaining debt from the next rate on, the rate stays the same, the loan is repaid sooner. The remaining debt tile shows the repayment end and how much sooner it is, the interest tile the total interest and the saving.
- Loan: optional **planned special repayment per year** (amount and date) for the forecast only, and optional **end of the fixed interest period** with the remaining debt on that day.
- Four new loan sensors: **Repaid so far**, **Repayment progress**, **Repayment end** and **Remaining debt at the end of the fixed interest period** (only with a date).

### Changed
- Loan: **Paid so far** counts the rates only; special repayments count towards the principal repaid. Without entered special repayments every value is exactly as before.

## [1.36.0-rc.4] - 2026-12-19

### Fixed
- Glow card: amounts with a space after the minus sign (`- 175,95`) or a typographic minus (`−175,95`) are accepted, e.g. for one-time items. Fields that allow negative amounts no longer say "zero or greater" in their error message.
- Edit dialog, step "Price change": a hint now points to the price history in the contract details for the base price and for costs so far. Glow card 0.36.2.

## [1.36.0-rc.3] - 2026-12-18

### Fixed
- Feed-in details: on medium-width screens the third column wrapped under the first and left a gap. The three columns now fit from about 930 px and below that the third one spans the full width. Glow card 0.36.1.

## [1.36.0-rc.2] - 2026-12-18

Second release candidate. Fixes after feedback on 1.36.0-rc.1. **Existing contracts keep working**: only Feed-in contracts are affected.

### Added
- **Feed-in: contract end and minimum term are optional.** Without an end the contract runs open-ended (no remaining term, no reminder). The form suggests start + 20 years.
- **Feed-in: "Advance payment from date".** Changes of the monthly advance payment can be entered with a date; year closing and the previous-years preview use this history per year.
- **Feed-in: "Annual statement" dialog (pencil per year).** Enter reading day, meter reading, fed-in kWh, remuneration, metering fee and paid advances exactly as on the statement; empty fields stay calculated. Marked "per statement", never overwritten automatically, resettable.
- **Feed-in: "Total since start" tile** and new sensor **Feed-in total** (kWh, with remuneration, balance and years as attributes).

### Fixed
- **Feed-in: first previous year** is now computed from the start value (reading at year end minus start value) when set, cross-checked against the statistics (hint on deviation). Years not fully covered by statistics are marked "(from dd.mm.)" instead of using a later value as year start.
- Paid advances of previous years are taken from the advance history, not from today's advance.
- Layout of the Feed-in details: single-line rows, three aligned columns, saldos green/red, no "-0,00 €".

## [1.36.0-rc.1] - 2026-12-18

Release candidate of the next version. Please report problems with the bug report form and mention this exact version. **Existing contracts keep working**: nothing in your existing contracts, figures or sensors changes. The new contract type **Feed-in** only exists for contracts you create yourself.

### Added

- **New contract type *Feed-in* (issue 200).** Tracks the feed-in tariff of your solar plant: energy fed in (from a counting sensor, protected against meter resets, unavailable sensors and impossible jumps), rate per kWh (fixed or from a sensor; an invalid sensor value falls back to the last valid and then the fixed rate, never to 0), optional two tiers by plant size (kWp), metering fee, forecast for the billing year (by last year, otherwise linear) and the balance. **Plus means you receive money, minus means you pay.** The billing year is the calendar year (or the contract year); the contract keeps running for the whole term and every finished year is **closed automatically** into the history, optionally carrying the balance over. Income is not part of the costs of your other contracts. **Annual reading:** the grid operator usually settles up to the meter reading of a day in December; enter that day and value (in Tariffy Glow or the options form of the contract) and the year ends there, the rest of the days until 31 December count in the next year, even when entered after the year change. A note appears from 1 December while nothing is entered. Seven sensors, creating and editing in Tariffy Glow (card 0.35.0), wiki page *Contract: Feed-in*. **Previous years on demand:** a button in the history calculates earlier billing years from the long-term statistics of the feed-in meter (preview first, marked *calculated*, existing years are never overwritten), and a pencil per year lets you enter the reading day and value for earlier years (value suggested from the sensor history). Contract identifiers are no sensors or attributes.

### Fixed

- **Tariffy Glow: the green leaf of a green-electricity contract is shown in the contract overview again.** The panel did not receive the setting (`oekostrom`), so the leaf only appeared in the dialog for creating and editing. It now shows next to the contract name in the list, the details and the tiles. Display only; no figure changes.

## [1.35.1-rc.1] - 2026-12-18

Release candidate of the next version. Please report problems with the bug report form and mention this exact version. **Existing contracts keep working**: only the display of Tariffy Glow changes (card 0.34.0); nothing in your contracts, figures or sensors is touched.

### Changed

- **Tariffy Glow: the density switch is called *Compact | Extended*** instead of *Current | Extended*.
- **Tariffy Glow on a phone: the overview filters are two selection lists**, *Contract type* and *Label*, instead of many buttons. On wide screens the buttons stay. New is the filter **No label**, which shows the contracts without a label (only if there are labels at all).

### Fixed

- **Tariffy Glow on a phone: the sort bar of the overview and the contracts wraps** instead of making the page wider than the screen. Because of this the contract pop-up opened too large and had to be zoomed out; it now adapts to the width and height of the screen.

## [1.35.0] - 2026-12-18

# ⚠️ IMPORTANT – PLEASE READ BEFORE UPDATING ⚠️

# 🔴 FOUR SENSORS ARE REMOVED: CUSTOMER NUMBER, LICENCE PLATE, METER NUMBER, METER NUMBER (NT) 🔴

# 🔴 AUTOMATIONS, TEMPLATES AND DASHBOARDS THAT USE THEM SHOW "ENTITY NOT FOUND" 🔴

**Why.** Every Home Assistant user can read the state and the attributes of a sensor, and the recorder stores them. Contract identifiers belong to the administrator only. The panel and the diagnostics already withheld them from non-administrators; now the sensors do not carry them any more either.

**What is gone.** The sensors *Customer number*, *Licence plate*, *Meter number* and *Meter number (low tariff / NT)*, and the attributes `kundennummer` and `marktlokation` of the sensors *Unit price* and *Next switch*. **When the contract loads, the old entities are deleted from the entity registry**; their history is gone with them. If an automation, a template or a dashboard used one of them, change it before you update.

**What stays.** The values themselves stay in your contracts, in the backup and in the panel (block *Contract*), where **only administrators** see them. Nothing in your figures changes.

**Everything else:** existing contracts keep their figures unless you use one of the new features or enter a price history yourself.

This release brings together the release candidates `1.35.0-rc.1` to `1.35.0-rc.6`.

### Removed

- **The sensors *Customer number*, *Licence plate*, *Meter number* and *Meter number (low tariff / NT)* are removed**, and the attributes `kundennummer` and `marktlokation` are gone from the sensors *Unit price* and *Next switch*. See the notice above.

### Added

- **Car insurance: the next contract has the car details.** The next-contract form (Home Assistant and Tariffy Glow, there as the new step *Vehicle*) takes **licence plate, allowed kilometres per year, no-claims class liability, comprehensive cover, no-claims class comprehensive and both excess amounts**. Empty fields keep the value of the current contract; the other categories and kinds of insurance do not get these fields.

### Changed

- **Price history (step 3): forecast and instalment recommendation use it** (issue 183) for electricity, electricity HT/NT, gas and water. The rest of the term is split at each entry of the price history (also at announced prices in the future); every piece is worked out with the unit price and the base price that apply then, the expected consumption still comes from the chosen forecast method. The total costs of the term are the cost so far plus these pieces, so the forecast balance, the instalment recommendation and the instalment for the next term follow. A price change entered in the contract (*Enter a price change*) now counts like an entry of the history; if the history has an entry for the same day, it wins. Entries after the end of the term change nothing. **Without entries, and for everything that cannot be worked out unambiguously, the figures are exactly those of before**: market-price tariffs, price from a cost statistic, tiered prices, day/night rate, water with outdoor meters or without a fixed wastewater price, a manual start value, PV self-sufficiency, dual tariff and water with the forecast method *History*, or a missing meter statistic for an entry in the past.
- **Tariffy Glow: creating a contract uses the steps for every category.** Choose the category, then pages with *Step n of m*, a short explanation and required fields (*); **Next** stays disabled until they are filled, the last page has **Create contract**. Internet, mobile, streaming, other, insurance (a car insurance with the step *Vehicle*), house costs, leasing and loan follow electricity, gas and water. The contract is named after the tariff (loan: the label, otherwise the bank; a tariff is not required there, but loan amount, term and nominal or effective interest rate are). Home Assistant's own form runs in the background, so validation and saved values are unchanged.
- **Tariffy Glow: editing a contract uses the steps of creating for every category.** Chips at the top jump to any step, **Save** is available on every step and *Delete contract* on the last one; the category cannot be changed. If the form contains anything unexpected, the previous dialog opens.
- **Tariffy Glow: planning the next contract uses the steps.** The long form becomes pages with chips at the top: *Switch*, *New plan*, *Prices* and, where there is something to take over, *Handover* (car insurance: *Vehicle*); **Save** is available on every step. Only the switch date is required. **A switch date left empty no longer removes the plan**; there is a button **Remove next contract** on the last step (with a confirmation). Renewing (*Renew contract*) keeps its dialog.

### Fixed

- **Car insurance: the no-claims classes, the comprehensive cover and the excess amounts are no longer lost at a tariff switch.** Until now only the licence plate and the kilometres per year were kept; the other details disappeared when the next contract took over. They stay now (or take the value planned in the next contract).

## [1.34.0] - 2026-12-17

# ⚠️ IMPORTANT – PLEASE READ BEFORE UPDATING ⚠️

# 🔴 THE STANDARD PANEL IS GONE – TARIFFY NOW HAS ONLY THE GLOW PANEL 🔴

# 🔴 SOME "INSTALMENTS PAID" TOTALS IN THE HISTORY ARE CALCULATED DIFFERENTLY 🔴

**1. Standard panel removed.** Until now Tariffy had two sidebar entries (*Tariffy* and *Tariffy Glow*). **From this version on only the Glow panel is left**, and it takes over the name **Tariffy** (a name you chose yourself in the settings stays). The old address `/tariffy` still opens the Glow panel, so bookmarks and links keep working. Nothing was stored in the old panel: contracts, settings, backups and the Glow card for dashboards are untouched.

**2. New sums for instalments.** In the history of a meter contract (electricity, gas, water) with payments entered under *Instalments by payment*, **"Instalments paid" of an earlier term is now exactly the sum of your entered payments** (before it was weighted by days and could be off by a few euros). The length of a term now counts whole calendar months (a calendar year is 12 months, before 11.99). **Values you have saved stay as they are**; only what the dialog works out itself (marked "Calculated") changes, and only when you save the term again.

**Everything else:** existing contracts keep their figures unless you use one of the new features. Gas contracts in `kWh`, `therm` or `MBtu` show corrected costs (see below).

This release brings together the release candidates `1.34.0-rc.1` to `1.34.0-rc.7` and `1.33.6-rc.1`.

### Removed

- **The former standard panel is gone, Tariffy has only the Glow panel now.** See the notice above. The files of the standard panel are no longer shipped.

### Added

- **Price history for electricity, electricity HT/NT, gas and water (issue 183).** In the contract details there is a collapsed block **Price history**. With **Enter a price from a date** you note from when the unit price (low tariff, wastewater price) or the base price changes, also in the future, for example an announced increase; empty fields stay unchanged. Each day counts once, up to 40 entries, administrators only. It is kept when you edit a contract, it starts again with a tariff switch and it is part of the backup.
- **"Cost so far" uses the price that applied in each period.** With entries of the price history between the contract start and today, the term is split at each entry; the consumption of each period comes from the statistics of the meter (the meter reading on that day) and is multiplied by the price of that period, the base price counts per period. **Before the first entry the contract's price applies**, so enter the earlier price from the contract start as well. The balance so far follows the new cost figure. **Without entries, with entries that start in the future only, and for everything that cannot be worked out unambiguously, the figure is exactly the one of before**: market-price tariffs, price from a cost statistic, tiered prices, day/night rate, water with outdoor meters or without a fixed wastewater price, a manual start value, or a missing meter statistic on one of the days. The block shows whether the history is used. Forecast and instalment recommendation do not use it yet.
- **Contact data and notes for every contract.** New optional fields: **Contract number**, **Customer portal (link)**, **Cancellation e-mail address**, **Cancellation postal address**, **Provider phone number** and **Note**. They are for documentation only. The portal link must start with `https://`, the e-mail address is checked, and every field has a length limit. Like the customer number they are personal details: the panel sends them to administrators only, the diagnostics redact them, and they are part of the backup. A backup file with an invalid link or e-mail address still loads: only that field is dropped.
- **Dual tariff (HT/NT): annual usage per tariff and an annual cost estimate.** New optional fields **Annual consumption high tariff (HT)** and **Annual consumption low tariff (NT)**. With both filled in and both prices entered, the sensor *Unit price (low tariff / NT)* shows the attribute `ht_nt_jahreskosten` next to `verbrauch_ht` and `verbrauch_nt`. If the field *Annual usage* is empty, the sum of both counts as the annual usage. Contracts without the new fields are unchanged.
- **Car insurance: no-claims classes, comprehensive cover and excess (issue #189).** New optional fields **No-claims class, liability**, **Comprehensive cover** (none, partial cover or fully comprehensive), **No-claims class, Kasko**, **Excess, partial cover** and **Excess, fully comprehensive**. They only document the contract. Existing contracts do not change.
- **Tariffy Glow on a phone: menu button next to the name.** When Tariffy Glow is open as a panel and the Home Assistant sidebar is hidden (narrow screen), a button with three bars appears to the left of the name and opens the sidebar. The swipe to the right keeps working.

### Changed

- **Creating a contract is a step-by-step assistant for electricity, electricity HT/NT, gas and water.** **+ New contract** asks for the category (tiles), then guides you through six steps: provider and tariff, contract terms (end date and reminder text are calculated), prices, consumption, and appearance and reminder. Required fields are marked and **Next** stays disabled until they are filled in; a hint warns if a contract with the same provider and tariff already exists. The assistant uses the same Home Assistant form in the background, so validation and saved values are unchanged. All other categories keep the previous dialog.
- **Editing a contract uses the same steps as creating one (electricity, electricity HT/NT, gas, water).** The pencil opens the steps already filled with the saved values. Chips at the top jump to any step, **Save** is available on every step and *Delete contract* on the last one. The category cannot be changed. If the form contains anything unexpected, the previous dialog opens.
- **The sidebar entry is now called "Tariffy"** (a name you chose yourself stays).

### Fixed

- **Gas in kWh, therm or MBtu: costs were far too high with a meter sensor.** For a gas contract with the unit `kWh`, `therm` or `MBtu`, calorific value and state number must not be used, but with a meter sensor the consumption so far, the forecast, the instalment recommendation and the history were still multiplied by them, about 10.5 times too much with the default values. Now they apply only to `m³`, `CCF` and `ft³`; `kWh` is not converted and `therm` and `MBtu` use their fixed factors. **Contracts in `m³`, `CCF` and `ft³` are not changed.**
- **History: "Instalments paid" of an earlier term did not add up the entered payments (issue #169).** 14 payments of 25.28 € and one of 150 € gave 500.79 € instead of 503.92 €, and the balance was off by the same amount. Now every payment of the term counts with its amount. **Values you have saved stay as they are.**
- **History: the length of a term counts whole calendar months.** 1 January to 31 March of the next year is 15 months (before: 14.95), a calendar year is 12 months (before: 11.99). This affects the calculated *Cost* and the calculated instalments paid without entered payments by a few cents up to about one euro per term, and only when you save the term again.
- **Tariffy Glow, new contract:** under *More options* on the *Prices* page there was a category field although the category is already chosen. It is gone.

## [1.33.5] - 2026-12-10

This release brings together the release candidates `1.33.5-rc.1` to `1.33.5-rc.6`. **Existing contracts keep working**: nothing changes in your contracts, figures or sensors. The two new options are off or at their default: the card for your own dashboards is **off**, the sidebar entry keeps the name "Tariffy Glow".

### Added

- **Tariffy Glow card on your own dashboards (#172), off by default.** Tariffy Glow can now be used as a normal dashboard card (`type: custom:tariffy-glow`) without opening the panel. For this, Tariffy can load the card on every Home Assistant page. An administrator switches it on and off in the Tariffy Glow settings (*Provide Glow card in dashboards*); it takes effect **at once**. Only after you switch it off, the card is no longer loaded the next time a page is reloaded. The setting is stored in `.storage/tariffy.settings` and is removed again when the last contract is unloaded. While it is on, the card file (about 320 KB) is loaded once on every page.
- **Own name for Tariffy Glow in the sidebar (#178), default unchanged.** An administrator can give the sidebar entry "Tariffy Glow" a name of their own, for example "Household costs", in the Tariffy Glow settings (*Name in the sidebar*). The name applies to all users, because Home Assistant has one sidebar entry for everybody, and it changes only the label, not the function. The sidebar shows the new name **at once**; *Default* restores "Tariffy Glow". The name is stored in `.storage/tariffy.settings` (at most 40 characters of plain text). The classic panel keeps its name.

### Changed

- **The Glow card now lives in this repository.** Until now Tariffy copied the card from deepblue120's own repository (`glow-dashboard-tariffy`) and updated it automatically. From now on the card is part of Tariffy and is maintained here, together with deepblue120, who keeps the full history of his work (34 commits; the history of the card is in `docs/glow-card/CHANGELOG.md`). The card looks and works as before. The automatic copying is gone, and two small checks (all texts translated, no input readable as HTML) now run on every change of the card. If you installed the card separately in HACS or in `/config/www`, you can remove that copy; Tariffy already brings the current one (card version 0.24.2).
- **README and wiki describe the current panel.** The text of the panel pages (overview, costs, contracts, history, backup, permissions and design) describes the current panel and its tabs Overview, Contracts, Costs, Forecast, History and Settings (the backup is a section of Settings). All screenshots (README, wiki, dark and light, German and English, phone and desktop, dialogs) are new and come from the current panel. New script `tests/frontend/screenshots-glow.mjs`, a preview page `tests/frontend/glow-preview.html` and `tests/frontend/shrink-png.py`.

### Fixed

- **History: the payments of an earlier term did not show (#169).** If you open an earlier term of a contract in the History tab (the pencil) and it has no instalments by payment yet, the section "Instalments by payment" said "Enter the start and the end of the term to see its payments", although both dates were filled in. The list only appeared after you changed a date. It now shows its payments right away. Terms that already have amounts, and the amounts saved, are unchanged: nothing is stored unless you type an amount.
- **Glow settings: no wrong state after a failed read.** If the state of the dashboard card and the sidebar name cannot be read (for example a dropped connection), the settings show the error with a button *Try again* and keep the switch and the name field disabled. Before, they showed "off" and an empty name, and saving then could overwrite the stored name.
- **Switching the card and renaming the sidebar entry at the same moment can no longer overwrite each other.** Changes to the settings are now processed one after the other.
- **If the new sidebar name cannot be registered, the entry stays.** Home Assistant used to be left without the Tariffy Glow entry until the next restart; now it falls back to the default name "Tariffy Glow" and logs a warning.
- **The Tariffy logo is readable again in HACS.** HACS ignores the light/dark switch of the README, so the dark lettering of the logo disappeared on a dark background. The README now uses one logo (blue-violet lettering) that reads on both. The brand images of the integration are unchanged.

## [1.33.4] - 2026-12-10

> **Important: Tariffy Glow will replace the classic panel.** Tariffy Glow, the second sidebar panel that comes with this release, is the future interface of Tariffy and **will definitely replace the classic panel in a later version**. The classic panel stays in this version and keeps working unchanged, so nothing is taken away from you now. The removal will be announced here in the changelog before it happens. Please try Tariffy Glow already and report what is missing as an issue.

This release brings together everything that was tested in the betas `1.33.3-beta.1` to `1.33.3-beta.9` and the release candidates `1.33.3-rc.1` to `1.33.4-rc.5`. **Existing contracts keep working**: the new fields and options are optional and empty or off by default. Figures change only where a fix is described under *Fixed* (for example the forecast in the first days of a term, the old term at a switch, the projection of a contract without an end, the double count on a debit day).

### Added

- **Second sidebar panel: Tariffy Glow (community interface by deepblue120).** The community card is bundled (v0.22.0) and registered as an additional panel next to the classic one, no separate installation needed. Existing installations keep working and gain one extra sidebar entry; the classic panel is unchanged. Tariffy Glow brings a light and a dark design, sorting and grouping of the contract list, a switch *Current | Extended*, group tables in the Costs tab, price per unit per term and per calendar year in the history, editing the history by hand, a forecast of the rest of the term, planning an instalment change, advice for the next term, loan, water and PV details, and the monthly bill for electricity without instalment. On a phone a swipe to the right opens the Home Assistant sidebar. A daily workflow proposes updates of the bundled card as a pull request; nothing is released automatically.
- **Carry over the balance to the next contract (#141, requested by tejay4haos).** New optional box **Carry over the balance (credit / amount due) of the previous term** in the **Next contract** dialog (electricity and gas, off by default). At the switch Tariffy then creates a one-off item "Carry-over from the previous term" with the balance of the old term, dated at the new start. It counts in the balance of the new term, not in the total cost, and is settled by entering the annual or final bill as a one-off item. **Existing contracts are not changed**: without the box nothing is carried over.
- **One-off items: tick box "Count in the forecast" (#141, requested by tejay4haos).** In the dialog **Add one-off item** / **Edit one-off item** an item can be marked to count in the forecast at the contract end and in the instalment adjustment, for example a credit taken along from an earlier contract that was booked by hand. Like the automatic carry-over it does not count in the total cost. Without the tick box nothing changes: all existing items stay as they are.
- **Group contracts and see their costs together (#147, requested by torstenettl82-afk).** New optional field **Group** in the contract form (a free name). Contracts with the same group name are added up in a table of their own in the **Costs** tab of the panel (cost so far, balance today, forecast, instalment, with a total), for example the parts of one water bill. The contracts stay independent, the grand total counts them once. The group stays at a switch to the next contract. **Existing contracts are not changed**: without a group nothing appears.
- **Wiki: example for cistern water** (wastewater only) on the page Contract water.
- **Price development of metered contracts (#149, requested by torstenettl82-afk).** In the History tab every contract with a meter (electricity, electricity HT/NT, gas, water) now shows the **price per unit** of each term, with the running term as the top row, and a switch **By term | By calendar year**. The year view counts a term over New Year in part by days (as in the cost split) and shows the average price weighted by consumption, the consumption and the cost. For terms that enter the history from now on, Tariffy also stores the **wastewater price** (water) and the **low-tariff price** (HT/NT); older terms keep these values empty. It is only a view: existing data and sensors are not changed.
- **Forecast from the meter's own history for electricity and gas (#155, requested by Uhl23haos).** New optional field **Forecast method** in the contract form (also when you edit a contract and it is kept at a switch to the next contract). **Linear** is the default and works as before. **From last year's meter history** takes the rest of the term from the same period of the previous year, scaled by how much you use now compared to then (damped at the start of a term, when little of the year has been seen). Cost forecast, balance at contract end and the instalment adjustment use this value. It needs the long-term statistics of the consumption sensor for last year and otherwise falls back to linear on its own. **Without the option nothing changes**, for existing contracts as well as new ones. The sensor "Refund / balance due at contract end" shows the attributes `prognose_methode_verwendet`, `prognose_linear` and `prognose_historie` only when the option is chosen. Not available yet for water and for electricity with high/low tariff; with PV self-sufficiency, the PV self-sufficiency applies. See the wiki page Instalments and costs.
- **Forecast from the meter history also for electricity with high/low tariff and for water (#155).** The **Forecast method** field now appears in the contract form for these two kinds as well. For high/low tariff each register is forecast on its own and the mixed price follows the forecast ratio of high to low tariff. For water the main meter and every outdoor meter are forecast from their own history of the previous year (litre meters are converted); an outdoor meter without statistics is extrapolated linearly. Missing statistics always mean a fallback to linear. **Without the option nothing changes**, for existing contracts as well as new ones. See the wiki page Instalments and costs.
- **More forecast methods (#155).** The **Forecast method** field has three new choices: **Average of the last two years** and **Average of the last three years** of the meter history (years with complete statistics only, a single outlier year is smoothed) and **Annual usage with monthly profile** for contracts without statistics: your **Annual usage** is distributed over the twelve months by a standard profile (household electricity, heating gas, water without garden) or by your own twelve values in the new field **Own monthly shares (%)**. The new attribute `prognose_profil` and the number of years in `prognose_historie.jahre` show what was used. Everything falls back to linear when data is missing. **Without the option nothing changes**, for existing contracts as well as new ones. See the wiki page Instalments and costs.
- **Forecast by month, price change within the term, display in the panel (#155).** With a chosen forecast method the sensor "Refund / balance due at contract end" gets the attributes `prognose_monate` (expected consumption and energy costs for each month of the rest of the term), `prognose_verteilung` and, with a price change, `prognose_preiswechsel`. New optional fields **Price change during the term: from** and **New energy price** (electricity and gas with a single price): the forecast is split on that day and the costs at contract end use the average price. The panel shows method, distribution, price change and the months in the contract details (tab Contracts). New wiki page "Forecast" with examples and all fallback rules. **Without a chosen method or price change nothing changes**, the panel data of existing contracts stays exactly as it was.
- **Plan a price increase in advance.** In the details of a contract with instalments, the block *Instalments paid* has a new button **Plan a change**: enter the day in the future and the new amount per payment (for example a streaming price increase announced for 12 January). Until that day nothing changes; on the day Tariffy takes the new amount over by itself, counts the payments before it with the old amount and the ones from that day with the new one, and removes the plan. The plan can be edited or removed any time. It is not a successor contract. Existing contracts and their figures stay exactly as they are until you enter a plan.

### Changed

- **Panel: the notification target is a real drop-down.** In the contract form the field **Notification target (notify service)** was a text field that only offered the services as suggestions once you cleared it. It is now a drop-down with all notify services of Home Assistant, "- none -" and "Other value (type it in) ...", which shows a text field for a service that is not listed. Stored values and the way they are sent stay the same.
- **A release is only created after its checks passed.** The release workflow now waits until the validation of the commit (HACS action, hassfest, tests, ruff, release script tests) has passed. Before, the release could be created while the checks were still running. This is what the HACS checklist asks for. A tag pushed by hand is not held back.
- **Minimum Home Assistant version in `hacs.json` is 2026.6.0.** The README and the wiki have said "Home Assistant 2026.6 or newer" for a long time; `hacs.json` said 2025.8.0. Both now say 2026.6. HACS no longer offers new versions to installations with an older Home Assistant; installed versions keep working.
- The validation workflow runs with read-only repository rights.
- **One-off items: clearer total row (#141, noted by tejay4haos).** The row under the items was called "Balance". It is the sum of all items over all terms without the automatic carry-over, so it did not match the balance of the running contract. It is now called **Total over all terms**. An item dated before the start of the running term carries the note **earlier term** (it only counts in the total cost, not in the balance of the running contract). Only labels change, no calculation.
- **Consumption "Last period" shows its dates.** In the consumption block the row now names the term it belongs to, for example "Last period (01.10.–30.11.2026)", taken from the last term in the history. The value and the recommended instalment are unchanged.
- **Wiki: why the two recommended instalments can differ.** The page Instalments and costs now explains that "Monthly payment (recommended)" is based on the frozen last term and "Instalment adjustment (recommended)" on the linear projection of the running term.

### Fixed

- **The old term ends the day before the switch (#140).** At a switch to a next contract the old term was put into the history with the contract end that was entered, for example 31 Dec, even when the next contract started on 1 Dec, so the terms overlapped. The old term now ends the day before the switch. A contract without an end date still ends on the switch day, as before.
- **A carried-over balance counts in the forecast (#141).** The carry-over item (box "Carry over the balance of the previous term") now also enters the forecast at the contract end and the recommended instalment adjustment, not only the balance so far. Other one-off items (bonus, bill) stay out of the forecast as before. Contracts without a carry-over are not changed.
- **The forecast in the first days of a term (#141).** The projected consumption (and with it the forecast at the contract end, the balance due and the recommended instalment) divided the consumption so far, which reaches up to now, by whole elapsed days only. In the first days of a term this overestimated the forecast by up to a factor of two and made it rise during the day and fall back at midnight (one contract showed a balance due of 731 € in the morning and 1,053 € in the evening). In the **first 14 days** of a term the running day now counts in part. After that everything is calculated exactly as before, so the figures of running contracts do not change.
- **Contract without an end, older than a year: the projection showed less than the consumption so far (#141).** Without a contract end Tariffy always projected onto 365 days from the average since the start, so a contract running for 14 months showed for example 5,400 kWh so far but 4,500 kWh projected. Now the actual consumption of the last 365 days (up to yesterday, from the long-term statistics) is used; without statistics, with PV self-sufficiency and for contracts with an end or younger than a year nothing changes. Cost forecast and balance use the new value.
- **Successor contract that starts on the day of a debit: that payment was counted twice.** A monthly flat contract (for example a streaming subscription paid on the 12th) whose successor contract begins on the 12th counted the debit of that day in the old term and again as the first payment of the new one. The old term now counts only up to the day before the successor contract begins. Debits on earlier days, contracts without a successor and all other contracts stay exactly as they are.
- **`prognose_linear` was empty when the chosen forecast method fell back to linear (#155).** With a forecast method chosen but no usable statistics (meter history too short or only coarse values), the forecast sensor showed `prognose_linear` as empty, although it is documented to always hold the linear value. It now holds the linear forecast whenever a method is chosen, so the methods can always be compared. Contracts without a chosen method (the default) are unchanged; they do not have these attributes.
- **Water contract without an end, in its first year: "lower the instalment to half" (#141).** A few weeks before the end of the first year the whole expected credit fell on one month, and the classic panel recommended an instalment far too low. Because such a contract has no remaining days, the panel did not use the amount for the next term that Tariffy already calculates. It now says that the contract year is almost over and shows what fits for the next year. Contracts with an end are unchanged.
- **Contract without an end, older than a year: clearer label.** The value that was labelled "Projected for the term" is the consumption of the last 365 days. The panel now says **Last 365 days** (and in the list "last 365 days"). Other contracts are unchanged.
- **Contract without an end, older than a year: no instalment advice any more (#141).** After the first year such a contract has no remaining term over which the difference could be spread, so the advice ("Instalment adjustment (recommended)") disappeared. It now recommends the instalment that fits the costs of one year (the consumption of the last 365 days at the current prices plus twelve months of base price, divided by 12), in the panel and on the sensor. Contracts with an end and contracts in their first year are unchanged. If you have the instalment warning switched on, its message can now name this amount.
- **History marks a balance that was carried into the next term (#141).** If you carried the balance of a term over to the next one, the finished term still shows its own balance and the running term shows it again as part of its balance. The row of the finished term now carries the note "→ carried into the next term", so the amount is not read as counted twice. Display only: nothing is stored or calculated differently.
- **Gas contract without a meter sensor: the history shows the unit you chose (#169).** The consumption of a term was always shown in m³, even if you had chosen kWh in the gas settings. Without a sensor the panel now names the unit from the settings; with a sensor it still names the sensor's unit.
- **Streaming: one-time items can be added (#168).** The block "One-time items" was hidden for a streaming contract that had none, so cashback could not be entered. It is shown now, a credit counts as a positive amount.

## [1.33.2] - 2026-11-30

This release brings together everything that was tested in the betas `1.33.2-beta.1` to `1.33.2-beta.4`. **Existing contracts keep working without any change**: the new fields and the new switch are optional and empty or off by default. The only automatic difference: the unit price of a dynamic tariff with a consumption sensor is now weighted by consumption and can change slightly (see below).

### Added

- **Electricity without instalment: monthly bill (#130, suggested by PXLJAKE).** New switch **No instalment (billed monthly by consumption)** on electricity contracts (single register), for suppliers like Tibber, Rabot or Octopus that bill exactly what you used every month. Before, an instalment of 0 showed the whole cost as a growing "balance due". With the switch on, the sensors **Instalment**, **Installment total (contract term)**, **Refund/balance due**, **Instalment (recommended)** and **Instalment adjustment** are not created, and two new sensors are: **Cost (this month)** and **Monthly bill (forecast)** (need a consumption sensor). The price of the month comes from the supplier's cost statistic if set, otherwise from the consumption-weighted price of this month, otherwise from the unit price. The panel shows the monthly bill instead of the balance and hides the instalments paid. The switch is carried to the next contract (box **No instalment new**, starts with the current value), the finished term goes to the history without instalment and balance, and the backup keeps it. **Existing contracts are not changed**: the switch is off by default, and without it everything is calculated and created exactly as before. Turned on for an **existing** contract, the old instalment sensors are not deleted automatically (their history stays); they show as "no longer provided" and can be removed by hand under Settings → Entities, and they come back when the switch is turned off. If the month's consumption is larger than the consumption since the contract start (a missing reading in the statistics, see #126), both monthly sensors show "unknown".
- **Electricity: unit price from the supplier's cost statistic (#130, suggested by PXLJAKE).** New optional field **Supplier's cost statistic** on electricity contracts (single register), also for the next contract. Some integrations record what each hour really cost, for example the official Tibber integration (`tibber:energy_totalcost_…`). With a consumption sensor Tariffy then takes the unit price from it: sum of the cost ÷ sum of the kWh of your own meter, over the hours the supplier has already reported. That covers quarter-hour prices and keeps working while the price sensor is unavailable; no price sensor is needed and no markup is added. Tibber's statistic also contains the fixed fees, so the base price should then be 0. The sensor **Unit price** gets the attribute `arbeitspreis_abrechnung`. With consumption for less than 80 % of the cost hours the price sensor or the entered price stays. **Existing contracts are not changed**: the field is empty by default, and without it everything is calculated exactly as before.
- **Notice period in days (#133).** In the contract form you can enter the notice period in days (for example 14 days to the end of a month), in addition to the months. Months and days add up. "Cancel by", the reminder date and the panel use both. Contracts with a notice period in months stay as they are.
- **Own title and text of the cancellation reminder.** Two optional fields replace the standard title and text of the reminder (persistent notification and push). The placeholders `[vertrag]`, `[ende]` and `[kuendigung_bis]` are replaced. Empty = the standard message as before.
- **Time of the cancellation reminder.** An optional time: on the day it is due the message comes only from then on (for example 09:00). Empty = at the first update of the day as before. The sensor "Cancellation reminder" gets the attributes `kuendigungsfrist_tage` and `uhrzeit`.

### Changed

- **Dynamic tariff: consumption-weighted unit price (#130, suggested by PXLJAKE).** With a price sensor (Tibber, aWATTar, ...) **and** a consumption sensor, the unit price is now the average of the hourly prices **weighted by your consumption** (every hour counts as much as you used in it), like the bill of a dynamic tariff. Cost so far, forecast and the recommended instalment use this more precise price. Without consumption data (and with the dual tariff HT/NT) nothing changes: the simple mean is used. The sensor **Unit price** gets the attributes `arbeitspreis_mittelwert` and `arbeitspreis_gewichtet` for comparison. **Note:** for existing dynamic tariffs with a consumption sensor the unit price and the values derived from it can change slightly.
- **Dynamic tariff: price sensors without a mean.** Many price sensors have no mean in the statistics (for example `state_class: total` or none). Before, Tariffy silently kept the fixed unit price; now it uses the hourly state instead.

## [1.33.1] - 2026-11-28

This release brings together everything that was tested in the beta `1.33.1-beta.1`. **Existing contracts keep working without any change**; the sensor values and the calculation are the same.

### Changed

- **Recommended instalment after a contract switch (#126).** If you entered your own consumption for the previous term in the History tab, "Instalment (recommended)" now uses that value and the real length of that term. Before, only the consumption frozen automatically at the switch counted; if the meter statistics did not reach back to the contract start, that value could be the whole meter reading (for example 5101 m³ instead of 11 m³) and the recommendation was far too high. Without an own value nothing changes.
- **"Adjust the instalment" a few weeks before the contract end.** Under **2 months** of remaining term the whole expected balance due (or credit) would fall on one month, so the panel recommended absurd monthly amounts (for example 381 € instead of 43.50 €; reported in the forum). Now the panel says **"Only 33 days left: the balance due of about 367 € comes with the final bill. For the next term about 74 € per month fits."** The column "Recommended" in the tab Costs, the red note on the card and the notification of the instalment warning follow the same idea. The **value of the sensor** "Instalment adjustment (recommended)" does not change (automations keep working); it gets the attributes `kurz_vor_ende` and `abschlag_naechste_laufzeit`.
- **Water contract with an outdoor meter: the price rows.** "Water price incl. wastewater" showed the weighted price of the main meter (for example 4.74 €/m³) and looked like a wrong price. It now shows the **full price** (fresh water plus wastewater); the weighted price the costs are worked out with is a row of its own, **"Mixed price (with garden water)"**.
- **Outdoor meter (garden, pool): the price field is prefilled** with the fresh-water price of the contract and says "without wastewater" (reported in the forum: the wastewater price was typed there, which made the garden water far too expensive). Change it if this water costs something else; left as it is, the meter keeps following the price of the contract. Existing meters are not changed.

## [1.33.0] - 2026-11-25

This release brings together everything that was tested in the betas `1.33.0-beta.1` and `1.33.0-beta.2`. **Existing contracts keep working without any change.**

### Added

- **New category "House costs"** (requested in #121) for the running costs around the house that have no meter: waste fees, street cleaning, rainwater (stormwater fee), property tax, chimney sweep, winter service and the like. It is a normal **flat-rate contract** (payment interval, amount per payment, start, end, reminder, one-time items, renew, plan next contract) with an additional, optional **type**: choose it from a list (waste fees, street cleaning, rainwater, property tax, chimney sweep, winter service, caretaker / building services) **or type your own**. House costs **count in the totals** (instalments per month, cost so far, the cost split, the yearly sums) and have a group of their own in the panel, **House costs**; the panel says "amount" instead of "instalment" for them. Other contracts are not changed.

### Changed

- **A skipped instalment can be entered as 0 €.** In the dialog **Edit instalments** (and for an earlier term in the History tab) a payment can be **0**, for example when the supplier did not debit the instalment of a month: the payment then counts as nothing paid in "Paid so far", the balance and the forecast. Enter the normal amount again for the following month, because a change also applies to the following payments with the same amount. The **last** payment is the current instalment that goes on and still has to be above zero; the dialog says so. Negative amounts are still refused.
- **New brand icon.** Tariffy has a new icon (a contract with a euro coin on a blue-violet gradient) and a logo with the name, also for the dark design. They are shown by Home Assistant in the list of integrations and by HACS. Only images change; nothing else is affected.

## [1.32.0] - 2026-11-19

This release brings together everything that was tested in the betas `1.32.0-beta.1` to `1.32.0-beta.9` and the release candidates `1.32.0-rc.1` to `1.32.0-rc.3`. **Existing contracts keep working without any change.** All new functions are optional or only add something.

### Added

- **New category "Leasing"** (requested in #90) for a car lease. The rate is a normal **flat-rate contract**; on top of that Tariffy watches the **kilometres**: an **odometer sensor** (miles are converted) or the odometer entered by hand, the odometer at the start, the **allowed kilometres per year** and/or over the whole term, a **tolerance upwards and downwards** and a **price per extra kilometre / credit per kilometre not driven**. Tariffy shows the kilometres driven, the target by now, what is left, your average per day and the **projection at the return date** with the **expected extra payment or credit**. Three more sensors (**Kilometres driven**, **Projected kilometres at return**, **Expected extra/shortfall kilometre cost**); the kilometre cost is an estimate and not part of the totals. Leasing contracts stand in the group **"Loans / financing"** of the overview and the list and count in the totals like any flat-rate contract.
- **Own icon for every contract** (requested in #93). Optional field **Icon** (for example `mdi:car`) in the contract form; used in the panel and for the sensors of the contract. Empty = the icon of the category.
- **Light design.** The panel follows the design of Home Assistant (light, dark or automatic, no setting of its own); the dark design is unchanged.
- **Customer number, meter number(s) and MaLo ID in the contract details** of the panel, for administrators only, each with a symbol to copy the value.
- **Total consumption and "covered by PV"** (requested in #86): with PV self-sufficiency and a total-consumption sensor the block **Consumption** shows total consumption, share covered by PV and grid draw (billed), so far and projected. Also attributes of the sensor "Refund/balance due (contract end)".
- **Instalments paid: correct what was really charged.** In the **Contracts** tab the dialog **Edit instalments** has a field per payment of the term (monthly one per month, quarterly four a year, half-yearly two, yearly one); payments that were not due yet stay locked. **Paid so far**, the balance, the forecast at contract end and the recommended instalment use the amounts that really applied. Without entries nothing changes.
- **Earlier terms: instalments by payment.** The dialog for an earlier term (tab **History**) has an optional section with a field for every payment of the term; **Paid** and the balance are worked out from it.
- **Renew a contract without an end date** (requested in #103): the icon **Renew contract** is also shown for flat-rate contracts without a contract end; the end in the dialog is optional.

### Changed

- **Flat-rate contracts: one amount is enough.** The cost form no longer has the second field **Base price (€/month)**; it stays only for contracts that already have one. Existing contracts keep their figures.
- **Plan next contract (category Streaming): a shorter form** with start (suggested as the day after the current end), tariff name, payment interval, amount per payment and end. Streaming contracts say **Price** instead of "Instalment", have no empty "One-time items" block and no duplicate "Instalment / year" row. All other categories keep their form.
- The panel is split into several files (internal); after the update reload the browser page once (Ctrl+F5).

### Fixed

- **The panel stayed empty after a contract was created or changed** (reported in #102): a contract that is being set up is now part of the list sent to the panel.
- **The panel stayed black when it was opened** until another dashboard was opened and back: the panel now defines itself at once, takes back values that were set earlier and draws itself when its parts have arrived; if a part cannot be loaded, an error is shown.
- **A flat-rate contract with a yearly, half-yearly or quarterly payment fell back to monthly at an automatic switch.** The payment interval is now taken over into the new term.

## [1.31.0] - 2026-11-17

This release brings together everything that was tested in the betas `1.31.0-beta.1` and `1.31.0-beta.2`. **Existing contracts keep working without any change.** The new option is off by default.

### Added

- **PV self-sufficiency in the forecast of the final cost** (requested in #86), for electricity contracts (also dual-tariff meters). Optional and **off by default: without it nothing changes**. In the contract form you switch it on and give the source of the self-sufficiency, in this order: **(1) the total consumption of the house** as a sensor (for a dual-tariff meter optionally a second one for the low-tariff period; the most exact source, it works with a battery), **(2) a self-sufficiency sensor in %** (monthly mean of last year, for example Fronius; it is an instantaneous value, so it can deviate a few percent from the Energy dashboard) or **(3) own values in %** (**twelve values**, January to December; they also fill months without data and are enough on their own, for example in the first year of a PV system. Without a sensor the values must differ between months: one value for all months changes nothing, because the forecast compares every month with the measured period, and the form says so). For every month of the **remaining term** Tariffy takes the **same month of last year** and works out the self-sufficiency (for (1) `1 − grid draw / total consumption`, limited to 0–100 %). Because the consumption sensor of the contract measures the grid draw, the daily grid draw so far is **normalised for the season** (self-sufficiency of the month against the self-sufficiency in the measured period). The consumption so far stays as it is; the forecast at contract end, the recommended instalment and the projected consumption follow the remaining months. A dual-tariff meter is calculated per tariff (with one total sensor over both together, marked as an approximation). Missing data for a month keeps the linear extrapolation for that month, without any history nothing changes.
- The sensor "Refund/balance due (contract end)" gets the attributes `autarkie_variante`, `autarkie_monatswerte`, `autarkie_bisher`, `autarkie_naeherung` and `prognose_ohne_autarkie` (only when the self-sufficiency applies); the panel shows the forecast without it and the self-sufficiency so far. `autarkie_variante` names the source (`gesamtverbrauch`, `entitaet`, `manuell`). No new sensors. A tariff switch keeps the setting. Not included: a consumption sensor that measures the total consumption instead of the grid draw.

## [1.30.0] - 2026-11-16

This release brings together everything that was tested in the betas `1.30.0-beta.1` and `1.30.0-beta.2`. **Existing contracts keep working without any change.** The new category is optional; new sensors exist only for loans.

### Added

- **New category "Loan / financing"** (requested in #61) for annuity loans, instalment loans and car financing. A loan is kept **apart from the contracts**: it has a group of its own in the panel (overview, costs, contracts) and does not count in the totals of the contracts or in the cost split. In the form you enter the loan amount, the **nominal interest rate** and/or the **effective annual rate**, the term in months, the payment interval (monthly to yearly) and, optionally, the **rate** (empty = Tariffy calculates the annuity; a rate that does not fit the interest is reported), a **final payment / residual value** and the **date of the first payment** (empty = one interval after the start, a monthly loan: the end of the first month).
- Tariffy works out the **repayment plan**: the **remaining debt**, **paid so far** (interest and principal), the **remaining payments** until the end, interest so far and over the whole term, the payments made, the next rate split into interest and principal and the progress of the repayment. A loan has four sensors (**Remaining debt**, **Paid so far**, **Remaining payments**, **Interest paid so far**); other contracts get none.
- **Follow-up financing** with the existing "Renew contract" icon: the remaining debt is suggested as the new amount, with a new interest rate and term; the current term goes to the history. Not included: special repayments and an interest rate that changes during the term.

### Changed

- **The block "Outdoor meters" of a water contract** stands below the other blocks, over the whole width, with the meters in several columns next to each other (up to ten fit). The split of the water (outdoor water, wastewater-liable consumption and the two costs) is shown in the block "Consumption", next to "so far" and "cost so far".

### Fixed

- **Outdoor meters and one-time items stuck out of their column in the contract details.** A long entity id of an outdoor meter pushed the figures out of the block and over the neighbouring block. Names and entity ids now wrap, and a long description of a one-time item wraps as well.

## [1.29.1] - 2026-11-16

### Fixed

- **Editing a contract removed its one-time items and its outdoor meters.** Saving the form "Edit contract" (in the panel or in Home Assistant under "Reconfigure") dropped the one-time items (bonus, bill) and the outdoor meters of a water contract, because they were not on the list of values that an edit keeps. They are kept now. A tariff switch also keeps the one-time items of the contract. Contracts that never had one-time items or outdoor meters are not affected. If you added items or meters with 1.29.0 and then edited the contract, enter them again.

## [1.29.0] - 2026-11-16

This release brings together everything that was tested in the betas `1.28.0-beta.1` to `1.28.0-rc.9` and `1.29.0-beta.1` to `1.29.0-beta.3` (there is no stable 1.28.0; the numbering continued at 1.29.0 because GitHub lists numbers above 9 in the wrong order, see "Beta releases" in the documentation). **Existing contracts keep working without any change.** Everything new is optional and stored in the contract data; new sensors exist only where stated below. A few numbers change for existing contracts, they are listed under "Changed" and "Fixed".

### Added

- **Contract history and archive.** When the next contract takes over, the old term is saved (term, provider, tariff, prices, instalment, cost, consumption and balance at the end; up to 50 terms). The new **History** tab shows the terms under each contract. An expired contract without a next contract is marked **Expired** and can be **archived** (and restored) in the "Contracts" tab; nothing is deleted and nothing is archived automatically.
- **Add old contracts by hand** in the History tab (administrators): consumption, cost, instalments paid and balance are worked out automatically from the long-term statistics of the meter, and every value can be typed in.
- **Backup and restore.** The new **Backup** tab downloads all contracts as a file and restores contracts from such a file (only contracts that do not exist yet; the file is checked strictly; it contains personal data). **Deleted contracts are kept for 30 days** and can be brought back.
- **The name of a contract can be changed** when editing it.
- **Payment interval and yearly values for flat-rate contracts** (monthly, quarterly, half-yearly, yearly) and an optional **date of the first debit**. Internally the amount per month stays the basis, so existing contracts stay exactly as they are.
- **Renew flat-rate contracts** (insurance, internet, mobile, streaming, other) with a new start, end and amount; the old term goes to the history. Meant for a premium that rises every year.
- **Total cost over all terms** of a contract (tile, line, details, History tab).
- **One-time items per contract** (bonus for switching positive, broker's fee negative): they change the balance so far and the total cost.
- **Cost split in the "Costs" tab**: a ring chart per category (or per contract), switchable between "Cost so far" and "Per year", with a year selection and a bar for consumption against flat-rate contracts.
- **Notice period and minimum term** per contract (optional, in months). With a notice period the cancellation reminder counts from the last day to cancel: notice period 3 months and reminder "3 months before" means the message comes 6 months before the contract end. Without a notice period nothing changes.
- **More details for insurance contracts**: type of insurance and, for a car insurance, licence plate, odometer and allowed kilometres. The form asks only for what fits the type.
- **New category "Streaming"** for subscriptions (a flat-rate category with its own icon).
- **Outdoor meters for a water contract** (garden, pool, irrigation): water through such a meter is not charged wastewater (wastewater-liable consumption = main meter − outdoor meters, optional own price). The cost, the forecast and the recommended instalment use the weighted price. A contract **with** an outdoor meter gets four more sensors; **contracts without one get no new sensor and no other number**.
- The sidebar panel shows the flat-rate cards four per row on wide screens.

### Changed

- **"Cost so far" of flat-rate contracts counts the rates booked** instead of a share of the days: every rate counts on its payment day, a monthly rate from the first day of its month (17.99 € a month since 1 April shows 143.92 € on 13 November, eight rates). The yearly values, the instalment and everything about consumption contracts are unchanged.

### Fixed

- **A meter that reports in Wh or MWh gave a consumption that was 1000 times too high** (or too low). The unit of the consumption sensor is now read and the consumption is calculated in kWh (Wh ÷ 1000, MWh × 1000); kWh and every other unit stay exactly as they are. A template sensor as a workaround is no longer needed. Reported in #74.
- **"Cost so far" was 0.00 € when the instalment was filled in after the contract was created.** Contracts that were affected are corrected on their own.
- The list of a drop-down in the panel's dialogs was unreadable in some browsers, and date fields stuck out of the dialog on an iPhone.

## [1.27.3] - 2026-11-11

### Fixed

- **The sidebar panel was empty if you only have contracts of one kind** (for example only an electricity, gas or water contract, or only flat-rate contracts such as internet or mobile). The overview failed with "Failed to execute 'appendChild' on 'Node'" because it tried to add a group without contracts. The panel now skips empty groups. Reported in #50.

## [1.27.2] - 2026-11-10

### Added

- **Diagnostics download.** In Home Assistant under Settings > Devices & services > Tariffy > the contract's menu > "Download diagnostics" you get a file with the settings, the last calculated values, whether the last update succeeded, how the consumption was determined (manual start value or statistics, with the raw values) and the state of the meter sensor. Customer number, meter number, market location (MaLo-ID) and notification target are masked. Attach this file to a bug report.
- **A log line when the consumption becomes unknown.** When "Consumption so far" cannot be calculated, Tariffy writes one warning to the Home Assistant log with the reason (no debug logging needed), and one info line when it is known again. Nothing is logged while the state stays the same, so the log does not fill up.

## [1.27.1] - 2026-11-10

### Fixed

- **Consumption and balance sensors briefly turned "Unknown" when a "Meter reading at contract start" was entered and the meter was temporarily unavailable** (water, gas, electricity, including the low-tariff register of a dual-tariff contract). With a manual start value only the live state of the meter was read. When it is `unavailable` or `unknown`, the last recorded statistics value is now used. Without any reading the sensors stay unknown as before. Reported in #46.

## [1.27.0] - 2026-11-07

### Added

- **Sidebar panel "Tariffy".** A new entry in the sidebar shows all contracts at a glance, with live values, in German and English (dark, card based design, compact expandable layout on phones). It has three views: the **overview** (four header tiles with the instalments per month, the cost so far, the forecast at contract end and the next dates; below, the metered contracts and the flat-rate contracts with one card each), the **costs** (two tables with totals) and the **contracts** (list with all details). The panel is delivered by the integration, uses the system font, needs no build step and no extra entities. Everyone who can use Home Assistant sees the values; customer numbers, meter numbers, MaLo-ID and notification target are never sent to the panel. If the panel cannot be set up, a warning is logged and the integration works as before. See `docs/wiki/Panel.md` (German) and `docs/wiki/English.md`.
- **Administrators can work on contracts in the panel**, in the "Contracts" tab: acknowledge the low-instalment warning and the cancellation reminder, plan, edit or remove the next contract, edit a contract, create a new contract and delete one. Everything runs through the existing dialogs of Home Assistant (options flow, reconfigure flow, setup flow), so validation and storage are unchanged, and every action asks a second time (deleting needs the contract name typed). The panel offers no "Switch now": the contract switches itself on its planned date. Non-administrators only see the values; the backend checks the rights again.
- The contract data contains the instalments due until today (`abschlag_bisher_gezahlt`; stops at the contract end and respects an instalment change). It is only a value for the panel: no new sensor, existing installations get no new entities.

### Changed

- When the credit already covers the costs until the end of the contract, the panel shows "No instalment needed: the credit covers the costs until the contract ends" instead of a negative recommendation; otherwise it says "Raise the instalment to ... per month" or "Instalment could drop to ... per month". The sensor "Instalment adjustment (recommended)" itself is unchanged.
- The panel calls "Balance so far" "Balance today" and explains when the balance today and the forecast point in different directions (for example behind today, credit at the end).
- Flat-rate contracts (internet, mobile, insurance, other) have their own cards and their own table. Their cost so far is the instalments due until today.
- CI: the release workflow also runs on the `beta` branch and publishes pre-releases like `1.27.0-rc.1` (never marked as latest, so HACS only offers them to users who enabled beta versions). Stable releases from `main` work as before. See `docs/beta-releases.md`.

### Fixed

- Deleting a contract (in the panel or in Home Assistant) now also dismisses its open cancellation and low-instalment notifications. Until now they stayed in the notification list for good.
- The "Cancellation reminder" drop-down shows "3 months before" instead of a bare "3" (the texts already existed but were not connected). The stored values are unchanged.

## [1.26.7] - 2026-11-06

### Fixed

- **Reconfiguring a contract no longer loses the state the integration keeps itself.** The "Reconfigure" dialog of Home Assistant replaces the stored contract data with what its forms contain. The forms do not contain the integration's own values, so after every reconfiguration an acknowledged cancellation reminder or low-instalment warning came back, a push notification that was already sent could be sent again, and the consumption of the last contract term (the basis of the recommended instalment after a tariff switch) was lost. These values are now kept. The cancellation reminder starts over only when the contract end or the reminder lead time changes. Nothing else changes: all fields of the forms are stored exactly as before.

## [1.26.6] - 2026-11-05

### Fixed

- **"Refund/balance due (contract end)" (and with it the low-instalment warning) was too optimistic after an instalment change during the contract.** The forecast assumed the current instalment for the whole term, although "Refund/balance due (so far)" and the instalment recommendation correctly counted the older, different instalment up to the change date. Example: instalment raised from 40 € to 100 € in July, the sensor showed a credit at contract end while the balance so far was negative. The forecast now uses the instalments actually paid so far plus the current instalment for the remaining term. For contracts whose instalment was never changed the value is exactly the same as before. "Installment total (contract term)" stays the plain payment plan (instalment × term).

### Changed

- CI: the release workflow now also runs on the `beta` branch and publishes versions like `1.27.0-beta.1` as GitHub pre-releases (never marked as latest), so HACS only offers them to users who enabled beta versions. Stable releases from `main` work as before. See `docs/beta-releases.md`.

## [1.26.5] - 2026-11-05

### Fixed

- If a tariff switch fell into the very first refresh after a Home Assistant start, the consumption of the ended contract period was not frozen, so the new contract had no "Consumption (last period)" and no recommended monthly payment. The contract-start meter value is now read in that case too. Contracts with a manually entered start value are unchanged.
- After a tariff switch (automatic on the switch date or via the "Switch now" button) the integration reloads again, as it did before 1.26.3. Since 1.26.3 the sensor set (night rate, tiered pricing) was no longer rebuilt after a switch, so a next contract with different features did not get its sensors until Home Assistant was restarted.

### Changed

- Added automated tests for the cost and forecast calculation, tariff switch, cancellation reminder and instalment warning, including a regression test for the missing sensors after a tariff switch. CI runs them on every push and pull request.

## [1.26.4] - 2026-11-05

### Changed

- `manifest.json` now declares `recorder` in `after_dependencies`, since the integration reads Long-Term Statistics.
- The coordinator now passes its config entry to `DataUpdateCoordinator` (`config_entry=`), as newer Home Assistant versions expect.
- Removed an unused variable and two unused imports.
- CI: added `ruff` (correctness rules only) and the official `hassfest` check.

## [1.26.3] - 2026-11-05

### Fixed

- **HA Core warning "custom integration 'tariffy' has an update listener and should use it for scheduling a reload"** (will stop working in Home Assistant 2026.12.0, [#2](https://github.com/weskona/tariffy/issues/2)): the manual update listener was replaced by `OptionsFlowWithReload`, so saving the options flow still reloads the entry. Internal data changes (manual switch, confirming cancellation/instalment warning) now trigger a coordinator refresh instead of a full reload. Minimum Home Assistant version raised to 2025.8.0 in `hacs.json`.

## [1.26.2] - 2026-08-25

### Fixed

- **Price fields silently ignored their configured step size**: the internal `_preis()` helper used by roughly two dozen config-flow price fields (unit prices, base price, instalment, low-instalment warning threshold) accepted a `step` argument but never actually passed it to the underlying number selector — every price field always used the generic `step="any"` regardless of what precision it was meant to have (e.g. 0.0001 for unit prices, 0.01 for base price/instalment, 1.0 for the warning threshold). Fixed to use the given step — except for the eight unit-price fields requesting 0.0001: Home Assistant's `NumberSelector` hard-rejects any step below 0.001 (throws when the form is built, it doesn't just round), so those keep `"any"` since no valid finer step exists; the base price/instalment/warning-threshold fields (0.01/1.0) now correctly get a real spinner step.
- **"Plan next contract" was missing the low-tariff (NT) fields for dual-tariff (HT/NT) contracts**: the options flow for scheduling an upcoming tariff switch only exposed a single "Unit price new" field, even for the dual-tariff meter category which tracks high and low tariff independently — there was no way to plan a rate change for the NT register alongside the HT one. Added "Unit price new, low tariff / NT", "Consumption sensor new, low tariff / NT", and "Meter number new, low tariff / NT", shown only for HT/NT contracts, right after the existing unit price field.
- **English translations were massively incomplete — 311 of 470 keys missing**: `translations/en.json` was never kept in sync with `strings.json` (the German file, `translations/de.json`, had full parity). Missing entirely: the whole "Water" and "Electricity (dual tariff, HT/NT)" setup steps, most config-flow field labels for tiered/block pricing and day/night rates, every single field-hint description (`data_description`) across all steps, and two dropdown option labels (the HT/NT category itself, and all three wastewater-pricing-model options) — all of these showed their raw internal key instead of readable English text. Filled from `strings.json` (the authoritative English source) without touching any of the 159 keys that were already correct; both files now have identical structure and matching key sets. Also removed two orphaned translation keys (`prognose`, `geschaetzte_jahreskosten`) from `strings.json` — no sensor in the code references them anymore.

## [1.26.1] - 2026-08-07

### Added

- **Dual-tariff meter category (HT/NT — high tariff / low tariff)**: a new "Electricity (dual tariff, HT/NT)" category for a real two-register electricity meter. Adds a second unit price, second consumption sensor, second manual meter-reading override and second meter number for the low-tariff register, tracked completely independently from the high-tariff one (its own Long-Term Statistics offset, its own manual-override fallback). The existing combined sensors (Cost/Refund/Forecast so far, etc.) keep working exactly as for any other electricity contract — the two registers' consumption is summed, and the unit price used by all downstream formulas becomes an automatically weighted average of both tariffs' prices. Four new dedicated sensors expose the per-register breakdown: Consumption (high/low tariff, so far) and Cost (high/low tariff, so far) — the latter is the pure usage-based cost of that register, without a base-fee share.

## [1.25.1] - 2026-07-30

### Fixed

- **"Consumption (so far)" could suddenly show an implausibly high value due to an anomaly in
  Home Assistant's own recorder `sum` long-term statistic**, even though the sensor's raw meter
  reading stayed perfectly continuous and correct (observed: after a Home Assistant restart, the
  `sum` statistic jumped to roughly double within a single hour, while the actual meter reading
  changed by only 0.1 kWh in that same hour). The calculation now also reads the sensor's raw
  `state` value alongside the `sum` statistic and cross-checks both: if the current reading
  hasn't dropped below the value at contract start (the normal case — no real meter reset), it
  uses the simpler, more robust state difference instead of the potentially glitched `sum`
  statistic. A genuine meter reset (common for some gas meters) is still correctly handled via
  the reset-safe `sum` statistic. This automatically resolves the issue reported in #1 without
  needing the manual meter-reading override added in 1.25.0 — that option remains available for
  the rarer case where a sensor's statistics history genuinely doesn't reach back to the contract
  start date.

## [1.25.0] - 2026-07-26

### Added

- **Optional manual meter reading at contract start** (Electricity/Gas/Water): a new "Meter
  reading at contract start" field overrides the automatically detected reference value from
  Home Assistant's recorder long-term statistics as soon as it is set. Covers the case where the
  consumption sensor's statistics history does not reach back to the contract start date (e.g.
  because the sensor was renamed or recreated at some point, even if the plain state history
  looks continuous) — previously this led to an incorrect calculation ("Consumption (so far)"
  showed the full meter reading instead of the delta since contract start).

## [1.24.4] - 2026-07-26

### Fixed

- **"Unable to remove unknown job listener" error on every reload after Home Assistant startup**:
  the one-time `EVENT_HOMEASSISTANT_STARTED` listener was tracked via `entry.async_on_unload()`
  even though it already removes itself once it fires — any reload happening after that point
  tried to remove it a second time. Now checks `hass.is_running`: if HA is already running, the
  refresh happens immediately instead of waiting for an event that will never fire again, and the
  listener is no longer redundantly tracked for removal.

## [1.24.3] - 2026-07-14

### Fixed

- **1.24.2's `zip_release` broke HACS's ability to see/install the release entirely**: the release zip wrapped everything under `custom_components/tariffy/` (plus `hacs.json`/`README.md`/`LICENSE` at the root), but HACS's `zip_release` mode expects the integration's files directly at the zip root (verified byte-for-byte against HACS's own `hacs.zip` release asset, which has `manifest.json` etc. at the top level, no `custom_components/hacs/` wrapper). The release workflow now zips the *contents* of `custom_components/tariffy/` directly.

## [1.24.2] - 2026-07-14

### Fixed

- **HACS download counter always showed 0**: `hacs.json` didn't set `zip_release`/`filename`, so HACS silently fell back to GitHub's auto-generated source archive for each release instead of the `tariffy.zip` asset our release workflow uploads — and GitHub only tracks download counts for actual uploaded release assets, not auto-generated source archives. Added `"zip_release": true, "filename": "tariffy.zip"` so HACS fetches the tracked asset.

## [1.24.1] - 2026-07-14

### Fixed

- **Units showed "€/kWh" instead of "EUR/kWh"**: the 1.23.0 code-to-symbol fix (`hass.config.currency` → "€") was a misinterpretation and exactly backwards — the raw ISO 4217 code (e.g. "EUR/kWh") was wanted throughout, not the symbol. The symbol conversion has been removed entirely; all cost sensors show the unit as the plain currency code again.

## [1.24.0] - 2026-07-14

### Added

- **Dynamic tariff for electricity (spot price)**: new optional fields "Dynamic tariff price sensor" and "Dynamic tariff markup" on electricity contracts. Instead of a fixed unit price, you can now reference an existing HA sensor providing a live spot-market price (e.g. from Tibber, aWATTar, Nordpool) — the unit price is then calculated as that sensor's statistical average over the contract-to-date (+ fixed markup) and automatically feeds into all existing calculations (cost so far, refund/balance due, instalment adjustment recommendation, real billing forecast). The manually entered unit price remains as a fallback while no sufficient statistics history exists yet for the sensor. The current live price (sensor + markup) is additionally exposed as the `arbeitspreis_aktuell` attribute on the "Unit price" sensor, which also gets its own icon while a dynamic tariff is active.

## [1.23.0] - 2026-07-14

### Added

- **New sensor "Instalment adjustment (recommended)"**: continuously calculates what the instalment should be from now until contract end to break even exactly — unlike "Monthly payment (recommended)" (only available after a tariff switch, based on the frozen last-period consumption). The low-instalment warning notification now also states this concrete recommendation instead of just "consider raising your instalment".

### Fixed

- **Units showed "EUR" instead of "€"**: `hass.config.currency` returns the ISO 4217 code ("EUR"), not a symbol. All cost sensors (unit price, base price, instalment, costs, refund/balance due, ...) showed e.g. "EUR/kWh" instead of "€/kWh". Now converted to the proper symbol for common currencies (EUR, USD, GBP, JPY, CNY, KRW, INR, RUB, BRL, TRY, ILS, MYR, NGN, PHP, THB, TWD, VND); unknown codes still fall back to the raw code.
- **Instalment changes were applied retroactively to the entire elapsed contract period**: raising or lowering the instalment mid-contract made "Refund/balance due (so far)" and "Instalment adjustment (recommended)" incorrectly calculate as if the NEW instalment had applied since day one. Tariffy now automatically remembers the date and previous value on every instalment change and applies the old instalment correctly only up to that date, the new one from then on. Multiple corrections on the same day count as a single change (no retroactive intermediate state).

## [1.22.0] - 2026-07-14

### Added

- **Optional low-instalment warning** (per contract, electricity/gas/water with a consumption sensor): warns via persistent notification (+ optional push notification) when the contract-end forecast (`prognose_real`) projects a balance due beyond a configurable threshold (default 50 €). New "Confirm low-instalment warning" button to dismiss — if the forecast worsens again afterwards, it fires again automatically (no permanent mute). Raw state also exposed as the `abschlag_warnung_aktiv` attribute on the "Refund/balance due (contract end)" sensor.

## [1.21.0] - 2026-07-14

### Fixed

- **"Expected str" error on calorific value/state number when editing an existing gas contract**: the schema default for these fields was a `float` (the stored value), but `TextSelector` strictly requires a string. Submitting the pre-filled form unchanged sent a raw float instead of a string, so validation failed with "expected str" — before the comma/dot normalization logic even ran. Only actively editing the value (e.g. to a comma) produced a genuine string, which then worked. Schema defaults for these fields are now always declared as strings.
- **Calorific value/state number/gas unit were missing entirely when planning a successor gas contract**: an automatic tariff switch would silently carry over the old contract's values with no way to correct them for the new provider. These fields are now available in the options flow for gas contracts.

## [1.20.0] - 2026-07-12

### Fixed

- **README.md was missing the "four cost sensors" explanation entirely**: the detailed 2×2 grid and worked numeric example for `jahreskosten`/`kosten_bisher`/`guthaben_bisher`/`prognose_real` had only been added to a separate documentation copy, never to this repo's actual README.md (the one HACS/GitHub display). Added to both the English and German sections now.

## [1.19.0] - 2026-07-12

### Fixed

- **README.md/CHANGELOG.md kept getting deleted from installations by HACS**: both files previously lived only at the repo root, not inside `custom_components/tariffy/`. HACS syncs that folder 1:1 from the repo, so any local file not part of the official package got removed on every update. Both files now also live inside `custom_components/tariffy/` so they're retained as part of the package.

## [1.18.0] - 2026-07-12

### Fixed

- **Wrong unit on "Consumption (so far)"/"Consumption (contract term projected)" for gas/water**: these sensors displayed the unit from the `gas unit`/`water unit` setting (which actually only describes the unit of the manually entered annual consumption estimate), even though the displayed value is the raw meter delta of the real consumption sensor — with an m³ meter and `gas unit: kWh`, it incorrectly showed "kWh" over an m³ value (off by a factor of ~18x in one observed case). Now shows the actual unit of the configured consumption sensor, falling back to the config field if the sensor is unavailable.

### Changed

- README substantially reworked: every sensor explanation now includes a worked example from real live contracts (electricity, gas) instead of only abstract formulas; water/TOU/tiered sections use clearly labeled illustrative numbers (no live contracts of those types available).

## [1.17.0] - 2026-07-12

### Changed

- **Renamed two cost sensors** to clarify how the four balance/cost sensors relate (display name only, `entity_id`/`unique_id` unchanged):
  - "Cost (contract term)" → "Installment total (contract term)" (`jahreskosten`) — makes clear this is just the payment plan, not a cost forecast based on real consumption.
  - "Cost (refund/balance due)" → "Refund/balance due (contract end)" (`prognose_real`) — parallel naming with "Refund/balance due (so far)".
- README substantially reworked: a 2×2 grid (so-far/contract-end × raw amount/balance) plus a fully worked numeric example for all four sensors.

## [1.16.0] - 2026-07-12

### Fixed

- **Manual "Switch now" button didn't freeze the ending period's consumption**: the button called `_switch_now()` without the actually measured consumption, unlike the automatic date-based switch — `verbrauch_letzte_laufzeit` stayed empty or stale, which would have skewed `empfohlener_abschlag` at the next switch. Both paths now share the same calculation (`_verbrauch_letzte_laufzeit_jetzt()`).

## [1.15.0] - 2026-07-12

### Changed

- **Tariff switch now triggers exactly on date change**: previously the switch date was only checked on the next regular 6-hour poll, so the switch could take effect up to almost 6 hours late. Added a daily trigger at 00:00:01 (`async_track_time_change`) that checks and performs the switch exactly when the date changes. The existing 6h poll and HA-start refresh remain as fallback.

## [1.14.0] - 2026-07-11

### Added

- **New sensor "Refund/balance due (so far)"** (`guthaben_bisher`): `abschlag × vergangene_monate − kosten_bisher`. Answers "am I currently ahead or behind on my installment payments?" — unlike `prognose_real`, no projection onto the full contract term, just today's exact standing. Same dynamic thumb-up/thumb-down icon as `prognose_real`. Energy contracts only, requires a configured `verbrauch_sensor`.

## [1.13.0] - 2026-07-11

### Changed

- **Sensor renamed**: "Cost (forecast real)" → "Cost (refund/balance due)" / German: "Kosten (Prognose Real)" → "Kosten (Guthaben/Nachzahlung)" — clearer about what the sensor actually answers. `entity_id`/`unique_id` unchanged.
- **Dynamic icon for `prognose_real`**: now shows `mdi:thumb-up` when in credit (value ≥ 0), `mdi:thumb-down` when a balance is due (value < 0), falling back to `mdi:calculator-variant` when the value is unknown (e.g. no `verbrauch_sensor` configured).
- README updated with an overview table comparing the three cost sensors (`jahreskosten`, `kosten_bisher`, `prognose_real`).

## [1.12.0] - 2026-07-09

### Changed

- **Consumption projection now uses the actual contract term, not a fixed calendar year**: `verbrauch_hochgerechnet` used to always project onto 365 days regardless of the real contract duration. Now projects onto `(contract end − contract start)` days — important for contracts that switch mid-year. Falls back to 365 for contracts without an end date.
- **Recommended monthly payment** now uses the actual duration of the expiring contract period (frozen at tariff switch) instead of assuming a flat 12 months.
- **Sensor renamed**: "Annual consumption (projected)" → "Consumption (contract term projected)" / German: "Jahresverbrauch (Hochgerechnet)" → "Verbrauch (Vertragslaufzeit hochgerechnet)".
- **Sensor renamed**: "Billing forecast (real)" → "Cost (forecast real)" / German: "Prognose (Real)" → "Kosten (Prognose Real)".
- **Consumption tracking switched to the recorder's cumulative `sum` statistic** instead of the raw sensor state, for both the contract-start offset and the current value. Required for sensors with `state_class: total_increasing` that legitimately reset periodically (some smart-meter integrations reset their raw counter on every reading cycle) — the previous state-based subtraction could produce negative "consumption so far" values for such sensors.
- For meters that reset periodically, configure a true never-resetting cumulative sensor as the consumption sensor where available (e.g. a separate utility meter with `cycle: none`), rather than relying solely on the `sum` statistic.

### Fixed

- **Crash (500 Internal Server Error) when creating/editing a gas contract**: an initial attempt to accept decimal-comma input (`11,2`) for calorific value / state number used a schema validator that `voluptuous_serialize` could not convert to JSON for the frontend. Calorific value and state number are now plain text fields in the schema; comma/dot normalization happens after form submission, with a clean validation error instead of a crash on invalid input.
- **Calorific value / state number now accept decimal commas** (`11,2` as well as `11.2`) — the native HTML5 number field didn't reliably handle commas depending on browser/locale.

## Before 1.12.0

No structured changelog prior to this version.

[Unreleased]: https://github.com/weskona/tariffy/compare/v1.27.0...HEAD
[1.27.0]: https://github.com/weskona/tariffy/compare/v1.26.7...v1.27.0
[1.26.7]: https://github.com/weskona/tariffy/compare/v1.26.6...v1.26.7
[1.26.6]: https://github.com/weskona/tariffy/compare/v1.26.5...v1.26.6
[1.26.5]: https://github.com/weskona/tariffy/compare/v1.26.4...v1.26.5
[1.26.4]: https://github.com/weskona/tariffy/compare/v1.26.3...v1.26.4
[1.26.3]: https://github.com/weskona/tariffy/compare/v1.26.2...v1.26.3
[1.26.2]: https://github.com/weskona/tariffy/compare/v1.26.1...v1.26.2
[1.26.1]: https://github.com/weskona/tariffy/compare/v1.25.1...v1.26.1
[1.25.1]: https://github.com/weskona/tariffy/compare/v1.25.0...v1.25.1
[1.25.0]: https://github.com/weskona/tariffy/compare/v1.24.4...v1.25.0
[1.24.4]: https://github.com/weskona/tariffy/compare/v1.24.3...v1.24.4
[1.24.3]: https://github.com/weskona/tariffy/compare/v1.24.2...v1.24.3
[1.24.2]: https://github.com/weskona/tariffy/compare/v1.24.1...v1.24.2
[1.24.1]: https://github.com/weskona/tariffy/compare/v1.24.0...v1.24.1
[1.24.0]: https://github.com/weskona/tariffy/compare/v1.23.0...v1.24.0
[1.23.0]: https://github.com/weskona/tariffy/compare/v1.22.0...v1.23.0
[1.22.0]: https://github.com/weskona/tariffy/compare/v1.21.0...v1.22.0
[1.21.0]: https://github.com/weskona/tariffy/compare/v1.20.0...v1.21.0
[1.20.0]: https://github.com/weskona/tariffy/compare/v1.19.0...v1.20.0
[1.19.0]: https://github.com/weskona/tariffy/compare/v1.18.0...v1.19.0
[1.18.0]: https://github.com/weskona/tariffy/compare/v1.17.0...v1.18.0
[1.17.0]: https://github.com/weskona/tariffy/compare/v1.16.0...v1.17.0
[1.16.0]: https://github.com/weskona/tariffy/compare/v1.15.0...v1.16.0
[1.15.0]: https://github.com/weskona/tariffy/compare/v1.14.0...v1.15.0
[1.14.0]: https://github.com/weskona/tariffy/compare/v1.13.0...v1.14.0
[1.13.0]: https://github.com/weskona/tariffy/compare/v1.12.0...v1.13.0
[1.12.0]: https://github.com/weskona/tariffy/releases/tag/v1.12.0
