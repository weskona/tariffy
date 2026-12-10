[🇩🇪 Deutsch](Panel-Kosten) · 🇬🇧 English

# Panel: Costs

The **Costs** tab shows at the top how your costs split between categories, contracts or labels, and below it tables for metered and flat-rate contracts, house costs, groups, and loans and leasing. It is view only: you edit in the tab [Panel contracts](EN-Panel-Contracts).

**Contents:**
- [Period and mode](#period-and-mode)
- [Cost split](#cost-split)
- [The tables](#the-tables)
- [Groups](#groups)
- [Loans and leasing](#loans-and-leasing)
- [Example: the share of gas](#example-the-share-of-gas)
- [On a phone](#on-a-phone)
- [See also](#see-also)

<table align="center"><tr><td align="center" width="50%"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/english-costs.png" alt="Costs tab for July 2026: period, mode and the cost split with a ring chart and legend on top, below it the tables for metered contracts, flat-rate contracts, house costs, group, loans & leasing and the total tile (dark design)" width="100%"><br><sub>Dark</sub></td><td align="center" width="50%"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/english-costs-light.png" alt="Costs tab for July 2026: period, mode and the cost split with a ring chart and legend on top, below it the tables for metered contracts, flat-rate contracts, house costs, group, loans & leasing and the total tile (light design)" width="100%"><br><sub>Light</sub></td></tr></table>

*Figure: The Costs tab on the desktop (mock data of 12 July 2026, month July 2026, mode Prorated).*

## Period and mode

At the very top of the tab you set what is counted. The choice applies to the cost split and to the tables below.

| Choice | Values | Effect |
|---|---|---|
| **Period** | **Month** / **Year** / **Total** / **Plan** | "Month" and "Year" show one calendar month or calendar year, "Total" everything since the contract start ("so far"), "Plan" projects the cost to one year (for example Gas Heizung 140.00 € × 12 = 1,680.00 €). |
| **Mode** | **Prorated** / **Due** / **Usage** | Only for "Month" and "Year". It decides how the payments are assigned to the period (see below). |
| Navigation | Arrows left and right | Only for "Month" and "Year". The arrows page to the previous or next period, with its name in between (for example "July 2026"). Forward goes only up to the current month or year, back up to the earliest contract start, also from the history. |

The three modes:

- **Prorated:** every payment is spread over the months it covers (yearly ÷ 12, half-yearly ÷ 6, quarterly ÷ 3).
- **Due:** the payments that actually fall due in this period count (monthly, quarterly, half-yearly, yearly).
- **Usage:** for electricity, gas and water the usage costs count, otherwise the instalments spread over the days. Loans count prorated.

A term spanning several periods counts for its days in each of them. With "Month" and "Year", earlier terms and archived contracts count too, as far as their term falls into the period.

## Cost split

The **cost split** shows a **ring chart** with the total in the middle and the period below it (for example 2,124 € in "July 2026"). Next to it is a legend with amount and share per entry. Below the ring a bar shows the split by **metered contracts** (12.4 %), **flat-rate contracts** (3.7 %), **house costs** (1.5 %) and **loans & leasing** (82.5 %). With **By category**, **By contract** and **By label** you choose what the chart groups by:

| Grouping | Effect |
|---|---|
| **By category** | Adds up contracts of one category (two internet contracts become "Internet (2)"). |
| **By contract** | Shows each contract on its own, with the colours of a category in shades. |
| **By label** | Groups by the labels you assign to the contract's device in Home Assistant; contracts without a label are listed under "No label". If a contract has several labels, **Count in full** (it counts in full for each label, so the percentages add up to more than 100 %) or **Split** (its costs are split evenly) decides. If there are no labels yet, a note says how to assign them. |

Below the switches a note explains the chosen mode. If nothing accrued in the period, it says "There are no costs in this period."

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/cost-chart-sparte.png" alt="Cost split by category for Total (so far): loan, leasing, gas, electricity, electricity HT/NT, internet and more with amount and percent, 46,701 € in the middle" width="100%"></p>

*Figure: Period "Total" and "By category": the cost since the contract start, contracts of the same category are added up. Gas is in the legend with 991.76 € (2.1 %); the labels are German in this screenshot.*

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/cost-chart.png" alt="Cost split by contract for the year 2026: Baufinanzierung, Auto-Leasing, Gas Heizung, Strom Wohnung and more contracts with amount and percent, 24,696 € in the middle" width="100%"></p>

*Figure: Period "Year" (2026), mode "Prorated" and "By contract": each contract on its own, for the whole calendar year; the labels are German in this screenshot.*

<p align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/cost-chart-year.png" alt="Cost split by contract for the year 2025 with the earlier Strom Altvertrag and the terms counted for their days, 20,351 € in the middle" width="100%"></p>

*Figure: One year back with the arrows (2025): the cost of the calendar year also counts earlier terms and the archived contract Strom Altvertrag; the labels are German in this screenshot.*

## The tables

Below the chart are the tables. They all share one column grid, so the columns sit exactly below each other. With "Month" and "Year" there is an extra column **In the period** with the cost of the chosen period in the chosen mode (in the figure above in July 2026: Strom Haus 40.00 €).

**Metered contracts:**

| Column | Meaning |
|---|---|
| **Contract** | Name and provider. |
| **In the period** | The cost in the chosen month or year (only with "Month" and "Year"). |
| **Costs** | The cost until today, from the measured consumption. |
| **Balance today** | Credit (plus, green) or balance due (minus, red) until today. |
| **At contract end** | The forecast at contract end, projected from the consumption so far. |
| **Instalment** | The current instalment per month. |
| **Recommended** | The recommended instalment. If a credit already covers the costs it shows "no instalment needed". |

With a dual-tariff meter (electricity HT/NT) two rows appear below the contract, **High tariff** and **Low tariff**, with consumption and cost (900 kWh = 288.00 € and 600 kWh = 126.00 €).

**Flat-rate contracts:** **Costs** (the instalments due until today), **Remaining term**, **End** and **Instalment** (with the yearly figure below, for example "480 € / year"). There is no balance or forecast. A contract without an end shows "No contract end".

**House costs** (for example waste fees or property tax) have a table of their own with the same columns, except that the instalment is called **Amount**. They are flat-rate contracts and count in the totals.

Each table has a **Total** row. A note under the tables reminds you of the signs: "Positive is credit, negative is balance due. "At contract end" is projected from the consumption so far." At the very bottom the **Total** tile sums up three values: the cost in the chosen period (with "Month" and "Year"), the cost **so far** (46,701.00 €) and the cost **this month, prorated** (2,123.75 €). If the period includes cost of archived contracts, a note says so below.

> **Good to know:** How the cost is counted for flat-rate contracts paid in advance (quarterly, half-yearly, yearly) is in [Payments and costs](EN-Payments-and-Costs). One-off items go into the total cost, not into the forecast ([Payment history and one-off items](EN-Payment-History-and-One-off-Items)).

## Groups

If you give several contracts the same group name in the form (field **Group**), a table **Group: <name>** appears below the tables, with these contracts and a **Total** row for **Costs**, **Balance today**, **At contract end** and **Instalment**. It is only a shared view: the contracts stay independent and are still in the tables above, so the grand total counts them only once. A group appears from two contracts on. Flat-rate contracts and house costs have no balance and no forecast, they show a dash. In the mock data **Wasser** and **Abfallgebühren** form the group "Stadt Musterstadt" (together 447.69 € cost and 59.00 € instalment).

An example is a municipal water bill with several parts: one water contract for fresh water and wastewater, a second one only for the cistern water (see [Contract water](EN-Contract-Water#example-cistern-water-wastewater-only)) and a house costs contract for the rain water fee. There is no shared prepayment: enter the total instalment at one contract and 0 at the others (an instalment of 0 is possible), then the total is right.

## Loans and leasing

Loans and leasing have a **table of their own**, "Loans & leasing". The loan table has the columns **Paid**, **Remaining debt**, **Remaining payments**, **Payment** and **Total interest**, the leasing table **Costs**, **Remaining term**, **End**, **Payment** and **Kilometres** (driven and allowed, plus the projection). The note below says: "The totals of the tables above exclude loans and leasing. The cost split and the total tile include them." More about loans in [Loan contract](EN-Contract-Loan).

## Example: the share of gas

In the mock data the cost since the contract start ("Total") is 46,701 €, almost all of it loan and leasing. The gas contract **Gas Heizung** has 991.76 € cost so far:

1. You open the tab **Costs**.
2. You choose the period **Total** and **By category**.
3. The legend reads "Gas 991.76 € 2.1 %". That is 991.76 € ÷ 46,701 € = 2.1 %.

With the period **Plan** you see the instalment projected to a year instead: at 140.00 € a month Gas Heizung costs 1,680.00 € a year, 6.6 % of the 25,485 € of the plan. In the **month** July 2026 the gas contract counts 140.00 € of 2,124 € (also 6.6 %).

## On a phone

On narrow screens the switches sit one below the other, the legend below the ring, and each contract of the tables becomes a card with one row per column (In the period, Costs, Balance today, At contract end, Instalment, Recommended). The totals are rows of their own below.

<table align="center"><tr><td align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/mobile-costs.png" alt="Costs tab on a phone: switches, cost split and tables as cards one below the other (dark design)" width="300"><br><sub>Dark</sub></td><td align="center"><img src="https://raw.githubusercontent.com/wiki/weskona/tariffy/images/mobile-costs-light.png" alt="Costs tab on a phone: switches, cost split and tables as cards one below the other (light design)" width="300"><br><sub>Light</sub></td></tr></table>

*Figure: The Costs tab on a phone; the labels are German in this screenshot.*

## See also

- [Panel overview](EN-Panel-Overview): the tiles and cards.
- [Panel contracts](EN-Panel-Contracts): details and actions.
- [Payments and costs](EN-Payments-and-Costs): how the cost is counted.
- [Sensor reference](EN-Sensor-Reference): the same values as sensors.
