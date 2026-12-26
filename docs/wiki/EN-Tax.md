[🇩🇪 Deutsch](Steuer) · 🇬🇧 English

# Panel: Tax

The **Tax** tab collects, for one calendar year, what you marked as relevant for your tax return, sorted by **topics** such as "Handyman services", "Insurance" or "Work equipment". In January you find everything for the tax return on one page.

> **Important:** Tariffy gives no tax advice and knows no tax rules. It does not calculate or check anything, it only collects and sorts what you enter. What is deductible is up to you (or your tax software).

**Contents:**
- [Who sees the tab](#who-sees-the-tab)
- [One-off items with a topic](#one-off-items-with-a-topic)
- [Marking contracts](#marking-contracts)
- [What the tab shows](#what-the-tab-shows)
- [See also](#see-also)

## Who sees the tab

**Administrators** only. Topic, deductible share and receipt never go to other users and never appear as a sensor or attribute. They are also redacted in the diagnostics.

## One-off items with a topic

The dialog of a [one-off item](EN-Payment-History-and-One-off-Items) has four optional fields:

- **Topic for tax:** free text. Without a topic the item does not appear in the tab.
- **Of which deductible** and **Deductible in:** an amount in € or a percentage (0 to 100). If empty, the full amount counts.
- **Receipt:** text only, for example the file name of the invoice. There is no upload.

An invoice (negative amount) counts as cost, a credit reduces it. An item without a **date** has no year and does not appear; the tab points this out.

## Marking contracts

At the bottom of the **Tax** tab is the list **Contracts**. The pencil opens the dialog **Mark contract for tax**:

- **Topic:** empty means "not relevant for tax". An empty topic removes a marking again.
- **Deductible (% of the amounts paid):** default 100.

The cost of a contract in a year is **what was actually paid in that calendar year**:

| Contract type | Amount in the calendar year |
| --- | --- |
| Internet, insurance, streaming, house costs and other flat contracts | the payments of the year on their due date (like "Cost so far"), up to today |
| Electricity, gas, water | the instalments paid in the year (like "Instalments paid"), up to today |
| Earlier terms | the amount paid in the term, spread over the calendar years pro rata by days |

Electricity without an instalment (monthly billing) has no amount and does not appear. **Loans, leasing and feed-in** cannot be marked yet. The marking belongs to the contract: it stays when you edit the contract or switch to a next contract. It changes nothing in the figures and sensors of the contract.

## What the tab shows

At the top you choose the **year**. Below is one card per topic with the total, the deductible part and the single entries (one-off items with date and receipt, contracts with their percentage). The pencil on an entry opens its dialog. At the bottom is the **total deductible** of the year.

## See also

- [Payment history and one-off items](EN-Payment-History-and-One-off-Items): creating one-off items.
- [Panel: Permissions and design](EN-Panel-Permissions-and-Design): who sees what.
