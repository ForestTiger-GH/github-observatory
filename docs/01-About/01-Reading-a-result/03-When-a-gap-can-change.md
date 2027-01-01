# When can a missing view count change?

In the proposed reading, zero needs evidence. A missing daily entry can become a measurement only under specific conditions. Follow one January example from the original omission to a possible new point on the chart.

1. Find the evidence behind a zero or an empty result.
2. Check both dates before accepting a late value.
3. Keep rolling lists and daily amounts separate.

## 1. Which zero did the reader find?

**1.1.** A **coverage record** says what was measured for a given scope. Here the scope is one repository, UTC day and Traffic family. Views and clones have independent records. Each complete pair gives a total and a unique count. Under the [compact pair rule](../../02-What/04-Evidence-preservation/03-Sparse-amounts-and-empty-channels.md#1-omitted-scalar-values), a complete applicable record with both amounts left out stands for two zeros. A single missing amount in that pair is a defect. If the provider omits the day, there is no count from that omission.

An older explicit record can show the same complete coverage record (the control) plus two amount rows, zero total and zero unique. These are counts. No division is involved. In a [new compact record](../../03-How/04-Evidence-reconciliation/05-Sparse-values-and-empty-channels.md#5-compact-only-after-deciding-the-evidence), keep just the control when the two zeros and all their supporting facts can be recovered exactly. Every other complete pair, including four and zero, keeps both amounts.

**1.2.** Compare these invented **daily total views** queries. The denominator counts the repositories that owe an answer. The [reader checks each selected ID](../../03-How/07-Archive-queries/06-Coverage-counts-and-qualified-results.md#1-construct-the-support) and [recovers compact amounts](../../03-How/04-Evidence-reconciliation/05-Sparse-values-and-empty-channels.md#2-recover-a-scalar) before deciding whether a sum is exact.

| Case | Evidence for that day | Result for total views |
| --- | --- | --- |
| A | ID 11 alone, complete pair stored compactly as two zeros | Exact zero from one of one |
| B | Add ID 12 with an explicit omission or a missing control | Partial subtotal zero from one of two |
| C | As B with a valid explicit exclusion for views on 12 in place of its gap | Exact zero from one of one |
| D | Full scan incomplete, only 11 independently established, no other proof | Partial subtotal zero, one measured, denominator unknown |
| E | Explicitly empty selection | Exact empty sum zero, no repository measured |

**1.3.** A skipped request before repository creation leaves a missing control unless there is separate evidence. It does not turn B into C. Likewise an [empty sum](../../03-How/07-Archive-queries/02-Repository-selection-and-overlapping-groups.md#3-decide-what-selection-proves) in E tells you nothing about a particular repository. The viewers chart asks about one subject. Its line joins only adjacent complete dates. A gap breaks the line and a confirmed zero supplies a point.

## 2. One second changes which day can be repaired

**2.1.** Consider the authorized viewers subject. Start from two directly evidenced omissions for 1 and 2 January 2027, each with a source time on 3 January. Both precede the new reply. Neither has a views pair. Both dates have seven clones and two unique clones. On 15 January a normal run targets **14 January**. It still needs views for the target. An earlier gap alone does not trigger a request.

**2.2.** Suppose the grant, creation date, repository identity and name checks all pass, including the closing check. A verified response contains only four views and three unique views for **1 January**. It explicitly leaves the 14th without an entry. Assume that this new target omission can be admitted. Check the [two limits on earlier dates](../../03-How/02-Source-acquisition/04-Daily-traffic-and-late-bucket-selection.md#3-qualify-earlier-views). Take the 13 days immediately before the target that are also among the 14 closed days immediately preceding the UTC receipt date.

| UTC receipt in January 2027 | Earlier dates passing both time tests | Candidate for that reply |
| --- | --- | --- |
| 15th at 23:59:59 | 1–13 January | Fill 1 January with four and three, keep the gap on 2 January |
| 16th at 00:00:00 | 2–13 January | Leave both gaps. The reply never gave a pair for 2 January |

**2.3.** In both cases the 14th remains an omission with the new receipt time. The eligible fill uses that same time and the original calendar label. Keep every clone count. A previous [confirmed views pair](../../02-What/03-Measured-quantities/03-Daily-traffic-and-late-views.md#2-first-admission-and-missing-evidence), even zero and zero, stays in place. A failed earlier request cannot provide the required direct omission. A failed shared identity check or an inadmissible new target prevents the dependent fill.

**2.4.** Check [the decoded proposal against the response](../../03-How/04-Evidence-reconciliation/02-Provider-state-and-audience-repeats.md#3-bind-a-correction-to-its-source). Moving the amounts to 2 January, dropping them to compact zeros or losing the target evidence invalidates it. Repeating the same qualified reply on the same initial archive gives the same proposal. On the amended archive the earlier pair is already complete. Only the [established result in the reading edition](../../03-How/09-Dashboard-delivery/06-Daily-viewers-and-late-corrections.md#3-revisit-a-corrected-day) can change the 1 January point from a gap to three. A new picture still needs a separate release.

## 3. What an empty list leaves open

**3.1.** Rolling lists give popular destinations or referring origins over a source window. A posting date alone cannot establish its endpoints. Two overlapping selections can include the same activity. If a count moves from 20 to 22, even a one-day shift could add two and lose none or add nine and lose seven. Neither subtraction establishes a daily count. Do not combine origins and destinations to infer a journey.

**3.2.** A [complete empty list](../../02-What/03-Measured-quantities/04-Popular-paths-and-referrer-lists.md#3-what-an-item-lookup-can-prove) confirms an empty returned selection. An empty partial list leaves that selection unsettled. Neither gives a number for an absent item. A [measured item without a rank](../../03-How/07-Archive-queries/05-Statistical-operations-and-item-lookups.md#3-read-the-rolling-source) can supply a qualified amount without telling you its place in the source list.

**3.3.** Private navigation stays suppressed. Even a formerly public path needs [current permission, identity and visibility](../../03-How/01-Run-control/02-Authority-and-workspace-isolation.md#4-exposure-after-combination) for new distribution. If the check fails, withhold that detail. This says nothing by itself about the original observation or permission to remove it.
