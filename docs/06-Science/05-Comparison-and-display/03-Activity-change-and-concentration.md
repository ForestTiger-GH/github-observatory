# Which changes can be compared?

Two measured subtotals may cover different changes. In the 28 days ending December 30, 2026, 3,424 ordinary commits have complete counts for the dated population. Only 3,251 belong to the subset of ID-days with complete evidence for both sides of the line calculation. Mixing these denominators answers neither question.

The comparisons below are derived readings. They leave the source observations unchanged. The examples distinguish an explicit zero from a missing day and show where inference stops.

1. Choose aligned periods and exposure.
2. Compare net movement with gross activity.
3. Compute intensity, composition and concentration.
4. Test ratios, distinct counts and attribution.

## 1. Align the periods

**1.1.** Choose complete reporting dates under the same cutoff, ID rule, channel, grouping, verification threshold and measurement convention. Sum daily event amounts once across disjoint dates. For adjacent 7-, 14- or 28-day comparisons, put the second window immediately after the first. Overlapping trailing windows share days and cannot be added. If a day is missing, show the supported portion and any known bound. Using earlier weekdays as substitutes creates an estimate.

**1.2.** Consider trailing windows ending December 30 with the same final 39 IDs requested throughout. A positive ID contributes once to breadth. Each date with positive commits contributes an active ID-day. The figures count recorded values only. The last column counts fixed ID-days without an amount, before an eligibility adjustment.

| Days | Positive IDs | Active ID-days | Recorded commits | Largest three combined | Unmeasured ID-days |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 7 | 13 | 40 | 1,233 | 1,161 | 12 |
| 14 | 17 | 81 | 2,227 | 2,035 | 26 |
| 28 | 18 | 142 | 3,424 | 2,602 | 64 |
| 364 | 36 | 774 | 18,393 | 9,688 | 8,395 |

The largest three are selected separately for each window. Subtracting 1,161 from 2,035 need not recover the earlier week's top-three amount. The composition can change. Explicitly fixing the three IDs would answer a different comparison.

**1.3.** A proven inactive day ends a streak. An unresolved day can interrupt it or join two runs. For active, active, unknown, active, inactive, active, active the longest run lies between two and four days. Replacing every unknown by inactive gives the lower bound. Replacing each by active gives the upper bound. These bounds are attainable under unconstrained missing days. Separate evidence can narrow them.

**1.4.** For comparable amounts x then y, the absolute change is y − x. Relative growth (y − x)/x requires a meaningful positive baseline. A confirmed zero followed by five gives an increase of five with undefined proportional growth. A gap followed by five does not identify even the direction. The comparison of [three populations](01-Profiles-and-comparable-populations.md#2-three-populations-from-the-same-28-days) separates turnover from activity.

## 2. A difference of stocks and a sum of edits

**2.1.** Subtract comparable endpoints to find net movement in files, repository size, reachable commits, stars, forks, subscribers or language bytes. Gains and losses can cancel. A rewritten graph can change its entire contributing set at a fixed count. A change of classification can move mass with a fixed tree. Neither a net increase nor an unchanged endpoint identifies all intervening arrivals and departures.

**2.2.** On a common eligible population let A be inserted lines, D removed lines and N the corresponding positive number of commits. Gross edited lines are A + D. Net edited lines are A − D. Gross lines per commit are (A + D)/N. The line measure counts changed text under the [selected comparison and decoding rules](../02-Git-measurement/04-Text-segments-and-encoded-bytes.md). A provider's own additions and deletions can have different diff, path, merge and decoding conventions. Using them for a missing side requires evidence of equivalent measurement.

**2.3.** Use December 3–30, the positive discovery set on each date and the non-merge channel. Operations total 70,876 and changed path-days 46,054. Repeated changes to one path can count as several operations. Insertions supply 11,507,677 lines over 1,016 of 1,028 scopes. Deletions supply 8,249,546 over 992 of 1,004 applicable scopes. Neither side alone proves common coverage.

| Insertion status | Removal status | ID-days |
| --- | --- | ---: |
| Complete | Complete | 992 |
| Complete | Inapplicable | 22 |
| Partial | Partial | 12 |
| Partial | Inapplicable | 2 |

**2.4.** Select the 992 complete pairs **before** summing. They include 886 established empty ID-days and 106 further ID-days. On that restricted set A = 11,392,579, D = 8,249,546 and N = 3,251. Gross is 19,642,125 lines, net is 3,143,033 lines and gross per commit is about 6,041.87. This deliberately excludes even a complete insertion on a day without an applicable removal side. It is an exact common-support calculation for that selection. It cannot characterize all 3,424 commits. Neither initial subtotal determines which side dominates on excluded days.

**2.5.** Operations per commit measure average operation count. The number of distinct files per commit needs a different population when daily paths can repeat. Byte volume of full endpoints can be high for a tiny change to a large file. Binary and undecodable work can contribute to file measures without a line equivalent. None of these units measures labor or quality.

## 3. Allocation and concentration

**3.1.** For a nonnegative quantity on a disjoint complete population, divide each contribution by its positive total. Use language bytes from the same observation population for byte shares. With zero total there is no composition. On incomplete data label a distribution over the known mass. A group that overlaps another cannot be used as if both partitioned the same total.

**3.2.** Let pᵢ be an ID's positive share. The sum of squared shares is the Herfindahl–Hirschman index on a zero-to-one scale. Larger shares receive more weight. For k positive IDs its minimum is 1/k and a single contributor gives one. Normalized entropy uses −Σ pᵢ ln(pᵢ) / ln(k) for k greater than one. Equal shares give one. Dropping small contributors or changing the positive count changes the normalization as well as the distribution.

**3.3.** On the dated 28-day population the 18 positive commit counts sum to 3,424 and their squares sum to 2,704,310. The index is 2,704,310 / 3,424² ≈ 0.231. Normalized entropy is about 0.565. The largest three contribute 2,602 / 3,424 ≈ 76.0%. The common 35-ID comparison instead has 14 positives and normalized entropy about 0.598, even though its three largest still contribute 2,602. These are concentration descriptions under a stated selection. They do not rank engineering merit.

**3.4.** Combining groups by summing their squared-share indices loses the common denominator and any overlap information. Compute the pooled shares from disjoint underlying counts. For a fixed number of leaders, separately retain ties, excluded candidates, residual amount and missing coverage. A strict order among equal counts is a presentation choice.

## 4. Inference limits

**4.1.** Clones per view, views per active day, per commit or per thousand edited lines quantify intensity with a positive paired denominator. For the last ratio multiply the views by 1,000 before dividing by edited lines. Prefer a ratio of sums for pooled exposure. Two IDs with 1/1 and 0/99 have pooled rate 1/100 and equal-ID average 1/2. Neither establishes conversion. There is no matching of visitors to cloning events.

**4.2.** Two daily unique counts of three permit a union from three through six if they use compatible identity definitions. Without overlap evidence no exact distinct count follows. A top-list share can instead condition on the mass returned. A share of the full audience needs a compatible total and evidence about the listed population. Overlapping windows cannot supply missing daily identities.

**4.3.** A proposed distinction between human, automated and unidentified work would require independently supported actor classification. Let definite automated, definite human and unknown counts be 2, 5 and 3. On the ten classified or unresolved events the possible automation share is 20% through 50%. Dropping the unknowns and returning 2/7 answers a selected-subset question. The archive lacks these actor labels. A file role or regular time pattern cannot supply them.

**4.4.** A commit touching three documentation files and two source files can contribute five file operations. Five single-file commits can give the same split. An exclusive commit category requires joint membership and a rule for mixed cases. A union counts a mixed commit once. An overlapping assignment can count it in two groups. Select a method only after identifying the [additional evidence needed](04-Questions-beyond-the-archive.md).
