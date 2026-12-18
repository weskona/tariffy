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

## Year change

The contract **keeps running** for the whole term: there is no next contract and no renewing. Every finished billing year goes into the history **closed automatically** (even if Home Assistant was off at the turn of the year). With **Carry the balance over** the balance is booked as a carry-over into the new year. Years before the first run of Tariffy are not added later. The last contract year goes into the history when archiving, like any contract.

## See also

- [Creating contracts](EN-Creating-Contracts) · [Contract: Electricity](EN-Contract-Electricity) · [PV self-sufficiency](EN-PV-Self-Sufficiency) · [Sensor reference](EN-Sensor-Reference)
