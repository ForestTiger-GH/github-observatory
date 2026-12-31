# Which changes affect price, capacity or funded use?

A change in context size, the price of reading cached tokens and the amount included in a plan can occur separately. A fixed basket isolates one comparison. On 45,000 ordinary input and 30,000 output tokens the GPT-5.6 Sol promotional change lowered the short Standard charge by about 30.7%. A later halving of the GPT-6 Sol family's read rate changes nothing on that same uncached basket.

This is a historical comparison of selected OpenAI events through December 30, 2026. Some dates are better established than others. These are comparison inputs with stated limits, separate from the [Observatory's chosen attribution dates](03-Request-pricing-and-effective-dates.md#1-the-date-of-the-model-assumption).

1. Compare price events on short requests of constant size.
2. Identify which capabilities and service changes affect the calculation.
3. Reconcile purchased credits and included usage separately.

## 1. Price events with a common basket

**1.1.** Take thirty short text requests, each with 1,500 ordinary input and 1,000 output tokens. Assume zero cache activity, no tools and Standard processing. This avoids assigning a single 75,000-token request to a small early context. With prices in USD per million, basket USD = 0.045 × ordinary + 0.030 × output. The read column is for other workloads. A dash means this comparison has no separate read price for the event. Never use it as a free rate.

**1.2.** Select the intended model and snapshot before looking up an event. Models coexist. The next row need not terminate the previous offer. Context is per request, with K and M denoting approximate thousands and millions. The table gives API dates or price events. It does not record access by a particular account.

| Event | Model or change | Context | Ordinary | Read | Output | Basket USD |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2023-03-01 | GPT-3.5 Turbo | 4K | 2.00 | — | 2.00 | 0.15 |
| 2023-03-14 | GPT-4 | 8,192 | 30.00 | — | 60.00 | 3.15 |
| 2023-06-13 | GPT-3.5 Turbo, input cut | 4K | 1.50 | — | 2.00 | 0.1275 |
| 2023-11-06 | GPT-3.5 Turbo, 1106 | 16K | 1.00 | — | 2.00 | 0.105 |
| 2023-11-06 | GPT-4 Turbo preview | 128K | 10.00 | — | 30.00 | 1.35 |
| 2024-02-01 | GPT-3.5 Turbo, 0125 | 16K | 0.50 | — | 1.50 | 0.0675 |
| 2024-05-13 | GPT-4o, May | 128K | 5.00 | — | 15.00 | 0.675 |
| 2024-08-06 | GPT-4o, August | 128K | 2.50 | — | 10.00 | 0.4125 |
| 2024-10-01 | GPT-4o, cache reads | 128K | 2.50 | 1.25 | 10.00 | 0.4125 |
| 2024-12-17 | o1 | 200K | 15.00 | 7.50 | 60.00 | 2.475 |
| 2025-04-14 | GPT-4.1 | 1,047,576 | 2.00 | 0.50 | 8.00 | 0.33 |
| 2025-04-16 | o3, provisional early rates | 200K | 10.00 | 2.50 | 40.00 | 1.65 |
| 2025-06-10 | o3, price cut | 200K | 2.00 | 0.50 | 8.00 | 0.33 |
| 2025-08-07 | GPT-5 | 400K | 1.25 | 0.125 | 10.00 | 0.35625 |
| 2025-11-13 | GPT-5.1 | 400K | 1.25 | 0.125 | 10.00 | 0.35625 |
| 2025-12-11 | GPT-5.2 | 400K | 1.75 | 0.175 | 14.00 | 0.49875 |
| 2026-02-24 | GPT-5.3-Codex | 400K | 1.75 | 0.175 | 14.00 | 0.49875 |
| 2026-03-05 | GPT-5.4 | 1.05M | 2.50 | 0.25 | 15.00 | 0.5625 |
| 2026-04-24 | GPT-5.5 | 1.05M | 5.00 | 0.50 | 30.00 | 1.125 |
| 2026-07-09 | GPT-5.6 Sol | 1.05M | 5.00 | 0.50 | 30.00 | 1.125 |
| 2026-07-09 | GPT-5.6 Terra | 1.05M | 2.50 | 0.25 | 15.00 | 0.5625 |
| 2026-07-09 | GPT-5.6 Luna | 1.05M | 1.00 | 0.10 | 6.00 | 0.225 |
| 2026-07-30 | GPT-5.6 Terra, cut | 1.05M | 2.00 | 0.20 | 12.00 | 0.45 |
| 2026-07-30 | GPT-5.6 Luna, cut | 1.05M | 0.20 | 0.02 | 1.20 | 0.045 |
| 2026-08-21 | GPT-5.6 Sol, promotion | 1.05M | 4.00 | 0.40 | 20.00 | 0.78 |
| 2026-09-03 | GPT-6 Astra | 1.05M | 10.00 | 1.00 | 50.00 | 1.95 |
| 2026-09-22 | GPT-6 Sol | 1.05M | 2.00 | 0.20 | 10.00 | 0.39 |
| 2026-09-22 | GPT-6 Luna | 1.05M | 0.10 | 0.01 | 0.50 | 0.0195 |
| 2026-09-29 | GPT-6.1 Sol | 1.05M | 2.00 | 0.10 | 10.00 | 0.39 |
| 2026-10-26 | GPT-6.1 Terra | 1.05M | 1.00 | 0.05 | 5.00 | 0.195 |
| 2026-11-17 | GPT-6.2 Sol | 1.05M | 2.00 | 0.10 | 10.00 | 0.39 |
| 2026-11-17 | GPT-6.2 Astra | 1.05M | 8.00 | 0.40 | 40.00 | 1.56 |
| 2026-11-30 reported | GPT-5.6 Sol, restored | 1.05M | 5.00 | 0.50 | 30.00 | 1.125 |
| 2026-12-11 | GPT-6.3 Astra | 1.05M | 8.00 | 0.40 | 40.00 | 1.56 |

**1.3.** Use the availability of the 0125 version on February 1, 2024 rather than inferring a date from its suffix. Separate the May and August 4o snapshots. The early o3 comparison has weaker support than the later tariff. The 80% reduction is consistent with the earlier ordinary and output rates. Treat the initial cache split as provisional. For the August 2026 Sol offer the guaranteed period extended at least through November 21. November 30 is a reported restoration date. The restored amounts do not prove the exact instant or individual charge. A historical settlement needs the effective terms and account evidence.

**1.4.** On this basket the July Terra change reduces the charge by 20% and Luna by 80%. For Sol, 1 − 0.78/1.125 ≈ 30.67% combines a 20% ordinary reduction and a one-third output reduction. GPT-6 Sol then halves the basket again. Rates unchanged between two snapshots do not imply equal task costs. A different input mix changes the weighting.

## 2. Capacity, cache and service

**2.1.** The later 4o output ceiling of 16,384 and the GPT-4.1 ceiling of 32,768 differ from their total context windows. Later examples allow 128,000 output including reasoning. A 500,000-token product default and a 1,050,000-token API context can coexist. Neither gives the number actually used. GPT-4.1 had a large context without the later premium. For GPT-5.4 distinguish the rule applying above 272,000 input across the priced session from the later whole-request calculation. Do not infer the pricing unit from capacity.

**2.2.** Read fractions of ordinary input include 50% for 4o, 25% for 4.1, 10% for GPT-5 and 5% for 6.1 Sol. GPT-5.1's extended caching up to 24 hours had no additional write or storage charge under that offer. GPT-5.6 introduced separate 30-minute writes at 1.25 times ordinary input on July 9, 2026. Eligible 12-hour writes at 2.5 times ordinary followed on October 20. Applying these later prices retroactively would change the terms.

**2.3.** Fast replaced Priority in the July 2026 terminology. The 6.2 Sol and Astra comparisons distinguish Standard, Fast at twice Standard and December Ultrafast at three times Standard. Eligible background completion could instead offer 30% or 40% off for two or eight hours respectively. GPT-6.3 Astra had Standard and Fast at this cut, with no established Ultrafast option. A reported 25% serving speed gain does not change billed quantities by arithmetic alone. Check eligible date, model, speed, processing mode and allowed combinations before applying a factor. No such factors enter the basket.

## 3. Funding changes the accounting question

**3.1.** In the December 30 purchased-credit comparison for eligible Plus, Pro and Business use, take ordinary, read and output credits per million tokens respectively. The same thirty-request basket gives the following.

| Standard profile | Ordinary | Read | Output | Purchased credits |
| --- | ---: | ---: | ---: | ---: |
| 6.2 Sol | 50 | 2.5 | 250 | 9.75 |
| 6.2 or 6.3 Astra | 200 | 10 | 1,000 | 39 |

The calculation uses the quoted credit units, with no separate Codex cache-write charge. It cannot inherit the API write charges. Converting to currency or predicting a balance requires applicable purchase and usage terms.

**3.2.** In July the Terra and Luna reductions also affected eligible paid usage. In August the Sol promotion included eligible purchased credits while included usage stayed level. The October 29 doubling applied to Pro 100 and Pro 500 and to Pro 200 on the lower prior allowance. A Pro 200 account already on the higher allowance kept it. The plan name alone leaves more than one possibility.

**3.3.** The December 11 comparison of about three times the included usage at Standard speed concerns **6.3 Astra versus 6.2 Astra** on eligible seats. Their purchased-credit rates coincide. The fourfold Standard API comparison concerns **6.3 Astra versus 6.2 Sol**. Different comparators and units explain the apparent discrepancy. A shared Chat and Work allowance began rolling out on December 14, with ChatGPT and Codex drawing on the shared balance where activated and an Instant text exception. These dated conditions supply no account-specific rollout date, remaining entitlement, fixed task count or payment.
