🇬🇧 English · [🇩🇪 Deutsch](Prognose)

# Forecast

This page shows at a glance how Tariffy predicts consumption and costs until the end of the contract, which methods there are, what happens when data is missing, and how to use the month list and a price change within the term. The calculation in detail is on [Payments and costs](EN-Payments-and-Costs#forecast-from-the-meter-history-optional).

**Contents:**
- [The methods](#the-methods)
- [What never changes](#what-never-changes)
- [Fallback to linear](#fallback-to-linear)
- [Month list](#month-list)
- [Price change within the term](#price-change-within-the-term)
- [Where you see it](#where-you-see-it)

## The methods

You set the method in the contract form at **Forecast method** (electricity, electricity with high/low tariff, gas, water). Without a choice, **Linear** applies.

| Method | What it does | Needs |
|---|---|---|
| **Linear** (default) | Extrapolates the consumption so far evenly over the term. | Nothing. |
| **From last year's meter history** | Takes the rest of the term from the same period of the previous year, scaled by how much you use now compared to then. | Long-term statistics of the consumption sensor. |
| **Average of the last two / three years** | As above, averaged over several previous years. | Statistics of the previous years (years without complete statistics do not count). |
| **Annual usage with monthly profile** | Distributes the annual usage you entered over the months by a profile. | The field **Annual usage**; no statistics. |

An example for electricity: by 1 July you used 1,800 kWh; last year it was 1,200 kWh in the same period and 800 kWh afterwards. Linear gives 3,620 kWh for the whole term. From the history you get 1,800 + 800 × 1.3 = 2,840 kWh, because last year shows that consumption in the second half was clearly lower.

## What never changes

- **Without a chosen method** everything stays as before: same numbers, same sensors, same attributes.
- **Cost so far**, **consumption so far** and the **balance today** never depend on the forecast; only the numbers at contract end and **Instalment adjustment (recommended)** do.
- With **PV self-sufficiency**, the PV self-sufficiency applies, not these methods.

## Fallback to linear

If something is missing, Tariffy **automatically calculates linearly** and never fails:

| Situation | Result |
|---|---|
| No or incomplete statistics for the previous year | Linear. With the average only years with complete statistics count; with one year it equals the simple history. |
| Meter younger than a year, nothing counted last year | Linear. |
| Term longer than a year, or without an end and older than a year | Linear. |
| Monthly profile without **Annual usage** | Linear. |
| Monthly profile with high/low tariff or water with outdoor meters | Linear. |
| High/low tariff: one register without statistics | Linear. |

Which method actually calculated is shown in the attribute `prognose_methode_verwendet`.

## Month list

With a chosen method (or a price change) the sensor **Refund / balance due at contract end** gets the attribute `prognose_monate`: for every month of the **rest of the term** the expected consumption (in the unit of your meter) and the **energy costs** (without the base price). The current month counts from today. The attribute `prognose_verteilung` names how the rest was spread over the months: `historie` (by last year's course), `profil` (by the monthly profile) or `linear` (by days, also as a fallback when single months have no statistics). The attribute is the basis for charts, for example with an ApexCharts card.

## Price change within the term

If a price change in the middle of the term is known (price adjustment by the supplier), enter **Price change during the term: from** and **New energy price** in the contract form, both together. Tariffy splits the forecast on that day: the consumption before it is calculated at the old price, the consumption after it at the new price. The costs at contract end use the resulting **average price**; it is in the attribute `prognose_preiswechsel` (`datum`, `arbeitspreis_neu`, `arbeitspreis_gemischt`). The month list splits the month of the change on that day.

This applies to **electricity and gas with a single price**. It does not apply to tiered prices, dynamic tariffs, high/low tariff, water and PV self-sufficiency, nor when the date is already past or after the contract end; there it is ignored. **Cost so far** keeps using the current price. After the change you simply enter the new price as the energy price.

## Contract without an end, older than a year

If a contract has **no contract end** and has been running for **more than a year**, the consumption so far is larger than one year's consumption. Tariffy then no longer uses the average since the contract start (it distorts the seasons) but the **actual consumption of the last 365 days** (up to yesterday) from the long-term statistics of the consumption sensor. With high/low tariff both registers count. If the statistics are missing or nothing was counted, the previous calculation stays. With PV self-sufficiency and for contracts with an end nothing changes. For the **instalment advice** there is no remaining term for such a contract after its first year over which the difference could be spread. Tariffy then recommends the instalment that fits the **costs of one year** (costs of the last 365 days divided by 12). In the first year it stays at the calculation up to the end of the contract year; in the last weeks before it the panel names the amount for the next year. The panel then calls this value **"Last 365 days"** (a rolling year) instead of "Projected for the term"; "Usage so far" stays the consumption since the contract start and is therefore larger.

## Where you see it

- In the **panel**, tab **Contracts**, in the details of the contract: the block **Forecast of the rest of the term** with method, distribution, price change and the months.
- As **attributes** on the sensor **Refund / balance due at contract end** (see [Sensor reference](EN-Sensor-Reference)).
