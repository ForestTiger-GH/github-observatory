# Which prices and quantities can be reproduced?

**Author evidence for [RSL-016](../coverage/RSL-016_Reference-valuation-and-cost.md).** Use H, source keys and prior versions in [SRC-001](../coverage/SRC-001_Research-lineage.md). The public fact check is [EVD-018](EVD-018_Public-price-and-efficiency-evidence.md). These are read-only comparisons and isolated decimal arithmetic. No model execution, new collection, usage disclosures, invoice, valuation of a person or product change. All dollar figures below describe artificial transformations.

## A. Supply of evidence

Read all 581 calendar partitions at H. For each physical history control, sum the two commit channels separately, check their sum against that control and select positive ordinary channels. On these channels require complete operation controls. For each character side sum contributions through the expanded reader and compare with `analytics._evaluate` without filters. A missing result may have a zero row sum. Keep its status. Cross-check through a second pass over physical CSVs keyed by partition date and repository ID. Use the untyped inserted and removed flow controls and sum the corresponding physical character contributions. The latter pass bypasses the Observatory decoder. Compare status counts, sums and the jointly complete subset. Both passes share the source and my interpretation of its control roles.

There are 18,741 recorded commits on 384 positive dates, including 18,647 ordinary and 94 integration events. Positive channels occur on 858 and 52 ID-days respectively. The populations can overlap. Count each event once within its graph and repository. This census of recorded events makes no claim to complete historical membership or cross-repository deduplication.

| Inserted status | Removed status | Ordinary ID-days |
| --- | --- | ---: |
| complete | complete | 725 |
| complete | not applicable | 117 |
| not applicable | complete | 1 |
| not applicable | not applicable | 1 |
| partial | partial | 12 |
| partial | not applicable | 2 |

The strict two-complete-side probe covers 18,247 ordinary commits, 2,461,472,606 inserted and 1,022,137,595 removed code points. Including all reported contributions gives 2,526,968,183 and 1,022,138,703. The differences combine scope exclusion and partial measurement. They are **not** estimates of missing text. This selective mask excludes even legitimate creations and deletions. An operation-aware procedure can include such cases only after proving which sides are required. No partial result became a measured zero.

Among the reported amounts, the unknown role supplies 1,636,463,273 inserted and 746,962,456 removed characters. CSV/TSV supplies 408,476,196 and 164,344,022. Collected-data role supplies 58,875,914 and 47,753,509, all in CSV here. These are intersecting axes. Removing CSV/TSV would remove substantially more than the collected-data classification. Neither class establishes authorship.

| UTC attribution slice | All recorded commits | Strict ID-days | Their ordinary commits |
| --- | ---: | ---: | ---: |
| Before 2026 | 348 | 79 | 326 |
| 2026 through 21 Nov | 13,775 | 494 | 13,486 |
| 22 Nov–2 Dec | 1,194 | 46 | 1,184 |
| 3–11 Dec | 1,005 | 37 | 992 |
| 12–30 Dec | 2,419 | 69 | 2,259 |

Even within 2026, 4,755 recorded commits precede 22 September, 5,221 precede 29 September. Applying later models to early work is retrospective normalization. The attribution calendar does not establish a provider call date.

## B. Competing proxies, held to the same evidence

STRESS 99–168 and 305–343. Four hypothetical requests of 300,000 ordinary input and 80,000 output per attributed commit at long Sol 4/15 per million give 1,520,000 tokens and USD 9.60 per event. Recalculated N = 0, 1, 48, 363, 424, 835, 1,000. The three historical example subcounts give 460.80 + 3,484.80 + 4,070.40 = 8,016 and 1,269,200,000 tokens for 835 events. An observed count of zero in this proxy says nothing about work without a commit.

STRESS 169–259. For added A and removed D eligible text token equivalents, attributed count N, the stipulated input and output are 20A + 5D + 60,000N and 8A + 20,000N. Expanded at flat long prices and reduced to (200A + 20D + 540,000N) / 1,000,000 USD. Both calculations agree on all 80 products of A in {0, 1, 3500, 100000, 460721}, D in {0, 1, 3000, 100000}, N in {0, 1, 2, 835}. This tests algebra only. With N = 1 and D = 0 the proxies coincide at A = 45,300. Neither dominates. More drafts can break either ceiling without changing a single Git byte.

For the three source-reported examples (10,283, 11,488 and 11,366 added lines), use the original module counts 622,864, 906,452 and 921,441 characters, D = 0, N = 1 each. Dividing by two gives 311,432, 453,226 and 460,720.5 equivalents. The last source rounds to 460,721 and omits 64 additional Markdown lines from its module scope. Keeping rational equivalents until the end gives USD 62.8264, 91.1852 and 92.6841. No monitored source was consulted to remeasure these historical claims.

**Sensitivity experiment.** On the same 725 ID-days only, include every represented role as if eligible and every ordinary commit as if attributed. This deliberately extreme inclusion ignores provenance. Using half the reported character counts as equivalents gives a higher flat-Sol subtotal than the commit proxy in 176 ID-days, equal in none and lower in 549. Across this mask the corresponding ratio of sums is 266222.01655 / 175171.20. Multiplying both sides of each per-day comparison by the same positive schedule factor preserves its ordering. Changing from half to quarter equivalents at period prices leaves only about 51.36% of the former aggregate, since count overhead remains. Verify by summing (100 × inserted + 10 × removed + 540000 × ordinary) × daily factor and repeating with 50 and 5 for the text weights. Factors 1 through 11 December and 4 thereafter are applied inside the sum. This is a counterexample to interchangeability. It cannot support an expenditure, earned value or effort estimate.

## C. Pricing invariants and domain

Parsed the six RATE rows as decimals and priced a disjoint vector of ordinary input, read, 30-minute write, 12-hour write and total output. Recomputed using base input 2 for C and S, 8 for A, respective read shares 10%, 5%, 5%, write ratios 1.25 and 2.5, output 10, 10, 40. Multiply every input rate by 2 and output by 1.5 only at total input above 272,000. Divide once by a million. See EVD-018 for applicability.

- Crossed three profiles, inputs {0, 1, 45000, 272000, 272001, 400000, 922000, 922001}, outputs {0, 1, 30000, 128000, 128001}, and each read/write quantity independently in {0, 1, 12000, 136000, 272000}. Under the RATE worksheet bounds 922000/128000 and nonnegative residual input, 4,512 of 15,000 vectors admitted and matched, 10,488 rejected. All 1,504 admissible A cases equal four times S. Six separate invalid cases rejected fractional, Boolean, missing or negative counts. These are arithmetic domain checks, not provider acceptance tests.
- A re-expression of the no-cache spreadsheet formula agreed on 364 UTC dates in 2026 through 30 December × five inputs {0,1,272000,272001,922000} × three outputs {0,1,128000}. The 5,460 comparisons assume valid integer counts and covered dates. A positive numeric date outside coverage or 1.5 tokens can pass the expression alone. No spreadsheet engine ran.
- Recomputed all 34 PRICE baskets as thirty requests of 1,500 in and 1,000 out and by the closed form 0.045 times input rate + 0.030 times output rate. Every amount matches. No single early-model request needs to admit the full 75,000-token basket.
- The VALUE example allocates P 28,000 out, R 8,000 in, C 32,000 in, S 2,000 out and O 5,000 in. At illustrative 4/20 the five charges are 0.560, 0.032, 0.128, 0.040 and 0.020 USD. RATE short Sol halves these to 0.390 total. Short Astra quadruples that to 1.560. The displayed component percentages to two decimals sum to 99.99. Keep unrounded allocation until final display.
- One such no-cache request each day from 3 to 29 December inclusive gives 9 × 0.39 + 18 × 1.56 = 31.59 at period prices and 27 × 0.39 = 10.53 at fixed Sol. This illustration ends one day before the last H partition. The original worksheet's narrower date range was superseded.

| Total input, output | Cache treatment | C USD | S USD | A USD |
| --- | --- | ---: | ---: | ---: |
| 272000, 1000 | None | 0.554 | 0.554 | 2.216 |
| 272001, 1000 | None | 1.103004 | 1.103004 | 4.412016 |
| 272001, 1000 | 100000 reads | 0.743004 | 0.723004 | 2.892016 |
| 45000, 30000 | 36000 reads | 0.3252 | 0.3216 | 1.2864 |
| 45000, 30000 | 45000 short writes | 0.4125 | 0.4125 | 1.65 |
| 45000, 30000 | 45000 extended writes | 0.525 | 0.525 | 2.10 |
| 45000, 30000 | 20000 reads, 10000 short and 5000 extended writes | 0.374 | 0.372 | 1.488 |
| 300000, 80000 | None | 2.40 | 2.40 | 9.60 |
| Twice 150000, 40000 | None | 1.40 | 1.40 | 5.60 |

Mixing both write lifetimes here checks the vector identity, without claiming their joint availability on a real request. Holding day's totals constant can leave the price unchanged below threshold (260000, 40000 as one or two gives 0.92 Sol) or change it (280000, 40000 gives 1.72 or 0.96). A missing request boundary, unsupported cache mode or uncertain write breakdown precludes a unique bill from these totals.

## D. Missing evidence even with exact characters

For an isolated deterministic counter with one token for each greedy pair of consecutive lower-case a characters and one per other code point, two adjacent a characters count as one together and two separately. Four a characters and LF versus alternating a and b twice and LF give the same character and line counts but three versus five tokens. Tested all internal cuts of four strings of lengths 2, 4, 7 and 90. Repeated headers and a different partition can change the total again. This is an existence counterexample to reconstruction from aggregates and to unqualified addition across field boundaries. It estimates no deployed tokenizer. Reopen on versioned reference inputs, tokenizer, provenance, scope or a new price rule.
