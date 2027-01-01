# Which price applies to a reference request?

These are candidate rules for a stipulated text comparison in USD. Use supplied counts. No service request, account lookup or payment is part of the calculation.

1. Choose the price convention.
2. Price one final request.
3. Test missing boundaries and price changes.

## 1. Bind the comparison

**1.1.** `H-PRICE-PROFILE` **FIXED.** Realize [W-PRICE-DATE](../../02-What/06-Reader-results/08-Request-pricing-and-accounting.md#1-attribution-calendar). The analyst chooses fixed C, S or A across the comparison or a period schedule. In period mode attribute by UTC committer day from 5 March 2021 through 30 December 2026 inclusive. Reject dates outside this edition. Record the surface and plan convention separately. Preserve attribution to dates preceding actual availability as retrospective normalization.

| Through the stated end date | Plan convention | Profile |
| --- | --- | --- |
| 21 November 2026 | Plus | Chat C, GPT-6 Sol High. Work S, GPT-6.1 Sol Max |
| 2 December 2026 | Pro at USD 200 | Same surface choices |
| 11 December 2026 | Same Pro | S, GPT-6.2 Sol Max |
| 30 December 2026 | Same Pro | A, GPT-6.3 Astra Max |

Take the first matching row. For an unknown earlier surface keep both possibilities wherever prices differ. Selecting C as the higher rate requires an explicit maximum-price scenario. Keep any shared surface constraint across requests. There is no effort multiplier. Extend a schedule only by a separately identified decision. A service transaction would need its own time and actual terms.

**Check.** The 21–22 November plan boundary does not change the rate for a fixed surface. Work on 2 and 3 December keeps S under different model assumptions. An observation dated 31 December has no automatic period price.

## 2. Establish the charge

**2.1.** `H-CHARGE-VECTOR` **FIXED.** Realize [W-CHARGE-CLASSES](../../02-What/06-Reader-results/08-Request-pricing-and-accounting.md#2-one-request-at-a-time). Require final input I, reads H, 30-minute writes W30, 12-hour writes W12 and total output Y including reasoning once. Require disjoint input classes and set U = I − H − W30 − W12. Validate all six as nonnegative integers excluding Booleans with I at most 922,000 and Y at most 128,000. Include all final framing. Use explicit zero reads and writes for the uncached convention. Recheck after each split. Reject malformed, overlapping or over-capacity inputs. A missing class requires a separate identification test. Paid writes replace ordinary input for those tokens.

**Check.** For 45,000 input with 36,000 reads, ordinary plus writes must equal 9,000. Setting both ordinary and extended writes to 9,000 fails. Charging a write again on top of all input duplicates the base charge.

**2.2.** `H-REQUEST-PRICE` **FIXED.** Realize [W-REQUEST-BAND](../../02-What/06-Reader-results/08-Request-pricing-and-accounting.md#2-one-request-at-a-time) using [H-PRICE-PROFILE](04-Request-prices-and-cache-classes.md#1-bind-the-comparison) and [H-CHARGE-VECTOR](04-Request-prices-and-cache-classes.md#2-establish-the-charge). Select short for I up to and including 272,000, long for larger I including all cache classes. Select the whole row. Rates below are USD per million tokens.

| Profile and band | U | H | W30 | W12 | Y |
| --- | ---: | ---: | ---: | ---: | ---: |
| C short | 2 | 0.20 | 2.50 | 5 | 10 |
| C long | 4 | 0.40 | 5 | 10 | 15 |
| S short | 2 | 0.10 | 2.50 | 5 | 10 |
| S long | 4 | 0.20 | 5 | 10 | 15 |
| A short | 8 | 0.40 | 10 | 20 | 40 |
| A long | 16 | 0.80 | 20 | 40 | 60 |

Compute the sum of count times rate across all five columns and divide by 1,000,000. Use exact decimal or integer scaled arithmetic. Sum requests before any explicitly marked display rounding. Keep rates, band and partition available for inspection. Different tiers, discounts, tools, modalities and session pricing require other terms. Do not extend these examples into entitlements.

**Check.** For 1,000 output at S without cache, 272,000 input cost 0.554 and 272,001 cost 1.103004. Make 100,000 of the latter reads and the charge is 0.723004. Selecting by ordinary input alone would apply the short row incorrectly.

## 3. Decide whether one price follows

**3.1.** `H-PRICE-IDENTIFICATION` **FIXED.** Realize [W-PRICE-IDENTIFICATION](../../02-What/06-Reader-results/08-Request-pricing-and-accounting.md#3-what-can-be-combined). Bind the final request partition, overhead, price assignments and cache classes. Require [H-REQUEST-PRICE](04-Request-prices-and-cache-classes.md#2-establish-the-charge) for each. If information is missing, constrain the possible partitions and class counts by the supplied totals, eligibility rules, repeated terms, profiles and capacities. Compare the minimum and maximum feasible sum or prove equality analytically. With no valid completion reject the assumptions. With more than one price give only declared scenarios or proved bounds. Without proof of a common value withhold the exact result. One invariant total need not identify its allocation.

**Check.** With fixed final ordinary quantities and S pricing, 260,000 input and 40,000 output always stay short and cost 0.92. For 300,000 and 80,000 one request costs 2.40 and two equal requests together 1.40. A 45,000 input with 36,000 reads and 30,000 output costs 0.3216 if the rest is ordinary, 0.3486 if it consists of extended writes. One pooled request is simpler only when its price equivalence has been proved.

**3.2.** `H-REPRICE` **FIXED.** Realize [W-REPRICING](../../02-What/06-Reader-results/08-Request-pricing-and-accounting.md#3-what-can-be-combined). Freeze actual comparison support, quantities, attribution, representation, partitions and classes. Repeat [H-REQUEST-PRICE](04-Request-prices-and-cache-classes.md#2-establish-the-charge) with the alternative row for each affected request. Permit one multiplier only after checking the same rate ratio on every used column and band. To isolate volume changes instead, hold price schedule and measurement convention constant. Report scope, coverage, quantity and rate movements separately. Recompute if a split, class or tokenizer changes.

**Check.** One daily ordinary 45,000/30,000 request from 3 through 29 December 2026 costs 9 × 0.39 + 18 × 1.56 = 31.59 at period prices. Keeping the first subtotal and dividing the second by four gives fixed S of 10.53. C and S have different read rates even when other columns coincide. A scalar change for the mixed basket would hide that distinction.
