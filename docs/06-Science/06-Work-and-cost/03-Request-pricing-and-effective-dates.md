# Why the same token total can have two prices

At the Standard Sol text rates used here, 300,000 ordinary input and 80,000 output tokens cost USD 2.40 in one request. Two equal requests cost USD 1.40 together. Crossing a threshold changes the price of every token in the request.

This is the Observatory's recorded comparison convention through December 30, 2026. Its choice of model by Git date is a scenario. Actual pricing requires the effective service terms and metering for each charge. The examples below exclude tools, other modalities, subscriptions and taxes.

1. Select the comparison profile by date.
2. Price the complete request including cache treatment.
3. Identify which missing quantities matter.
4. Isolate a tariff change from a change of work.

## 1. The date of the model assumption

**1.1.** Apply these inclusive dates to the [UTC committer day](../01-Observation/03-Closed-days-and-evidence-clocks.md#3-place-each-timestamp-next-to-its-claim) for retrospective comparison. The first two periods use the maximum agreed non-Astra references for two interaction surfaces. The dated selections from December 3 take precedence over a generic plan rule.

| Attribution dates in the comparison | Plan convention | Reference profile |
| --- | --- | --- |
| Covered history through November 21, 2026 | Plus | C for Chat, S for Work |
| November 22–December 2 | Pro at the USD 200 level | C for Chat, S for Work |
| December 3–11 | Same Pro convention | S, GPT-6.2 Sol Max |
| From December 12 until changed | Same Pro convention | A, GPT-6.3 Astra Max |

C denotes GPT-6 Sol High. Earlier S denotes GPT-6.1 Sol Max. Both S versions share the rate vector below. Before December 3 the higher C read rate can represent the maximum-price scenario for an unknown surface. Without reads the prices coincide. There is no basis in Git for a particular Chat and Work split.

**1.2.** Model availability, account rollout, service time, Git event and attribution date differ. GPT-6 Sol and GPT-6.1 Sol entered the API chronology on September 22 and 29. Of the 2026 recorded commits, 4,755 predate the first and 5,221 the second. There are also 348 earlier-year commits. Applying these rates to the entire period is retrospective normalization. The December 11 API date for GPT-6.3 Astra likewise does not change the December 12 attribution boundary.

## 2. Count each token once

**2.1.** For one supported text request let I be all input, H cache reads, W30 and W12 the disjoint writes at 30 minutes and 12 hours, and Y total output including reasoning once. Ordinary input U = I − H − W30 − W12. All six counts must be nonnegative integers. Reads are already inside I. A paid write replaces the ordinary charge on that portion. Confirm that the write mode, date, service and model allow the assignment.

**2.2.** Select short for I ≤ 272,000, long for I > 272,000, using input **including** hits and writes. The worksheet bounds are 922,000 input and 128,000 output, within a 1,050,000 context. They are numerical limits for this comparison. An earlier model or particular product surface may impose a different limit. A context capacity alone cannot establish an input ceiling or premium.

| Profile and band | Ordinary | Read | Write 30 min | Write 12 h | Output |
| --- | ---: | ---: | ---: | ---: | ---: |
| C short | 2 | 0.20 | 2.50 | 5 | 10 |
| C long | 4 | 0.40 | 5 | 10 | 15 |
| S short | 2 | 0.10 | 2.50 | 5 | 10 |
| S long | 4 | 0.20 | 5 | 10 | 15 |
| A short | 8 | 0.40 | 10 | 20 | 40 |
| A long | 16 | 0.80 | 20 | 40 | 60 |

**2.3.** Rates are USD per million text tokens. Multiply the five entries in the selected row by U, H, W30, W12 and Y respectively, sum and divide by 1,000,000. Use exact decimal rates. Sum requests before rounding. Long prices double the four input prices and multiply output price by 1.5 across the entire request. Max describes reasoning effort. It may affect Y. No further effort multiplier enters this calculation.

**2.4.** For a worksheet with one validated request per row and explicitly zero reads and writes, set f to 1 before December 12, 2026 and 4 from that date under the covered convention. The result is f × (2I + 10Y) / 1,000,000 if short or f × (4I + 15Y) / 1,000,000 if long. Reject missing, fractional, Boolean, negative, oversized or out-of-period inputs before evaluation. A spreadsheet's numeric cell count and positive date test alone cannot establish eligibility.

## 3. Missing boundaries and missing charge classes

**3.1.** These S examples hold the rate vector fixed.

| Input I | Output Y | Cache per request | USD |
| ---: | ---: | --- | ---: |
| 272,000 | 1,000 | None | 0.554 |
| 272,001 | 1,000 | None | 1.103004 |
| 272,001 | 1,000 | 100,000 reads | 0.723004 |
| 45,000 | 30,000 | None | 0.390 |
| 45,000 | 30,000 | 36,000 reads | 0.3216 |
| 45,000 | 30,000 | All short writes | 0.4125 |
| 45,000 | 30,000 | All extended writes | 0.525 |

With 36,000 reads fixed, the other 9,000 input tokens could cost USD 0.018 ordinary or USD 0.045 as eligible extended writes. Total charges would be 0.3216 or 0.3486. Even a record with input, output and reads need not distinguish them. Absence of a separate write field does not prove zero writes. With no cache evidence, the ordinary-only case is neither a universal minimum nor a universal maximum.

**3.2.** With fixed rates and charge classes, request boundaries can be omitted from the arithmetic only if every feasible partition produces the same price. For 260,000 ordinary input and 40,000 output, any admissible split remains short, yielding USD 0.92 in total. For 280,000 and 40,000, one request yields USD 1.72 and two equal requests USD 0.96. Repeated headers can also change the quantities themselves. Adding one input token to a 272,000 and 30,000 request changes USD 0.844 to 1.538004. Two requests of 136,001 and 15,000 each cost 0.844004 together.

**3.3.** For a more restrictive example suppose exactly two requests together carry 300,000 ordinary input and 80,000 output, with positive integer input to each and output allowed to be zero. Both are short for first input from 28,000 through 272,000 inclusive, giving 244,001 split points at USD 1.40. The other 55,998 splits each have one long request. Its output allocation matters. The greatest worksheet charge is USD 2.399998 when one input token alone goes to the short request. These are bounds under the specified partition rule. They say nothing about how many requests actually ran.

## 4. One price index or two different questions?

**4.1.** Use period prices for reference cost at each date. For a like-price comparison, reprice the **same request vectors** at one fixed schedule. The [five-component example](02-Reference-representation-and-token-counts.md#4-a-reference-request-with-explicit-inputs) costs USD 0.39 on November 21, November 22, December 2, December 3 and December 11 with no cache. On December 12 it costs USD 1.56. Only the price has changed.

**4.2.** One identical request each day from December 3 through 29 inclusive gives 9 × 0.39 + 18 × 1.56 = USD 31.59 at period prices versus 27 × 0.39 = USD 10.53 at fixed S. For this December S/A pairing, every corresponding Standard text price is four times as high in A. Keep the S subtotal and divide only the A subtotal by four to recover the fixed S result.

**4.3.** This shortcut fails for a comparison to C with reads, for other service tiers or if request shapes or tokenization change. For 36,000 reads inside 45,000 input and 30,000 output, C gives USD 0.3252 and S gives 0.3216. Halving the read rate saves about 1.11% of this example. Fixed prices control the tariff alone. A credible work comparison still requires the same evidence selection, [reference procedure](02-Reference-representation-and-token-counts.md) and coverage.
