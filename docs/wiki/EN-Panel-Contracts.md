[🇩🇪 Deutsch](Panel-Vertraege) · 🇬🇧 English

# Panel: Contracts

The **Contracts** tab is the workspace of the Tariffy panel: here you expand the details of every contract, and here are **all actions that change a contract**: create, edit, plan the next contract, renew, archive, delete. All users may look at the tab, only administrators may change things.

**Contents:**
- [The contract list](#the-contract-list)
- [The contract details](#the-contract-details)
- [Buttons](#buttons)
- [Acknowledge: warning and cancellation](#acknowledge-warning-and-cancellation)
- [New contract](#new-contract)
- [Edit a contract](#edit-a-contract)
- [Plan the next contract](#plan-the-next-contract)
- [Renew a flat-rate contract](#renew-a-flat-rate-contract)
- [Instalments paid](#instalments-paid)
- [One-off items](#one-off-items)
- [Outdoor meters](#outdoor-meters)
- [Archive](#archive)
- [Delete a contract](#delete-a-contract)
- [Example: add a one-off item](#example-add-a-one-off-item)
- [On a phone](#on-a-phone)
- [Errors and notes](#errors-and-notes)
- [See also](#see-also)

## The contract list

At the top are the selection **Sort** (Urgency, Instalment, Total cost, Term, Remaining term, Type of contract, Name, Order of the integration) with the button ⇅ to reverse the order, the selection **Group by** (By category, By label, No grouping) and the switch **Current | Extended**. To the right is the button **+ New contract**.

Grouped by category the contracts stand in **Energy & water**, **Phone & subscriptions**, **Insurance & other**, **House costs** and **Loans & leasing**. Each row shows the icon, name, provider and tariff, the badge (for example **Balance due**, **Credit**, **Cancel now**, **Switch on 01/01/2027**, **Running**) and, on the right, the balance at contract end (metered) or the amount "39.99 € / mo" (flat rate), for loans the instalment. A click on the row or on the arrow at the far right expands the details below it.

With **Extended** every row shows the most important values of the contract even when collapsed (for example instalment, cost so far, balance today, at contract end, usage and remaining term); **Current** shows only the row. The browser remembers sorting, grouping and the switch.

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/list-1280.png" alt="Contracts tab on a screen 1280 pixels wide: sorting, grouping and the button New contract on top, below them the contracts grouped by category, each with a badge, balance and the icons next contract, edit and an arrow for the details" width="100%"></p>

*Figure: The Contracts tab with collapsed rows, grouped by category (mock data of 12 July 2026; the labels are German in this screenshot).*

As an **administrator** you see icons in front of the arrow in every row, from right to left:

| Icon | Name | Where |
|---|---|---|
| Pencil | Edit contract | every contract |
| Calendar | Plan next contract (or Edit next contract if one is already entered) | every contract except loans |
| Two arrows in a circle | Renew contract (for loans: follow-up financing) | flat-rate contracts (leasing too) and loans that can be renewed |

Other users see the list without icons and without the button **New contract**.

## The contract details

**Since 1.38:** for electricity, electricity HT/NT, gas and water the details use the layout of feed-in, in **three columns**: *Contract and prices (with follow-up contract)* | *Settlement, Instalment, Credit* | *Forecast to contract end with Total since the start, Extra meters, Price history, One-off items, Add*. There are no empty tiles: price history and one-off items appear only with entries; the buttons to add them (admins only) are in the **Add** tile. Below, **Earlier terms** lists every finished term with period, usage and balance; the pencil opens the term dialog, **+ Add a term** adds an old term. The **Total since the start** section appears as soon as there are earlier terms or one-off items. On a phone the columns stack. Only the presentation changes, all figures stay the same.

Expanded, a metered contract shows several blocks side by side (stacked on narrow screens):

| Block | Content |
|---|---|
| **Contract** | Provider, tariff, start, end, remaining term with a progress bar; if set, minimum term, notice period, "Cancel by" and "Reminder from". **Only administrators** also see the customer number, meter number(s) and MaLo ID here, each with a symbol to copy it. |
| **Prices** | Unit price, base price, instalment per month and per year, the **Recommended instalment**, for contracts with a history or one-off items **Total cost**. |
| **Usage** | So far, projected for the term, cost so far, **Balance today** (credit / balance due so far) and **At contract end**. With a total-consumption sensor **Total usage**, **Covered by PV** and **Grid draw (billed)** are added, with PV self-sufficiency the forecast **Without PV self-sufficiency** ([PV self-sufficiency](EN-PV-Self-Sufficiency)). |
| **Forecast of the rest of the term** | Appears only if there is a monthly forecast: method used, distribution over the months, a price change from a date and the months with usage and cost. |
| **One-time items** | Credits and bills, see [One-off items](#one-off-items). Visible to other users only if there are items. |
| **Instalments paid** | The history of the amounts really paid and the planned change, see [Instalments paid](#instalments-paid). Loans do not have it. |
| **Next contract** | Appears when a next contract is entered: start, end, provider, tariff, unit price, instalment. |
| **Outdoor meters** | Water only, see [Outdoor meters](#outdoor-meters). |

Below the blocks is the note about the instalment, for example "At the current usage a balance due of about 495 € is expected. Raise instalment to 127.66 € per month." Below it come the buttons to acknowledge and to archive (administrators only, when they fit the situation).

For flat-rate contracts the Usage block is called **Costs**, there is no consumption; for streaming the instalment is called "Price", for house costs "Amount". Further blocks exist only for certain categories: **Kilometres** and **Projection** for leasing ([Leasing contract](EN-Contract-Leasing)) and the blocks **Remaining debt**, **Interest**, **Next payment** and **Progress** for a loan ([Loan contract](EN-Contract-Loan)); the outdoor-meters block belongs to water ([Water contract](EN-Contract-Water)).

<table align="center"><tr><td align="center" width="50%"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/english-contracts.png" alt="Contracts tab: sorting, grouping and the button New contract on top, below them the contracts grouped by category, each with a badge, balance and the icons next contract, edit and an arrow for the details (dark design)" width="100%"><br><sub>Dark</sub></td><td align="center" width="50%"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/english-contracts-light.png" alt="Contracts tab: sorting, grouping and the button New contract on top, below them the contracts grouped by category, each with a badge, balance and the icons next contract, edit and an arrow for the details (light design)" width="100%"><br><sub>Light</sub></td></tr></table>

*Figure: The Contracts tab in the dark and the light design. The details expand under the row; for Strom Haus they include the button "Acknowledge warning".*

## Buttons

These are all buttons that change contracts, with their exact names in the panel. All of them exist for administrators only.

| Button | Where | What it does | Asks first |
|---|---|---|---|
| "New contract" | top of the Contracts tab | Opens the form of Home Assistant in a dialog; the contract then appears in the panel by itself. | no, the dialog itself is the step |
| "Edit contract" | pencil in the row | Steps with chips at the top for every category, filled with the saved values (electricity, gas and water as when creating). | no, with **Save** |
| "Plan next contract" | calendar in the row | Enters a future tariff that takes over by itself on the switch date. | no |
| "Edit next contract" | calendar in the row, when one is already entered | Changes the planned next contract. | no |
| "Acknowledge warning" | under the expanded details | Acknowledges the instalment warning. | yes |
| "Acknowledge cancellation" | under the expanded details | Acknowledges the cancellation reminder. | yes |
| "Delete contract" | in the edit dialog | Deletes the contract. | yes, the name has to be typed |
| "Delete for good" | in the delete question | Carries out the deletion, active only when the name matches. | see above |
| "Remove next contract" | in the next-contract dialog (only if one is entered) | Removes only the plan, not the current contract. | yes |
| "Mark the cancellation as done" | box in the next-contract dialog (only when a cancellation reminder is due) | Acknowledges the cancellation in the same step as saving the next contract. | no |

Further named buttons: **Renew contract** (icon, [see below](#renew-a-flat-rate-contract)), **Archive** (only when the contract has expired, [see below](#archive)), **Enter instalments paid** (later **Edit instalments**), **Plan a change**, **Add item** and **Add an outdoor meter**.

## Acknowledge: warning and cancellation

The overview only shows the note with the reason. You acknowledge in the expanded details of the contract list: the buttons stand under the blocks, depending on the situation:

- **"Acknowledge warning"** acknowledges the instalment warning (like the button "Acknowledge instalment warning"). The button only appears if the warning is switched on in the contract data and the forecast is below the threshold.
- **"Acknowledge cancellation"** acknowledges the cancellation reminder (like the button "Acknowledge cancellation"). It appears while the reminder is active.

Both ask a **second time** so nothing is triggered by accident: for the warning button the question is "Acknowledge the instalment warning? It will not be shown again for this contract unless the forecast recovers first.", for the cancellation button "Acknowledge the cancellation reminder? The reminder is dismissed for this contract." You answer with **Yes, acknowledge** or **Cancel**. More about the reminder in [Contract end and switching](EN-Contract-End-and-Switching).

## New contract

The button **"New contract"** (with a plus, top of the Contracts tab) opens a dialog inside the panel: you first pick the category (tiles). For **electricity, electricity HT/NT, gas and water** an assistant then guides you through six steps: provider and tariff (with meter number, market location ID and contact data), contract terms (end date and reminder text are calculated), prices, consumption, and appearance and reminder. Required fields are marked with *, **Next** stays disabled until they are filled in. All other categories show the form of Home Assistant as before: name, category and provider first (with **Next**), then the data of the category. The picture shows the second step for a gas contract (gas unit, unit price, calorific value, state number and more fields). With **Save** you create the contract ("The contract was created."), it appears in the panel by itself. The fields are the same as in the setup under Settings → Devices & services, see [Creating contracts](EN-Creating-Contracts).

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/new-contract-dialog.png" alt="Dialog New contract for gas, step 4 of 6 Prices: unit price and monthly instalment as required fields, base price, a collapsed block for the instalment warning, at the bottom Back and Next" width="520"></p>

*Figure: The dialog "New contract", here the step "Prices" of the gas category (German labels in this screenshot).*

## Edit a contract

**"Edit contract"** (pencil) opens steps for **every category**, already filled with the saved values. **Electricity, electricity HT/NT, gas and water:** provider and tariff (with contract name, meter number, market location ID and contact data), terms, prices, consumption, appearance and, for electricity and gas with one price, **Enter a price change** (an announced new unit price from a date on; it affects the forecast). **Internet, mobile, streaming and other:** provider and tariff, terms, costs, appearance. **Insurance:** plus the step *Insurance* (the kind) and, for a car insurance, *Vehicle*; the page comes and goes with the chosen kind. **House costs:** the step *House costs* (the kind). **Leasing:** the step *Kilometres*. **Loan:** *Bank*, terms, *Loan*, appearance. The chips at the top jump to any step, **Save** is available on every step and **Delete contract** on the last one. The category cannot be changed. The same form of "Reconfigure" runs in the background; an error jumps to the step with the field. Everything the forms contain is replaced by what you save. Only the **next contract** ("plan the next contract") keeps its own dialog; if the form contains anything unexpected, the previous dialog opens as well.

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/edit-contract-dialog.png" alt="Dialog Edit contract for Strom Haus, step Prices: chips of the steps at the top, below them unit price, base price, monthly instalment and more fields, at the bottom Cancel, Back, Next and Save" width="520"></p>

*Figure: The dialog "Edit contract" for Strom Haus, step "Prices" (German labels in this screenshot). "Delete contract" is on the last step.*

- Acknowledged reminders, "notification sent" markers and the frozen consumption of the last contract term are kept. The cancellation reminder starts over only when the contract end or the reminder lead time changes.
- If the instalment changes, Tariffy remembers the date of the change so the calculation for the time before keeps using the old instalment.
- An empty optional field removes its value.
- **The name** of the contract is the first field of the first step and can be changed (empty keeps the old one). It renames the contract and its device, while sensors, entity IDs and contract data stay.
- **Flat-rate contracts** (internet, mobile, streaming, insurance, other): in the cost step you choose the **payment interval** (monthly, quarterly, half-yearly, yearly) and enter the **amount per payment**, for an insurance for example the yearly premium. Tariffy still works with the amount per month internally (600 € a year is 50 € a month); existing contracts are monthly and stay unchanged. Changing only the interval is not a price change. When the premium rises, you enter the new amount (it applies from the day you save) or renew the contract.
- **Cost so far with payment in advance:** when it is not paid monthly the **debits** count, not a monthly share: an insurance that was paid 896.63 € shortly after the start shows 896.63 € under "Cost so far", the second debit is added after a year. Tariffy assumes the first debit at the **contract start**; you enter the real date in the field **Date of the first debit**. The contract details show the first and the **next payment**. Debits after the contract end already belong to the next term. With monthly payment everything stays as it was. Details: [Payments and costs](EN-Payments-and-Costs).
- Increases in the middle of the term of a metered contract are entered here (the new instalment applies from the day you save).

## Plan the next contract

**"Plan next contract"** (calendar icon; **"Edit next contract"** if one is already entered) shows the same form as "Configure" in Home Assistant, in steps with chips at the top (like editing): *Switch* (switch date, contract end), *New plan* (provider, tariff, customer number), *Vehicle* (car insurance only: no-claims classes, comprehensive cover, excess …), *Prices* (depending on the category unit price, base price, instalment …) and, if there is something to take over (balance, cancellation), *Handover*. Only the **switch date** is required (*); under the fields it says what applies now. **Save** is available on every step. An empty switch date no longer removes the plan; use the button at the bottom for that. Fields you leave empty keep the current value. On the switch date Home Assistant takes over the next contract by itself (see [Contract end and switching](EN-Contract-End-and-Switching) and [Next contract or renew](EN-Next-Contract-or-Renew)).

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/next-contract-dialog.png" alt="Dialog Next contract for Internet, step Prices: chips Switch, New plan, Prices and Handover at the top, below them new instalment and new base price with a note on what applies now, at the bottom Cancel, Back, Next and Save" width="520"></p>

*Figure: The dialog "Next contract" for the contract Internet, step "Prices" (German labels in this screenshot). The box "Mark the cancellation as done" is on the step "Handover".*

- If a cancellation reminder is due, there is the box **"Mark the cancellation as done"** (on by default). It acknowledges the cancellation in the same step in which you save the next contract. If that fails, a note tells you to use "Acknowledge cancellation" instead.
- **"Remove next contract"** (on the last step) removes only the plan, not the current contract. It asks first ("Remove the planned next contract? The current contract stays as it is." with **Yes, remove**).
- There is deliberately no "switch now" in the panel: it would replace the current contract at once although the new one only starts on the planned date. The switch happens by itself on that date.

## Renew a flat-rate contract

For contracts without consumption (insurance, internet, mobile, streaming, other) every row has an icon **Renew contract** (two arrows in a circle; this includes house costs and leasing). The dialog suggests: start the day after the current end, new end one year later (for a contract **without an end**: start today, end empty; the contract then runs on without an end after a price adjustment), interval and amount as before. You enter for example the new premium, and the dialog shows at once by how many percent the contract gets dearer or cheaper (compared per month). With **Renew**:

- The current term goes to the **history** (term, provider, tariff, instalment, instalments paid). So there is one entry per year and you see how the premium rises.
- The contract runs on with the new start, end and amount. Provider, tariff, customer number and everything else stay.
- Acknowledged cancellation reminders and the date of an earlier instalment change belong to the old term and start over; the reminder follows the new end.

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/renew-dialog.png" alt="Dialog Renew contract for Internet: start, end, payment interval yearly, amount per payment 432 with the note 10.0 % cheaper, first debit optional" width="520"></p>

*Figure: "Renew contract": with a yearly payment of 432 € the dialog shows "10.0 % cheaper (36.00 € instead of 39.99 € per month)" (German labels in this screenshot).*

Metered contracts (electricity, gas, water) have the **next contract** for this, which takes over by itself on its planned date. Loans have the **follow-up financing** instead of renewing (same icon; the dialog asks for start, new loan amount, interest, term and payment interval, see [Loan contract](EN-Contract-Loan)).

## Instalments paid

When the supplier changes the instalment by itself, Tariffy calculates the new amount retroactively as long as you enter nothing. That is why every contract with an instalment (not the loan) has the block **Instalments paid**. Without an entry it says "No history yet: the current instalment counts for the whole term.", afterwards one row "From <date>" per change, the last one marked "current". You enter **what was paid from when**, for example for gas months 1–7 178 €, month 8 174.41 €, months 9–11 215 €:

| Month | Instalment |
|-------|----------|
| March to July | 178.00 € |
| August | 174.41 € |
| September until today | 215.00 € |

- The dialog "Instalments paid" opens with **Enter instalments paid** (later the button is called **Edit instalments**; for streaming and house costs "Enter amounts paid" and "Edit amounts") and has **one field per payment of the term**, matching the **payment interval**: for monthly payment one field per month, for quarterly four a year, for half-yearly two, for yearly one. For payments that are not monthly the debit date stands before the field, and you enter the amount **per payment**. Payments that **have not come yet are locked** and show the current instalment. If the contract has no end, the payments are listed until today. Saving applies to all payments together.
- A change also applies to **the following payments that still have the same amount**: you enter 178 in March, 174.41 in August and 215 in September; nothing more to do. An empty field takes over the amount of the payment before.
- The **last payment is the current instalment**: Tariffy takes its amount as the instalment of the contract. The contract needs a start.
- Only the payments where the amount changes are stored (at most 60).
- With the history, **Balance today**, the forecast **At contract end** and the **Recommended instalment** use the amounts that really applied. Without rows the current instalment applies as before.
- With **Plan a change** (later **Edit planned change**) you enter a **future** change, for example a price increase announced by the provider: the **day** and the new **amount per payment**. The day must be in the future and not after the contract end. Until then nothing changes, on that day Tariffy takes over the amount by itself, the payments before keep the old one. The block shows the change as "planned"; **Remove plan** in the dialog takes it back.
- When you **renew** a flat-rate contract and on a **tariff switch** the new term starts without the old history; the old term is in the history with its values.

The calculation rules are in [Payment history and one-off items](EN-Payment-History-and-One-off-Items).

## One-off items

Every contract has the block **One-time items** in its details. There you enter one-time amounts that are not part of the instalment, with **Description**, **Amount** and **Date** (the date is optional):

- a **positive** amount is a **credit**, for example a switching bonus,
- a **negative** amount is a **bill**, for example a broker's fee.

**Add item** creates an item, the pencil in its row edits it (it can be removed there too with **Delete item** and the question "Yes, delete"). From two items on, the row **Total over all terms** under the items shows the sum. An item dated before the start of the running term carries the note “earlier term”; it only counts in the total cost over all terms, not in the balance of the running contract. An item counts from its date (without a date at once). It changes the **Balance today** and the **Total cost** over all terms: a bonus lowers the cost, a bill raises it. **The forecast At contract end and the warning for a too low instalment still depend on the consumption only**, except for an item with the box **Count in the forecast** in the dialog: that item then carries the note "Counts in the forecast" and also counts in the forecast (meant for a credit or a balance due carried over, see [Payment history and one-off items](EN-Payment-History-and-One-off-Items)). One-off items apply to every kind of contract, are kept when you renew and on a tariff switch, and are part of the backup. For the streaming category the block does not appear as long as the contract has no one-off items. The field **New customer bonus** in the contract form stays as it was and is only displayed.

## Price history (preview)

For **electricity, electricity HT/NT, gas and water** the details have a collapsed block **Price history**. There you note **from when a price changes**, for example an increase announced by the provider for 1 January. Without entries it says "Nothing entered yet: the current price applies." and nothing changes.

**Enter a price from a date** opens a dialog: **Valid from** (the day, also in the future) and the prices that change (unit price, with HT/NT also the low tariff, with water also the wastewater price, and the base price). **Empty fields stay unchanged.** Each day counts once, at most 40 entries. The pencil in a row edits an entry and deletes it there. An entry with a day in the future is marked "planned". Only administrators can enter.

> **How it is calculated:** The **cost so far** splits the term at each entry and works out each period with the price that applied then (consumption from the meter's statistics, base price per period). **Before the first entry the contract's price applies**, so also enter the earlier price from the contract start, for example "from 01.01.2026: 0.30" and "from 01.06.2026: 0.35". The balance so far follows the new cost. Entries with a day in the future do not change the **cost so far** yet. With market-price tariffs, tiered prices, day/night rate, water with outdoor meters, a manual start value or a missing meter statistic Tariffy keeps calculating with the current price; the block then says "Cannot be worked out for this contract yet". **Forecast and instalment recommendation use the history as well:** the rest of the term is split at each entry, every piece is worked out with the price that applies then (the base price too), and the expected consumption still comes from the chosen forecast method. A price change entered in the contract ("price from a date") counts like an entry of the history; if the history has an entry for the same day, it wins. Entries after the end of the term change nothing. If the history cannot be applied unambiguously to the contract (see above, for dual tariff and water also with the forecast method "history"), the forecast stays as before. Retroactive entries also change the costs of the past. The price history belongs to the term: it starts again with a tariff switch, it is kept when you edit the contract, and it is part of the backup.

## Outdoor meters

For **water** the details have the block **Outdoor meters**. It records water that does not go into the sewer (garden, pool, irrigation): its consumption is part of the main meter and is charged without wastewater. Each row shows name, sensor, usage and cost ("12.0 m³ · 23.40 €"). **Add an outdoor meter** creates one, the pencil in the row edits it.

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/outdoor-meters-layout.png" alt="Details of the contract Wasser: blocks Contract, Prices, Usage, One-time items and Instalments paid side by side, below them the block Outdoor meters with the meter Garten and the button Add an outdoor meter" width="100%"></p>

*Figure: The details of the contract Wasser with the block Outdoor meters (meter "Garten", 12.0 m³ · 23.40 €; German labels in this screenshot).*

In the dialog you enter **Name**, **Consumption sensor** (a sensor, not the main meter), a **Start value** (optional) and an **Own price per unit** (optional). At most 10 outdoor meters are possible; deleting works in the edit dialog with **Delete meter** and the question "Yes, delete". More in [Water contract](EN-Contract-Water).

## Archive

A contract whose end has passed and that has no next contract gets the badge **Expired**. In the details there is the button **Archive** (asks first, "Yes, archive"). Then the contract leaves the overview, the costs, the contracts and the totals, appears in the **History**, and its reminders and warnings are off. Nothing is deleted; **Restore** in the History brings it back. Nothing is archived automatically. More in [Panel history](EN-Panel-History) and [Archive and history](EN-Archive-and-History).

## Delete a contract

**"Delete contract"** is in the edit dialog. Because this cannot be undone, the question appears in the dialog: "Delete the contract ... for good? This cannot be undone. Type its name to confirm." with an input field. The button **"Delete for good"** only becomes active when you type the **name of the contract**.

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/delete-contract-dialog.png" alt="Delete confirmation in the Edit contract dialog for Strom Haus: a note about deleting for good, an input field for the name with only Strom typed so far and the button Delete for good still greyed out" width="520"></p>

*Figure: The delete question. As long as the name does not match (here only "Strom" instead of "Strom Haus"), "Delete for good" stays locked (German labels in this screenshot).*

- Sensors, buttons and the device of the contract are removed, and so are open notifications about cancellation and instalment. The long-term statistics Home Assistant already recorded stay in its database. They can be removed in the developer tools under Statistics.
- Tariffy remembers the deleted contract for **30 days** and offers it in the **Settings** tab, in the **Backup** section, to bring back ([Panel backup](EN-Panel-Backup)).
- Deleting the **last** contract removes the panel from the sidebar. You then add a new contract under Settings → Devices & services → Tariffy → Add.

## Example: add a one-off item

You still have to book a fee of 12.50 € on the contract **Strom Haus**. In the mock data the switching bonus (+80.00 €, 15.01.2026) and the broker's fee (−25.00 €, 20.01.2026) are already there, and the row **Total over all terms** shows +55.00 €.

1. Tab **Contracts**, expand the row **Strom Haus** (click the row or the arrow).
2. In the block **One-time items** click **Add item**.
3. In the dialog "Add a one-time item" enter "Gebühr" as **Description**, "-12,5" as **Amount (+ credit, − bill)**, and the **Date** as you like; the box **Count in the forecast** stays off.
4. **Save**.

Then the item is in the list and **Total over all terms** shows +42.50 € (55.00 € − 12.50 €). By calculation **Balance today** also falls from −206.24 € to −218.74 €, because the item counts in the balance from its date. The forecast **At contract end** (−495 €) and the recommended instalment (127.66 €) do not change because they depend on the consumption only.

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/once-dialog.png" alt="Dialog Add a one-time item for Strom Haus: description Gebühr, amount minus 12.5, date empty, buttons Save and Cancel" width="520"></p>

*Figure: The dialog "Add a one-time item" with the example "Gebühr", −12.5 (German labels in this screenshot).*

## On a phone

On a phone the icons stay at the right of the row, name, provider and badge wrap, and the detail blocks expand one below the other. The bar with sorting and grouping is narrower than the screen, **New contract** stands below it. Everything else works as on the desktop.

<table align="center"><tr><td align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/mobile-contracts.png" alt="Contracts tab on a phone: the button New contract on top, below it the contracts as cards with the icons renew, next contract, edit and an arrow (dark design)" width="300"><br><sub>Dark</sub></td><td align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/mobile-contracts-light.png" alt="Contracts tab on a phone: the button New contract on top, below it the contracts as cards with the icons renew, next contract, edit and an arrow (light design)" width="300"><br><sub>Light</sub></td></tr></table>

*Figure: The Contracts tab on a phone (dark and light; German labels in this screenshot).*

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/list-390.png" alt="Contracts tab at 390 pixels width: New contract on top, each card with a badge, balance and the icons renew, next contract, edit and an arrow" width="300"></p>

*Figure: The same list at 390 pixels width (German labels in this screenshot).*

## Errors and notes

If an action fails, the error message appears in red under the buttons of the row. In a dialog it is "Saving failed: ..." when saving and "Deleting failed: ..." when deleting.

| Message or problem | Solution |
|---|---|
| "The form could not be loaded: ..." | Home Assistant was briefly unreachable or the contract is not loaded right now. Close the dialog and open it again. |
| "This form has fields the card cannot show yet. Please use the setup of Home Assistant." | Edit the contract under Settings → Devices & services → Tariffy. |
| No buttons or icons visible | The actions exist for administrators only ([Panel permissions and design](EN-Panel-Permissions-and-Design)). |
| Old interface, buttons missing | Hard-reload the page (Ctrl+F5). |

## See also

- [Panel overview](EN-Panel-Overview) and [Panel costs](EN-Panel-Costs): the views without actions.
- [Panel history](EN-Panel-History): earlier terms, archive, adding old contracts by hand.
- [Panel backup](EN-Panel-Backup): the Backup section in the Settings tab, bring back deleted contracts.
- [Creating contracts](EN-Creating-Contracts): the fields when creating.
- [Payments and costs](EN-Payments-and-Costs), [Payment history and one-off items](EN-Payment-History-and-One-off-Items), [Contract end and switching](EN-Contract-End-and-Switching), [Next contract or renew](EN-Next-Contract-or-Renew): the background of the actions.
