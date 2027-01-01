# Request pricing, funding and cost per accepted result

An extra input token can move a whole request into a different price band. Even exact token totals across several requests can therefore leave their combined price unknown. A comparison in API dollars supplies no evidence of a customer's balance.

These FIXED candidate rules define the optional Standard text comparison through 30 December 2026. They govern a dated numerical convention for [offline estimates](07-Git-work-and-conditional-estimates.md), with no claim of current service availability or rate.

1. Choose a dated or constant price basis.
2. Assign one charge to each token.
3. Identify ambiguous totals and the scope of repricing.
4. Distinguish usage, funding, efficiency and labor.

## 1. Attribution calendar

**1.1.** `W-PRICE-DATE` **Proposed.** For the period scenario, use the following inclusive UTC committer dates in the reference evidence from 5 March 2021 through 30 December 2026. This is retrospective normalization, including dates before availability. Keep surface, model and plan descriptive assumptions separate. Dates outside this edition require another bound comparison. A transaction question would require actual service time and applicable terms.

| Date | Plan assumption | Standard profile |
| --- | --- | --- |
| Through 21 November 2026 | Plus | C for Chat, GPT-6 Sol High. S for Work, GPT-6.1 Sol Max |
| 22 November through 2 December 2026 | Pro at the USD 200 level | The same C and S choices |
| 3 through 11 December 2026 | Same Pro convention | S, GPT-6.2 Sol Max |
| 12 through 30 December 2026 | Same Pro convention | A, GPT-6.3 Astra Max |

For earlier unknown surface, expose both results if they differ. Choose C only for an explicitly maximum-price comparison. For a fixed-price comparison use a named profile for the entire selected interval. No additional reasoning-effort multiplier applies.

**Check.** The same ordinary 45,000 input and 30,000 output cost USD 0.39 on both 21 and 22 November. Switching the assumed model on 12 December changes USD 0.39 to 1.56. The plan change alone cannot justify either repricing or a finding about actual use.

## 2. One request at a time

**2.1.** `W-CHARGE-CLASSES` **Proposed.** Require total input I, cache reads H, writes W30 for 30 minutes and W12 for 12 hours and total output Y including reasoning once. Reads and both kinds of writes are disjoint parts of I. Ordinary input U equals I − H − W30 − W12. All six counts must be nonnegative integers. Reject Booleans, fractions, conflicting allocation or unsupported modes. For this numerical profile require I at most 922,000 and Y at most 128,000 per request. Include final framing. Use explicit zeros for an uncached scenario. A missing write counter does not establish zero.

**Check.** I = 45,000 with 36,000 reads leaves 9,000 input. With 30,000 output at S the total is USD 0.3216 if the remainder is ordinary and USD 0.3486 if all are extended writes in the hypothetical profile. Charging those writes on top of ordinary input would overstate either result.

**2.2.** `W-REQUEST-BAND` **Proposed.** Use short for I up to and including 272,000 and long above that threshold. Apply the entire selected row to the whole request. Each entry is USD per million tokens. Multiply the five counts by their respective rates and divide the sum by 1,000,000. Preserve exact decimal amounts through summation. Show any display rounding separately. Bound the calculation to these stipulated classes. A different tier, discount, tool, modality, dated cache entitlement or session-based band requires separate terms.

| Profile and band | U | H | W30 | W12 | Y |
| --- | ---: | ---: | ---: | ---: | ---: |
| C short | 2 | 0.20 | 2.50 | 5 | 10 |
| C long | 4 | 0.40 | 5 | 10 | 15 |
| S short | 2 | 0.10 | 2.50 | 5 | 10 |
| S long | 4 | 0.20 | 5 | 10 | 15 |
| A short | 8 | 0.40 | 10 | 20 | 40 |
| A long | 16 | 0.80 | 20 | 40 | 60 |

**Check.** At S with 1,000 output and no cache, 272,000 input cost USD 0.554. One extra input raises the charge to USD 1.103004. If 100,000 of the 272,001 input are reads, the band stays long and the charge becomes USD 0.723004.

## 3. What can be combined?

**3.1.** `W-PRICE-IDENTIFICATION` **Proposed.** Require the final request partition, price assignments and charge classes, or a demonstration that every admissible completion yields the same amount. Otherwise withhold the exact answer. Allow stated scenarios or proved bounds. Repeated headers and context are part of the final counts. A [flat workload convention](07-Git-work-and-conditional-estimates.md#3-two-workload-sensitivities) has its own scope.

**Check.** At S with ordinary input only, 300,000 input and 80,000 output cost USD 2.40 in one request or 1.40 in two equal ones. With 260,000 ordinary input and 40,000 output any permitted partition of the same quantities stays short and costs USD 0.92. A missing partition matters only when it can affect the requested conclusion.

**3.2.** `W-REPRICING` **Proposed.** Hold eligible quantities, representation, partitions, cache classes and scope fixed to isolate a tariff effect. Reprice each affected request. Scalar conversion requires the same factor on all used rates in the applicable bands. To compare quantities instead, hold schedule and measurement convention fixed. Identify changes in coverage or attribution independently.

**Check.** For one uncached short 45,000/30,000 request daily from 3 to 29 December 2026 the period charge is USD 31.59. Fixed S gives USD 10.53. Divide only the A subtotal by four to recover the latter. An earlier C comparison with reads fails that shortcut because the C read rate is twice the S rate.

## 4. Claims outside the price comparison

**4.1.** `W-FUNDING` **Proposed.** Distinguish hypothetical API price, metered consumption, purchased credits, included service and incurred expense. For usage require reconciled scope, final charges by class, and separately metered tools and resources. For expense require the actual payer, contract, covered usage, adjustments and charge or settlement evidence. A plan label cannot establish rollout, entitlement or remaining balance. No API charge may be silently applied to included use or credits.

**Check.** A separate credit example at 50 input and 250 output credits per million gives 9.75 credits for 45,000 uncached input and 30,000 output. At 200 and 1,000 it gives 39 credits. Neither is a USD charge. A historical price basket can hold quantity fixed without establishing that any request occurred.

**4.2.** `W-TASK-COST` **Proposed.** Withhold cost per accepted result without matched tasks, resources, quality test, horizon and reconciled usage including failures, retries and delegated calls once. Replace provisional records with their final values. An inclusive parent total cannot be added to its children. Divide all attributable cost by the positive count passing the test. Report failures and missing meters. A result on another benchmark provides no correction factor without a supported transfer.

**Check.** Accepted results cost 1, 2 and 3, a failed task costs 6 in the same unit. Cost per accepted result is 4. Cost per attempted task is 3. Deleting the failure gives 2 per success and understates the requested cost. With no success the ratio is undefined.

**4.3.** `W-EFFORT-LIMIT` **Proposed.** Require attributed active time, treatment of waiting and parallel work and an applicable rate for monetary labor comparisons. Require separate benefit, horizon and alternative assumptions for asset valuation. Keep quality, throughput, duration, consumption and unit-price changes distinct. Use matched evidence for an efficiency claim. Git alone supports none of these conversions.

**Check.** Reducing output tokens by 22% and their unit price by 20% changes an output charge of 1 to 0.624. If input rises from 1 to 1.5 the total rises from 2 to 2.124. This is compatible with a lower output bill and supplies no evidence of shorter working time.
