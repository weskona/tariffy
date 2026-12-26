[🇩🇪 Deutsch](Abschlagsverlauf-und-Einmalposten) · 🇬🇧 English

# Payment history and one-off items

This page explains two tools in the panel with which you adjust the numbers of a contract to reality: the **payment history** ("Edit instalments") when your provider changed the instalment in the middle of the term, and **one-time items**, for example a switching bonus or a broker's bill. Both are in the tab **Contracts** and only for administrators.

**Contents:**
- [When you need the payment history](#when-you-need-the-payment-history)
- [Entering the instalments paid](#entering-the-instalments-paid)
- [Entering a price increase in advance](#entering-a-price-increase-in-advance)
- [How Tariffy calculates the history](#how-tariffy-calculates-the-history)
- [Earlier terms](#earlier-terms)
- [One-time items](#one-time-items)
- [Example](#example)
- [See also](#see-also)

## When you need the payment history

By default Tariffy calculates **Paid so far** with the current instalment for the whole term so far. If your provider has changed the instalment in the meantime, that is wrong: balance and forecast would be too optimistic or too pessimistic.

- If you change the instalment in the contract form, Tariffy remembers the date and the old value and uses the old amount only until then. Several changes on the same day count as one.
- If the provider changed the instalment more than once, or you no longer know the exact date, you enter in the **payment history** **what you really paid for each payment**. It then replaces the single change.

Without an entry everything stays as before. Loans have no payment history.

## Entering the instalments paid

1. In the tab **Contracts** open the details of the contract (arrow in the row).
2. The block **Instalments paid** shows what is recorded, each with **From** and the date. The last entry carries the word **current**. Without an entry it says **No history yet: the current instalment counts for the whole term.**
3. Click **Enter instalments paid** (no history yet) or **Edit instalments** (there is one already).
4. The dialog **Instalments paid** opens with **one field per payment**:
   - for monthly payment one field per month (columns **Month** and **Instalment (€)**),
   - for quarterly payment four fields a year, for half-yearly two, for yearly one (columns **Payment** and **Amount per payment (€)**), each on the day of the debit.
5. Enter in each field what was paid for that payment. **A change also applies to the following payments that still have the same amount.** So only change the fields that differ. A comma or a point works as the decimal separator.
6. **Payments that have not been due yet** are locked and show the current instalment. **The last payment that is due is the current instalment** of the contract.
7. Click **Save**.

**A payment was skipped?** Enter **0** for that payment (for example for September if the supplier did not debit the instalment) and the normal amount again for the next month, because a change also applies to the following payments that have the same amount. A **0 in the last payment** is not possible, because the last payment is the current instalment that goes on. The skipped payment then counts as nothing paid in **Paid so far**.

An empty field takes the amount of the payment before it, only the first field has to be filled. Otherwise the dialog says **Enter an amount for the first month.**

Error messages of the dialog:

| Message | Cause |
|---|---|
| **A date is not valid (not in the future, each month once).** | a date in the future or twice |
| **An amount must not be negative.** | an amount is negative or not a number |
| **The last month is the current amount that goes on and must be above zero. Only an earlier payment can be 0.** | the last field is 0 |
| **Too many changes (60 at most).** | more than 60 changes in the history |
| **This contract has no instalments.** | the contract is a loan |
| **The contract needs a start date before the instalments can be entered by month.** | the start is missing in the contract |

Only the payments where the amount changes are stored. Each entry consists of the date (**From**) and the amount **per month**. For quarterly payment Tariffy divides the entered amount by 3, for half-yearly by 6, for yearly by 12. An empty history deletes it, the instalment of the contract stays.

> **Good to know:** If the instalment is changed later in the contract form and there is a history already, Tariffy appends a new entry with today's date. For a change on the same day it replaces the last entry.

## Entering a price increase in advance

If your provider has announced an increase (for example "from 12 Jan 2027 35.49 € instead of 33.49 €"), enter it now so that you do not forget it:

1. In the **Instalments paid** block open **Plan a change**.
2. Enter the day at **From** (it must be in the future and before the end of the contract) and the new **amount** per payment.
3. Save. The block now shows a row with **From**, the date and the word **planned**.

Until that day **nothing** changes: instalment, costs and forecast stay as they are. On the day Tariffy takes over the new amount by itself and counts the payments before it with the old amount and the ones from that day with the new one. That also holds if Home Assistant only notices the day later. **Edit planned change** changes the plan, **Remove plan** deletes it.

This is **not a successor contract**: the contract goes on, only the amount changes. There is at most one planned change. A switch to a successor contract does not carry it over.

## How Tariffy calculates the history

- **Metered contracts:** Each amount applies for the months between its date and the next entry (days ÷ 30.44). Before the first entry its amount applies. From the last entry on the current instalment applies. Entries that have not been reached yet do not count.
- **Flat-rate contracts:** Each debit counts with the amount that applied on its day.
- What changes is **Paid so far** and with it **Refund/balance due (so far)**, the forecast **Refund/balance due (contract end)** and **Instalment adjustment (recommended)**. **Cost (so far)** does not depend on the instalment.
- The history **replaces** the single change with date and old value.
- The calculation path is in [Payments-and-Costs](EN-Payments-and-Costs).

## Earlier terms

The same input exists when you enter an old contract in the tab **History** (button **Add an old contract**). In the dialog, below the fields, there is the collapsible area **Instalments by payment (optional)** with the same grid, not visible in the screenshot. From the payments Tariffy calculates the grey field **Instalments paid (€)** and the **Balance (€)**. If the area stays empty, the single **Instalment per month** applies.

![Dialog Add an old contract: contract Strom Haus, start 01.01.2024, end 31.12.2024, unit price 0.30, base price 10, instalment 90, consumption 3000 typed by hand and the grey calculated fields cost, instalments paid and balance](https://raw.githubusercontent.com/wiki/weskona/tariffy/images/term-dialog.png)

*Figure: The dialog for an old contract (German interface; in English it is titled "Add an old contract"). The grey fields show the calculated value with the note "Berechnet" ("Calculated"). Sample data.*

More about the history is in [Archive-and-History](EN-Archive-and-History) and [Panel-History](EN-Panel-History).

## One-time items

A **one-time item** is an amount that does not belong to the monthly instalment: a **switching bonus** or **new-customer bonus** (positive) or, for example, a **broker's fee** (negative).

1. In the tab **Contracts** open the details of the contract.
2. In the block **One-time items** click **Add item**.
3. In the dialog **Add a one-time item** fill in:
   - **Description** (at most 100 characters),
   - **Amount (+ credit, − bill)**: positive for a credit, negative for a bill, not zero,
   - **Date** (optional),
   - **Count in the forecast (for example a carry-over of a credit)** (tick box, optional), see below.
4. Click **Save**.

With the pencil in the row (**Edit item**) you change an item, and the dialog also has **Delete item** with the question **Delete this item?** and **Yes, delete**. Up to 50 items are possible per contract.

![Dialog Add a one-time item for Strom Haus: description Gebühr, amount minus 12.5, date empty, buttons Save and Cancel](https://raw.githubusercontent.com/wiki/weskona/tariffy/images/once-dialog.png)

*Figure: The dialog for a one-time item (German interface), here with a bill (negative amount). Sample data.*

The **date** decides from when an item counts:

- **With a date in the past or today:** It counts at once.
- **With a date in the future:** It counts only from that day.
- **Without a date:** It counts at once and belongs to the running term.
- An item dated before the contract start no longer belongs to the running term, but counts in the **Total cost**.

What a one-time item changes:

| Value | Effect |
|---|---|
| **Refund/balance due (so far)** (balance today) | plus the sum of the items of the running term |
| **Total cost** (in the panel) | minus the sum of all items: a bonus lowers, a bill raises the total cost |
| **Cost (so far)** | unchanged |
| **Refund/balance due (contract end)** and the low-instalment warning | unchanged: they stay a pure consumption calculation. **Exception:** an item with the tick box **Count in the forecast** |

**The tick box "Count in the forecast"** is meant for a credit or an amount due that you take along from an earlier contract (for example when you only had to change the price and created a next contract for it). An item marked like this also counts in the **forecast at the contract end** and in the **instalment adjustment**, so the forecast does not show an amount due that does not know your credit. It does **not** count in the total cost, because it is neither a bonus nor a bill. The tick box **Carry over the balance (credit / amount due) of the previous term** creates exactly such an item at the switch, see [Contract end and switching](EN-Contract-End-and-Switching#carrying-over-a-credit-or-amount-due).

If you carried the balance of a term over to the next one, the row of the finished term in the history carries the note “→ carried into the next term”. The amount then stands in that term as a record and in the running contract as a carry-over item; adding up the balances of the table counts it twice. This is a display only.

One-time items belong to the **contract**, not to a term. They stay at a tariff switch. With more than one item the block shows a row **Total over all terms** with the sum (without the automatic carry-over). An item dated before the start of the running term carries the note “earlier term”; it only counts in the total cost over all terms, not in the balance of the running contract. A streaming contract has the block too, for example for cashback you received (as a credit with a positive amount).

## Example

The contract Strom Haus from the sample data of the panel (reference date 12 July 2026) has two one-time items.

<table align="center"><tr><td align="center" width="50%"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/english-contracts.png" alt="Contracts tab: sorting, grouping and the button New contract on top, below them the contracts grouped by category, each with a badge, balance and the icons next contract, edit and an arrow for the details (dark design)" width="100%"><br><sub>Dark</sub></td><td align="center" width="50%"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/english-contracts-light.png" alt="Contracts tab: sorting, grouping and the button New contract on top, below them the contracts grouped by category, each with a badge, balance and the icons next contract, edit and an arrow for the details (light design)" width="100%"><br><sub>Light</sub></td></tr></table>

*Figure: Contracts tab with the details of Strom Haus. The block One-time items shows the two items and their net sum.*

| Item | Date | Amount |
|---|---|---|
| Wechselbonus | 15 Jan 2026 | +80.00 € |
| Honorar Makler | 20 Jan 2026 | −25.00 € |
| **Total over all terms** | | **+55.00 €** |

```
Paid so far                               =  252.30 €
Cost (so far)                             =  513.54 €     (unchanged)
Balance without items                     = 252.30 € − 513.54 € = −261.24 €
Refund/balance due (so far)               = −261.24 € + 55.00 €  = −206.24 €
Total cost                                = 1,042.50 € + 1,166.20 € + 513.54 € − 55.00 € = 2,667.24 €
Refund/balance due (contract end)         = −495.29 €     (unchanged)
```

For the payment history the example comes from the Tariffy tests: A gas contract has run since 1 Jan 2026, today is 18 Nov 2026 (321 days). The instalment was **178 €** from January to July, **174.41 €** in August, **215 €** since September (the current one). So the dialog holds three changes: **178** in January, **174.41** in August, **215** in September.

```
Paid so far with history    = 178 € × 6.96 months + 174.41 € × 1.02 months + 215 € × 2.56 months ≈ 1,968.20 €
Paid so far without history = 215 € × 321 ÷ 30.44                                                ≈ 2,267.25 €
```

Without the history Tariffy would assume about 299 € more paid than you really paid. With the history **Refund/balance due (so far)** and the forecast **Refund/balance due (contract end)** come out correspondingly lower, and the recommendation **Instalment adjustment (recommended)** goes up.

## See also

- [Payments-and-Costs](EN-Payments-and-Costs): how cost, balance and forecast come about
- [Panel-Contracts](EN-Panel-Contracts): the Contracts tab in the panel
- [Panel-History](EN-Panel-History): earlier terms and entering old contracts by hand
- [Archive-and-History](EN-Archive-and-History)
- [Sensor-Reference](EN-Sensor-Reference)

> **Tax:** A one-off item can optionally carry a topic, a deductible share and a receipt. It then appears in the [Tax](EN-Tax) tab.
