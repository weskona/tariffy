🇩🇪 [Deutsch](Vertrag-Einspeisung) · 🇬🇧 English

# Contract: Feed-in

The **Feed-in** type tracks the **feed-in tariff** of your solar plant: how many kWh you fed in, what you get for it, and what is left after the metering fee. It is **income**, not a cost: it does not count in the costs of the other contracts.

**Contents:**
- [What feed-in can do](#what-feed-in-can-do)
- [Step by step](#step-by-step)
- [Signs](#signs)
- [Rate from a sensor](#rate-from-a-sensor)
- [Year change](#year-change)
- [See also](#see-also)

## What feed-in can do

- **One meter, one rate:** you choose the sensor with the energy fed in (kWh, counting) and the rate in €/kWh. A simple feed-in contract needs nothing more.
- **Two tiers (optional):** with **plant size (kWp)**, **limit of the first tier (kWp)** and **rate of the second tier** Tariffy uses the rate weighted by kWp.
- **Metering fee (optional):** cost per day (€), deducted from the payment.
- **Billing year:** **calendar year** (default) or **contract year**.
- **Forecast:** the feed-in of the whole year is estimated from last year's share, otherwise linearly (only after 14 days).
- **Meter protection:** meter resets, an unreachable sensor (the long-term statistics are used) and impossible jumps (more than plant size × 24 h × days) are caught; the card then shows a note.

## Step by step

1. In the panel **New contract**, type **Feed-in**.
2. **Provider** (grid operator), **tariff**, **start** and **end** (the fixed term, for example 20 years).
3. **Payment:** feed-in sensor and rate. If there is exactly one electricity contract with a **feed-in tariff**, the rate is pre-filled (a copy only).
4. **Settlement:** metering fee, **No instalment** or instalment, **Carry the balance over**.

## Signs

**Plus** means you receive money. **Minus** means you have to pay (for example when the metering fee exceeds the payment).

## Rate from a sensor

The rate can come from a sensor (for example for direct marketing). An invalid value (unavailable, unknown, empty, not a number, negative or above 1 €/kWh) is rejected. Then the **last valid value** applies, otherwise the **fixed rate**, otherwise it is **unknown** (the values are empty, never 0) and the card points it out.

## Annual reading

Usually the grid operator does not settle up to 31 December but up to the **meter reading of the reading day** (in December, a different day each year). Whatever is fed in after that until 31 December belongs to the **next** billing year. So enter the **annual reading**:

1. In the panel open the contract and click **Enter annual reading** under **Annual reading** (or **Configure** on the contract in Home Assistant).
2. Enter the **reading day** (pre-filled with today) and the reported **meter value in kWh**. The value is pre-filled from the feed-in sensor, please compare it with the meter.
3. The billing year now ends on that day (payment and metering fee up to the reading day), goes into the history, and the new year starts the day after with the reading as its starting value.

From 1 December the card shows **Annual reading due** as long as nothing is entered (there is no notification). Without an entry the automatic close on 31 December applies. If you enter the reading only after the year change (for example in January), Tariffy corrects the year already closed and the start of the new year. The day must lie in the billing year and not in the future; the value must not be negative. You can change or delete the entry in the same dialog.

**Entered later for a booked year:** if you enter the reading afterwards for an already booked year (for example via the pencil in "Earlier billing years"), Tariffy recalculates that year from your reading (quantity, remuneration, balance). Years with the network operator's bill figures are never overwritten.

**Meter and sensor differ:** the grid operator's reading always counts; the sensor measures at the inverter and is only a cross-check (1–2 % difference is normal). While typing, the dialog shows the sensor value on the chosen day and the difference. Up to max(50 kWh, 3 %) your reading is simply saved. For a larger difference Tariffy asks with the figures and you save with **Save anyway**. The calculation uses your reading: the year's amount = reported reading − reading at the start of the year, and the next year starts at the reported reading. Under every past billing year and in the tile you see how the sensor differs from the meter (display only).

## Calculate previous years from the sensor history

If you created the contract in Tariffy later, the earlier billing years are missing. As an admin you find the button **Calculate previous years from the sensor history** in the history (and in the **Earlier billing years** block). You first see a **preview**; nothing is saved until you click **Apply N years**:

- From the long-term statistics of the feed-in meter, Tariffy calculates the energy fed in for each billing year from the contract start up to last year (reset-safe).
- The remuneration uses the **current** safeguarded rate, the metering fee runs to the end of the year. Advance payments are unknown and stay empty; the balance is remuneration minus metering fee.
- Years without statistics for the meter are disabled (**no statistics**). If the statistics start in the middle of the first year, Tariffy calculates from that day and shows **(from 02.03.)**.
- Applied years are marked **calculated**. Existing years (closed automatically or read) are **never** overwritten or duplicated; you can run the function as often as you like.

### Enter the reading day for an earlier year

Every year in the history has a pencil **✎**. It opens **Annual reading \<year\>** with the reading day and the meter value. The value is suggested from the sensor history for the chosen day; compare it with the value you reported. Saving ends the year on the reading day (marked **read 04.12.2025**), the next year starts the day after and all following years are recalculated accordingly. The day must lie in the billing year and not in the future; the value must not be below the value at the start of the year or above the value of the following year.

## Fixes and additions (1.36.0-rc.2)

- **End and minimum term are optional.** Without an end the contract is open-ended; no remaining term or reminder.
- **Advance payment from date:** when your advance changes, enter it with a date. Year closing and the previous-years preview use the advance valid at the time.
- **Annual statement:** the pencil ✎ per year opens a dialog for reading day, meter reading, fed-in kWh, remuneration, metering fee and paid advances per statement. Empty fields stay calculated. The year is marked "per statement", never overwritten automatically and can be reset.
- **First previous year:** with a start value, reading at year end minus start value is used, cross-checked against the statistics (hint on deviation). Without a start value and with statistics starting later, the year is marked "(from dd.mm.)".
- **Total since start:** own tile and sensor *Feed-in total*.

## Year change

The contract **keeps running** for the whole term: there is no next contract and no renewing. Every finished billing year goes into the history **closed automatically** (even if Home Assistant was off at the turn of the year). With **Carry the balance over** the balance is booked as a carry-over into the new year. Years before the first run of Tariffy are not added later. The last contract year goes into the history when archiving, like any contract.

## See also

- [Creating contracts](EN-Creating-Contracts) · [Contract: Electricity](EN-Contract-Electricity) · [PV self-sufficiency](EN-PV-Self-Sufficiency) · [Sensor reference](EN-Sensor-Reference)
