# Can a Git change tell you what it cost?

The same edit could be written by hand or follow many failed requests to a model. Git alone cannot tell which occurred. The proposed comparisons below put a hypothetical API price on specified quantities. All rates and counts are scenario assumptions, with no claim about an account or current prices.

1. Choose a work population and an estimation method.
2. Price a specified request with and without cache reads.
3. Identify the evidence needed for expense, labor and value.

## 1. Which work does the scenario include?

**1.1.** Start with [ordinary commits](../../03-How/08-Analytical-comparisons/05-Git-evidence-and-reference-requests.md#1-establish-the-work-population) by repository and UTC committer day in a verified Git history. Keep merge comparisons separate. Under broad attribution, generated exports and changes to the Observatory's own archive can count. Filtering out a file type may discard human edits too. Keep this analysis outside the evidence archive.

**1.2.** Three questions require different inputs. Compare methods only over the same supported work. The prices below use the fixed S convention of section 2.

| Scenario | What the example assumes | When the answer stops |
| --- | --- | --- |
| [Specified transformation](../../03-How/08-Analytical-comparisons/05-Git-evidence-and-reference-requests.md#2-establish-the-representation) | A precise representation of operations, context, framing, tokenizer and final requests | Equal byte counts need not give equal token counts. Without sufficient input withhold an exact price. |
| [Text size](../../03-How/08-Analytical-comparisons/06-Workload-scenarios-and-revisions.md#1-select-complete-text-pairs) | Matched inserted and removed character counts and positive ordinary commit count, with assumed overhead and flat workload rates | One commit and two measured zero text changes give USD 0.54 at S. Missing removals defeat this calculation. |
| [Event count](../../03-How/08-Analytical-comparisons/06-Workload-scenarios-and-revisions.md#2-price-the-event-sensitivity) | Four requests per qualifying commit, each with 300,000 ordinary input and 80,000 output tokens | USD 9.60 per event at S can be modeled without the text. It cannot supply the missing text estimate. |

**1.3.** A **token** is a unit produced by a particular encoding of the request or response. Changing the context can change the number of tokens even if the edit stays fixed. Where one token spans two joined fields, the proposed [allocation by first byte](../../03-How/08-Analytical-comparisons/05-Git-evidence-and-reference-requests.md#3-reconcile-composition) assigns it once. Purpose and price class remain separate.

## 2. What changes a hypothetical API price?

**2.1.** Select a fixed profile or the [dated convention](../../02-What/06-Reader-results/08-Request-pricing-and-accounting.md#1-attribution-calendar). That retrospective schedule covers 5 March 2021 through 30 December 2026 by UTC committer date. For example, 3–11 December 2026 uses S and 12–30 December uses A. There is no automatic rate on the next day. These are comparison dates, independent of when a service might have been used.

**2.2.** Under [profile S for a short request](../../03-How/08-Analytical-comparisons/04-Request-prices-and-cache-classes.md#2-establish-the-charge), ordinary input, cache reads and output cost USD 2, 0.10 and 10 respectively per million tokens. Take one fully specified request with 45,000 input and 30,000 output tokens, no cache writes and no extra charges.

| Hypothetical S request | Input charge in USD | Output charge in USD | Scenario USD |
| --- | --- | --- | --- |
| All input ordinary | 45,000 × 2 / 1,000,000 | 0.30 | 0.3900 |
| 36,000 reads and 9,000 ordinary | (36,000 × 0.10 + 9,000 × 2) / 1,000,000 | 0.30 | 0.3216 |

**2.3.** At fixed A the corresponding rates are four times as high. Holding every quantity and class fixed gives USD 1.56 and 1.2864. If the [input classes](../../03-How/08-Analytical-comparisons/04-Request-prices-and-cache-classes.md#2-establish-the-charge) include charged writes, count each such token once in its write class. First [check the limits](../../02-What/06-Reader-results/08-Request-pricing-and-accounting.md#2-one-request-at-a-time) on each final request, including framing. More than 922,000 input tokens or 128,000 output tokens puts that request outside this calculation. All input counts toward the 272,000-token short limit. Above it an eligible request uses the long rates throughout.

**2.4.** For another S example, take 272,001 ordinary input and 1,000 output with no cache. The [long rates for this case](../../03-How/08-Analytical-comparisons/04-Request-prices-and-cache-classes.md#2-establish-the-charge) are USD 4 per million ordinary input tokens and USD 15 per million output tokens. One long request costs (272,001 × 4 + 1,000 × 15) / 1,000,000 = USD 1.103004. Split the work into two requests, each with 500 output tokens. Context repeated in each request can change the result.

| Additional ordinary input across the two requests | Final input per request | Bands under S | Hypothetical total in USD |
| --- | --- | --- | --- |
| 0 | 136,000 and 136,001 | Both short | 0.554002 |
| 270,000 | 271,000 and 271,001 | Both short | 1.094002 |
| 272,000 | 272,000 and 272,001 | First short, second long | 1.644504 |

**2.5.** Take profile S with **544,000 ordinary input tokens** across two requests, no cache and 500 output tokens per request. At 272,000 input each, both are short and the price is USD 1.098000. Move just one ordinary input token from the first request to the second. At 271,999 and 272,001 the second request is long. The price becomes USD 1.644502. These are hypothetical quantities. A real split might also change the work or the answers.

Recount the final tokens, including context and framing, before [revising the calculation](../../03-How/08-Analytical-comparisons/06-Workload-scenarios-and-revisions.md#3-reconcile-a-revision).

## 3. What would establish actual expense?

**3.1.** An [expense claim](../../02-What/06-Reader-results/08-Request-pricing-and-accounting.md#4-claims-outside-the-price-comparison) needs separate authority and evidence for the service, usage, contract and charges. Included usage and purchased credits need their own treatment. No archive access here grants account access.

**3.2.** If the aim is [cost per accepted result](../../03-How/08-Analytical-comparisons/07-Expense-evidence-and-accepted-work.md#2-establish-the-numerator-and-successes), include attributable failures, retries and delegated work once. Suppose confirmed costs are USD 1, 2 and 3 for three accepted tasks and USD 6 for a failed one. Total cost divided by three is USD 4 per accepted result. Without any accepted result the ratio is undefined.

**3.3.** A [labor or value claim](../../03-How/08-Analytical-comparisons/07-Expense-evidence-and-accepted-work.md#3-limit-the-interpretation) needs other evidence. Hours require attributed time and treatment of overlap. A productivity comparison needs comparable work and quality. Value needs a benefit, time horizon and alternatives. A precisely priced scenario supplies none of these.
