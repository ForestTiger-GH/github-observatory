# Which comparisons survive missing evidence?

In this design a comparison states its subjects, dates, units and sources before it states a result. **Support** tells you which of the required observations can actually answer the question. These examples show when a smaller comparison is useful and when even its direction remains unknown.

1. Match the two sides of a rate.
2. Test an apparent increase and a run of active days.
3. Identify conclusions that need additional evidence.

## 1. Why a denominator of zero can matter to a group

**1.1.** Suppose three repository-days give the following complete, comparable daily counts. A [pooled rate](../../02-What/06-Reader-results/05-Comparable-periods-and-matched-rates.md#3-shared-support) adds the numerators and denominators on the same supported days, then divides only if the combined denominator is positive.

| Repository-day | Full clones | Views | Individual clones per view |
| --- | --- | --- | --- |
| A | 1 | 1 | 1 |
| B | 0 | 99 | 0 |
| C | 2 | 0 | Undefined |

**1.2.** Across A and B the pooled rate is 1/100. The equally weighted average of their two rates is 0.5. Across all three the [pooled answer](../../03-How/08-Analytical-comparisons/02-Matched-rates-and-concentration.md#2-compute-the-pooled-rate) is **3/100**. C has two measured clones even though its individual rate is undefined. If C's views are missing instead of zero, report 1/100 for A and B only and identify the exclusion. No pairing of people is available to establish conversion.

**1.3.** Apply the [same matching principle to edits](../../03-How/08-Analytical-comparisons/02-Matched-rates-and-concentration.md#1-keep-common-support). In one ordinary Git scope ten lines added and four removed give 14 gross and six net. With two commits that is seven gross lines per commit. If a second scope supplies 90 additions and eight commits but unknown removals, exclude it from both sides of that rate. Keep its known additions separately. Net edited lines alone cannot establish the change in a stock.

## 2. Did activity really increase?

**2.1.** Compare like periods with the [same definition and population rules](../../02-What/06-Reader-results/05-Comparable-periods-and-matched-rates.md#1-comparable-observations). A complete zero followed by five gives a gain of five with no growth percentage. A subtotal of two followed by a complete five can be an increase, a tie or a decline if any nonnegative amount could be missing from the first period. Proof that the earlier total is at most four settles the [direction](../../03-How/08-Analytical-comparisons/01-Period-comparison-and-activity-runs.md#2-establish-the-sign). Changing the evidence for the same past period is a revision.

**2.2.** For a fixed subject, suppose positive activity is proved on Monday, Tuesday and Thursday. Wednesday is open. The longest run **within those four days** is two or four if either Wednesday outcome is possible. There is no three-day outcome. For [related gaps](../../03-How/08-Analytical-comparisons/01-Period-comparison-and-activity-runs.md#3-count-activity-at-its-own-grain), respect any joint limits. An ineligible day cannot bridge two runs.

## 3. What the numbers cannot establish

**3.1.** Three merges and one new request on a day can concern four different requests. A [completion probability](../../03-How/08-Analytical-comparisons/03-Attribution-outcomes-and-timing-evidence.md#2-require-the-right-transitions) needs identified entrants and their outcomes over a defined follow-up period. Neither merges nor a passing test supply [evidence of deployment](../../03-How/08-Analytical-comparisons/03-Attribution-outcomes-and-timing-evidence.md#2-require-the-right-transitions). One failed attempt and a successful retry can belong to one successful run.

**3.2.** Even an exact median per group can mislead. Take three durations of one second and five of nine seconds. For the [nearest-rank median](../../02-What/06-Reader-results/06-Attribution-delays-and-unavailable-answers.md#3-time-and-use) of eight durations, sort and take the fourth. It is nine seconds. Replace two of the five nines with ones. The groups still have medians of one and nine, yet the [pooled median](../../03-How/08-Analytical-comparisons/03-Attribution-outcomes-and-timing-evidence.md#3-distinguish-clocks-and-samples) falls to one. Group sizes and medians cannot recover it.

**3.3.** To ask how old a result is, name the stage. A recent attempt can follow an older successful publication. Establish the [latest success](../../03-How/08-Analytical-comparisons/03-Attribution-outcomes-and-timing-evidence.md#3-distinguish-clocks-and-samples) through the cutoff, or report only the success you can prove. A chart cannot settle this on its own.
