[🇩🇪 Deutsch](Vertragsende-und-Wechsel) · 🇬🇧 English

# Contract end and switching

This page shows what Tariffy does for you around the end of a contract: remind you to cancel, keep the next contract ready and switch automatically on the due date, or renew a flat-rate contract. It is for everyone who does not want to lose track of their contracts.

**Contents:**

- [The life of a contract](#the-life-of-a-contract)
- [Cancellation reminder](#cancellation-reminder)
- [Notice period and minimum term](#notice-period-and-minimum-term)
- [Planning the next contract](#planning-the-next-contract)
- [Short form for streaming](#short-form-for-streaming)
- [Automatic switch on the switch date](#automatic-switch-on-the-switch-date)
- [Renewing a contract](#renewing-a-contract)
- [The buttons per contract](#the-buttons-per-contract)
- [Example with numbers](#example-with-numbers)

## The life of a contract

The diagram shows the paths a contract can take in Tariffy. It describes only what the integration really does: nothing is archived automatically, and Tariffy never cancels for you, it only reminds you.

```mermaid
flowchart TD
    A["Create contract"] --> B["Contract runs"]
    B --> C{"Reminder set and reminder date reached?"}
    C -- "yes" --> D["Message in the notification centre, optional push, button Confirm cancellation"]
    C -- "no" --> E
    D --> E{"What happens at the contract end?"}
    E -- "Next contract planned" --> F["Switch date reached or button Switch now"]
    F --> G["Old term goes to the history, new contract runs"]
    G --> B
    E -- "Renew, flat-rate contracts only" --> H["Old term goes to the history, contract runs on with a new start"]
    H --> B
    E -- "neither, the end has passed" --> I["Expired, archiving is possible"]
    I -- "Archive" --> J["Archive in the History tab"]
    J -- "Restore" --> B
    B -- "Delete" --> K["Deleted, can be brought back for 30 days"]
```

## Cancellation reminder

The reminder exists when the contract has a **contract end** and **Cancellation reminder** is not set to "No reminder". The choices are "1 month before" to "4 months before". You set it when you create the contract or later under **Edit contract** (see [Creating-Contracts](EN-Creating-Contracts)).

As soon as the reminder date is reached, this happens:

1. A **persistent notification** titled "Kündigung: <contract name>" appears in the Home Assistant notification centre. It names provider, tariff and contract end. The text of the message is in German.
2. If a **Notification target (notify service)** is set, **one** push message with the same text is sent. The target is optional, for example `notify.mobile_app`.
3. The button **Confirm cancellation** becomes available. With it you acknowledge the reminder: the persistent notification disappears and does not come back for this term.

The reminder is on from the reminder date up to and including the contract end. After that it is off. The sensor "Cancellation reminder" shows the reminder date as its value, and the panel shows it as "Reminder from" in the contract details.

You can acknowledge in three places, they do the same:

- with the button **Confirm cancellation** on the contract's device in Home Assistant,
- in the panel, in the **Contracts** tab, in the details of the contract (the button there is called **Acknowledge cancellation**, a confirmation question follows, see [Panel-Contracts](EN-Panel-Contracts)),
- in the **Next contract** dialog with the tick box **Mark the cancellation as done** (see below).

> **Good to know:** Entering a next contract does not end the reminder by itself. You acknowledge it yourself, or you leave the tick box in the next-contract dialog switched on.

> **Good to know:** If the contract end, the reminder lead time or the notice period change while editing, the reminder starts over: the acknowledgement and the "push already sent" marker are forgotten. If none of them changes, both are kept. An archived contract no longer reminds, and archiving removes the persistent notification.

## Notice period and minimum term

Both fields are optional and are in the contract form (creating and **Edit contract**).

- **Notice period (months):** how many months before the contract end the cancellation must be received. If it is set, the reminder refers to the **last day to cancel** (contract end minus notice period) instead of the contract end. The message names that day. The sensor "Cancellation reminder" has the attributes `kuendigungsfrist_monate` and `kuendigung_bis` for it.
- **Notice period (days):** in addition to or instead of the months you can enter the notice period in days, for example 14 days to the end of a month. Months and days add up: contract end minus the months, then minus the days. The sensor has the attribute `kuendigungsfrist_tage` for it, and the panel shows the notice period in months and/or days.
- **Minimum term (months):** the panel shows "until <start + minimum term>". It does not affect any reminder.

Rule for the reminder date: contract end minus (reminder months plus notice period in months), then minus the days of the notice period. If the reminder is set to "No reminder", there is no reminder even with a notice period; the last day to cancel is still shown.

> **Good to know:** A tariff switch keeps the notice period (months and days) and the message settings (time, own title and text), not the minimum term.

### Time, title and text of the message

Three more optional fields in the contract form control the message of the reminder (persistent notification and push to the notification target):

- **Reminder time:** on the day it is due the message comes only from this time on, for example 09:00. Without it the message comes at the first update of the day. The sensor "Cancellation reminder" shows `aktiv` from the due day regardless; it has the attribute `uhrzeit` for the time.
- **Reminder title (own)** and **Reminder text (own)**: replace the standard title ("Kündigung: <contract name>") and the standard text. In both you can use these placeholders in square brackets: `[vertrag]` (name of the contract), `[ende]` (contract end) and `[kuendigung_bis]` (last day to cancel). Example: title "Contract ends", text "Check mobile kid, cancel by [kuendigung_bis]". Empty = standard.

If title, text or time change, the acknowledgement and the "push already sent" marker are kept. If you need the message more often (for example daily), use the automation at [Automations](EN-Automations).

## Planning the next contract

If you already know what comes next, enter the next contract. Tariffy then takes it over by itself on the switch date.

**In the panel (administrators):**

1. Open the **Contracts** tab.
2. In the contract's row click the icon **Plan next contract** (if a next contract is already stored, it says **Edit next contract**).
3. Fill in the dialog "Next contract · <contract name>". Fields you leave empty keep the value of the running contract.
4. Click **Save**. Home Assistant then reloads the contract.

Alternatively you can do it in Home Assistant under **Settings → Devices & services → Tariffy → [Contract] → Options**; it is the same form the panel opens. For a loan the panel shows no icon for a next contract, it has a follow-up financing instead (see [Contract-Loan](EN-Contract-Loan)).

![Dialog Next contract for Internet, step Prices: chips Switch, New plan, Prices and Handover at the top, below them new instalment and new base price with a note on what applies now, at the bottom Cancel, Back, Next and Save](https://raw.githubusercontent.com/wiki/weskona/tariffy/images/next-contract-dialog.png)

*Figure: The dialog "Next contract · Internet", step "Prices", with mock data (German interface). The date format follows your browser.*

The fields of the form (for electricity, gas and water, unit price, consumption values and more are added depending on the contract):

| Field | Meaning |
|-------|---------|
| Switch date (start of new contract) | The day the new contract takes over. **Leaving it empty removes a planned switch.** |
| Provider (new), Customer number (new), Tariff name (new) | New master data |
| Instalment new (€/month), Base price new (€/month) | New amounts |
| Contract end new / valid until | End of the new term |
| Carry over the balance (credit / amount due) of the previous term | Electricity and gas only, off by default. See [Carrying over a credit or amount due](#carrying-over-a-credit-or-amount-due). |
| Mark the cancellation as done | Only in the panel and only while the reminder is active. Ticked by default: after saving, the reminder is acknowledged. |

### Carrying over a credit or amount due

At a switch the new contract normally starts at zero: the credit or amount due of the old term is then only in the history. If the provider stays the same (for example a price rise with a new contract) you can take the balance along: tick **Carry over the balance (credit / amount due) of the previous term** in the **Next contract** dialog (electricity and gas only, off by default).

- On the switch date Tariffy then creates a one-off item **"Carry-over from the previous term"**, dated at the start of the new term, with the balance of the old term (the same value that is shown as the balance in the history). A credit is positive, an amount due negative.
- The carry-over counts in the **balance of the current term** ("Refund/balance due so far") and in the **forecast at the contract end** including the instalment adjustment, because it writes the state of the billing forward. It does **not** count in the cost over all terms, because it is neither a bonus nor a bill.
- **Settling it:** when the annual or final bill arrives, enter it as a one-off item and settle the carry-over with it. If you get a credit of 100 € paid out, the item is **−100**; if you pay an amount due of 80 € afterwards, it is **+80**. The balance is then back at what the new contract itself results in. In the panel you can also change or delete the carry-over under **One-off items**.
- The tick applies to this switch only and is used up with it. At the next switch you tick it again if you want it.

With **Remove next contract** (asks first) you take the plan back; the running contract stays unchanged. A planned contract shows as a note "Next contract from <date>: <name>" and on the sensor "Next switch" (value: the switch date, attributes: the new values).

## Short form for streaming

The **Streaming** kind has a shorter form, also called "Plan next contract":

| Field | Meaning |
|-------|---------|
| Start of the new term | Without input the **day after the contract end** is suggested. Leaving it empty removes a planned contract. |
| Tariff name (new) | Name of the new tariff |
| Payment interval (new) | Monthly, Quarterly, Half-yearly or Yearly, for example from yearly to monthly |
| Amount per payment (new, €) | The amount per debit; Tariffy converts it to the monthly amount internally |
| End of the new term / valid until | End of the new term |

Provider, customer number and base price are shown only if an already planned contract has them. Whatever you do not change stays as in the running contract, including the payment interval. The first debit of the new term is its start. All other kinds keep their normal form. More on streaming: [Contract-Streaming](EN-Contract-Streaming).

## Automatic switch on the switch date

Tariffy checks the switch every day at 00:00:01, also on every regular update (every 6 hours) and after Home Assistant starts. If the switch date is reached or passed, this happens:

1. For electricity, gas and water the **consumption of the ending term is frozen** (sensor "Consumption (last period)") together with its real duration in months. The sensor "Monthly payment (recommended)" works from it for the new contract. Details and a worked example are on [Next-Contract-or-Renew](EN-Next-Contract-or-Renew).
2. The **old term goes to the history** (period, provider, tariff, prices, instalment, cost, consumption, balance; no customer or meter numbers), see [Archive-and-History](EN-Archive-and-History). At most 50 terms are kept per contract, the oldest drop out.
3. The **contract data is replaced by the next contract**. Fields you left empty in the next contract keep their previous value.
4. The integration reloads the contract, because the new contract may need other sensors (for example for tiered prices).

Also kept are the reminder lead time, notice period (months and days), reminder time, title and text, notification target, one-off items, own icon, the PV self-sufficiency settings, the outdoor meters of a water contract (without their start value) and, for leasing, the vehicle and the kilometre rules. Not kept are the payment history, the minimum term, a manual meter reading at contract start, the odometer at start and a manually entered odometer. Acknowledgements and "push sent" markers of the old term are dropped too, so the reminder starts over for the new contract end.

> **Good to know:** The option "Warn if instalment is too low" with its warning threshold is not among the values that are kept. Check it under **Edit contract** after a switch.

> **Good to know:** The switch also happens if Home Assistant was off on the switch day: it is made up on the next start. The consumption of the old term is then determined from the long-term statistics of the meter. If they are missing, or a manual meter reading at contract start is set, nothing is frozen.

## Renewing a contract

**Renew** exists for contracts without a consumption meter (internet, mobile, streaming, insurance, leasing, loan, other) as long as they are not archived. Electricity, gas and water cannot be renewed, use the next contract for them. A **contract end is not required**: an open-ended contract can be renewed too, for example after a price adjustment.

1. In the panel open the **Contracts** tab and click the icon **Renew contract** (two arrows in a circle) in the row.
2. The dialog suggests a start on the day after the current end and a new end one year later. If the contract has no end, the start is today and the end is empty. Payment interval and amount are pre-filled as before.
3. Enter the new **Amount per payment**. The dialog shows at once by how many percent the contract gets dearer or cheaper, compared per month.
4. Click **Renew**.

![Dialog Renew contract for Internet: start, end, payment interval yearly, amount per payment 432 with the note 10.0 % cheaper, first debit optional](https://raw.githubusercontent.com/wiki/weskona/tariffy/images/renew-dialog.png)

*Figure: The dialog "Renew contract" with mock data (German interface): 432 € a year instead of 39.99 € a month makes 36.00 € a month, so "10,0 % günstiger" (10.0 % cheaper).*

This happens when you renew:

- The current term goes to the **history**.
- The contract runs on with the new start, end and amount. Provider, tariff, customer number and everything else stay.
- Acknowledged reminders, the payment history and an archive marker belong to the old term and start over. The reminder follows the new end.
- An open reminder and the instalment warning are removed as notifications.
- The **First debit (optional)** is only needed if the first debit of the new term is not on its start.

A **loan** has a **follow-up financing** instead, with a new amount, interest and term; the amount is usually the remaining debt (see [Contract-Loan](EN-Contract-Loan)).

## The buttons per contract

In Home Assistant every contract has three buttons on its device. They are available only when they can do something.

| Button | Available when | Effect |
|--------|----------------|--------|
| Switch now | a next contract is planned | Takes over the next contract at once, without waiting for the date. Freezes the consumption of the ending term exactly like the automatic switch. |
| Confirm cancellation | the reminder is active right now | Acknowledges the reminder and removes the persistent notification. |
| Confirm low-instalment warning | the back-payment warning is waiting to be acknowledged | Acknowledges the warning and removes the persistent notification. If the forecast later recovers above the threshold and then worsens again, the warning comes back by itself. |

> **Good to know:** **Switch now** exists only as a button in Home Assistant, not in the panel. The start of the new term is the stored switch date, even if it is still in the future.

## Example with numbers

Example: an electricity contract ends on 31 Dec, the notice period is 3 months, and **Cancellation reminder** is set to "3 months before".

- The cancellation has to be received by **30 Sep** (31 Dec minus 3 months).
- The reminder comes on **30 Jun** (31 Dec minus 3 plus 3 months), 6 months before the contract end.
- The message names 30 Sep as the last day to cancel. You cancel with the provider and press **Confirm cancellation**.
- Without a notice period the reminder would come on 30 Sep, three months before the end.

This matches the integration's tests (contract end 31 Dec 2026, notice period 3, reminder 3: last day to cancel 30 Sep 2026, reminder date 30 Jun 2026).

## See also

- [Next-Contract-or-Renew](EN-Next-Contract-or-Renew): what changes in the sensors, and when to use which
- [Archive-and-History](EN-Archive-and-History): archive expired contracts, view and add earlier terms
- [Automations](EN-Automations): your own reminders and warnings
- [Creating-Contracts](EN-Creating-Contracts): set the reminder, notice period and notification target
- [Panel-Contracts](EN-Panel-Contracts): all actions in the Contracts tab
- [Payments-and-Costs](EN-Payments-and-Costs): instalment warning and recommended instalment
