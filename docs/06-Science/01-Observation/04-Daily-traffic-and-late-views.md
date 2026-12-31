# When can a past day's views change?

A missing point for 1 January can become 3 unique viewers after a response on 15 January, even if the same response supplies no count for 14 January. A recorded zero for 1 January stays zero. A response one second later, across the next UTC midnight, can be too late to fill the gap.

This is a worked application of the normal Traffic rules in the 31 December 2026 edition. The January dates are hypothetical. Saved changes from December illustrate the exception inside its window. They cannot establish its outer boundary by themselves.

1. Read a daily pair and test what can be added.
2. Tell a missing bucket from zero, failure and a preserved answer.
3. Derive the exact cutoff for an older views correction.
4. Predict the January outcome, including a misleading validation success.
5. Explain a changed past from the two evidence editions.

## 1. The unit is a repository, family and UTC day

**1.1.** A daily result consists of a count and the provider's distinct count within that bucket. Read the two amounts together for one [stable ID](01-Owner-discovery-and-membership.md) and exact [UTC day](03-Closed-days-and-evidence-clocks.md). Each family has an independent coverage record.

| Control | Count | Distinct count | Limit |
| --- | --- | --- | --- |
| `coverage.traffic_views` | `views` | `unique_views` | A page view need not be a new visitor. |
| `coverage.traffic_clones` | `clones` | `unique_clones` | A full clone differs from a fetch. No installation or active use is established. |

**1.2.** Counts can be added once across disjoint, comparable measured event scopes. Distinct counts require the identities behind them to compute an exact union, or separate evidence of that union. If one ID has three distinct viewers on each of two days, the same three could return or all three could change. Under a consistent common definition of identity, the union ranges from three to six. Six viewer-days is exact for those two complete buckets. It answers a different question. Across repositories even a viewer on the same day can be counted several times.

**1.3.** More generally, the largest measured distinct count is a conditional lower bound on the union and the sum an upper bound over the measured buckets. An unmeasured bucket defeats that upper bound for the whole period. The reader rejects a unique query spanning several repositories or dates. No identity ledger, person count, productive use or expenditure follows from the reported totals.

## 2. First admission and the meaning of absence

**2.1.** Normal acquisition uses a fixed target D. For a participating repository, a known UTC creation date later than D prevents the daily request. A repository can therefore count in discovery without a daily control. Only unresolved target families are requested. The collector checks repository ID and qualified name before the group of requests and again after usable replies. A failed second check blocks their admission. With identity intact, one failed endpoint can leave the other usable. A later list failure can coexist with two complete daily pairs.

**2.2.** Select the exact day from the requested family in a returned array. Parse timestamps with a zone and convert them to UTC. The matching bucket must occur once, at midnight UTC. A local 01:00 at UTC+01 can represent that midnight. Require integer counts with 0 ≤ distinct ≤ total. A Boolean, string, negative value or a pair such as 2 and 3 fails. The window total cannot supply a missing day.

A duplicate or malformed pair on another unambiguously dated day need not invalidate the selected pair. An unparseable timestamp may itself conceal another match, so it can invalidate selection. Rejecting the entire response for every unrelated count error would sacrifice identifiable good days. Using the first matching entry without checking the rest would conceal duplicates.

**2.3.** After validation, interpret the logical pair, including its common status and clock.

| Situation | Daily reading | Consequence of another normal attempt |
| --- | --- | --- |
| Complete 4 and 3 | Four views and three distinct viewers, or the analogous clone counts | The complete pair is protected. |
| Complete control with both amount rows omitted in compact storage | Measured 0 and 0 | A later positive pair cannot overwrite this zero. |
| Only one quantity or incompatible clocks | Invalid representation | No inferred companion or accepted pair |
| Valid reply with no target bucket | No measurement for that day | The explicit views omission can become evidence of later eligibility. |
| Failed request, denial or failed identity check | No new admitted pair | A prior control can survive the failure. |
| No control | No daily fact from this route | A missed observation cannot be converted into a source omission. |

**2.4.** A retry can complete an unresolved family while D is still the target. For views a verified missing bucket records `not_observed` with reason `bucket_omitted` and that receipt clock. A fresh explicit omission can thus update the clock. The general failure path, also used for a target omission for clones, preserves an existing control. An old reason may survive a new attempt. A stored status is evidence of the retained observation, insufficient for an attempt history.

## 3. The narrow exception for an older day

**3.1.** Let d be an older day, A the recorded source instant for a new views reply and a its UTC calendar date. The normal candidate dates run from D minus 13 days through D. An older day must satisfy both the startup and receipt limits.

- It is in that candidate interval, earlier than D and on or after the known creation date when available.
- The dates obey d < D < a and a − d ≤ 14 calendar days.
- Its prior `coverage.traffic_views` is exactly `not_observed` with `bucket_omitted`, a `source_observation` clock and an instant strictly before A.
- The same verified response contains a valid pair for d. The repository and response checks for D succeed. The new target views control carries A and either a complete result or an explicit omission.

**3.2.** Together these conditions put the earliest candidate at the later of D minus 13 days, a minus 14 days and any known creation date. The last possible older day is D minus one day. With ordinary next-day receipt, 13 older dates are possible before other exclusions. Every additional midnight removes one opportunity until none remain. This is calendar arithmetic. An interval measured from the old observation's timestamp in hours would answer a different question.

**3.3.** The opportunity depends on an actual new views reply. A complete target views control suppresses that request even if target clones are still missing. A generic older error, a migration proxy, an absent day, an equal clock, an omitted older bucket or a previously confirmed pair each prevents the fill. The admitted pair keeps d and its old repository label across a rename. Its acquisition changes to A. This exception leaves older clones, paths and referrers unchanged. Git history can recover no audience bucket. Recovery from preserved audience observations needs its own surviving evidence.

## 4. A one-second difference and a second eligible day

**4.1.** Take January 2027, ID 11, created by day 1. Both days 1 and 2 have explicit views omissions recorded at 00:31 UTC on day 3. Each has a settled clone pair 7 and 2. D is 14 January. The views request is needed, the identity checks agree and the reply contains 4 views and 3 unique viewers for day 1 only. Day 14 again has no views bucket. Compare these cases independently.

| Change to the case | Day 1 unique viewers | Why |
| --- | --- | --- |
| Receipt 15 Jan at 23:59:59 UTC | 3 | Age 14. The new day 14 omission supplies the shared clock. |
| Receipt 16 Jan at 00:00:00 UTC | Gap | Age 15. Day 2 is still young enough but has no returned pair. |
| Prior day 1 pair 0 and 0 | 0 | The original measurement wins. |
| No day 1 control | Gap | The prior omission is unproved. |
| Day 14 views already complete | Gap | The normal route has no new views request. |
| Final repository check finds ID 12 | Gap | Admission cannot use a different identity. |
| Only day 2 has the returned pair | Gap | Day 2 can gain 3. Day 1 cannot. |

**4.2.** Both older clone pairs remain 7 and 2 even if the reply for clones offers 99 and 4. If the accepted edition is the one displayed for ID 11, the daily viewer point uses 3, 0 or a gap as shown. A repeat with identical clocks and inputs leaves an already completed pair intact. A later response may still change an unresolved target. If acknowledgment of publication is lost, the local result alone cannot tell which edition the reader has.

**4.3.** A check comparing old and proposed records can reject a changed clone, a relabeled historical day, an unmatched clock or a missing new target control. Yet if both days were eligible, moving 4 and 3 to day 2 could pass that scope check. So could changing the pair to a compact zero at day 1. In the first error the sum over measured days still equals four. In the second the control still looks complete. These are constructed changes after selection. They demonstrate the need to compare the exact ID, family, date and quantities while the source evidence is available. Matching timestamps alone cannot reproduce a discarded response.

## 5. Changes in a published series

**5.1.** A refresh of every returned bucket tracks later provider revisions but can rewrite even a measured zero. A first-admission series instead stabilizes accepted history, at the price of retaining a potentially provisional value. Revising all historical values would require a different correction rule, evidence of which values were superseded and a way to interpret earlier reports.

**5.2.** On 23 September 2026 an earlier collection reported success for all 26 repositories. At the first examined edition only 12 had pairs for that day, totaling 47 views and 6 clones. The next update supplied all 26, with 523 views and 165 clones. Under that policy both daily families replaced returned closed dates. A previously retained date absent from the reply could survive. In this example the earlier pairs kept their amounts. This is additional coverage of the same date under an earlier refresh policy. The difference measures neither next-day growth nor the current exception for views.

**5.3.** In 26 normal publications targeting 5–30 December, 252 older explicit omissions became complete views pairs. Of these, 212 were zeros and 40 were positive. In 27 cases the target itself was still omitted. The largest observed age was seven days. The matching older clone keys remained omitted. For one displayed repository, 9 and 14 December later acquired pairs 6 and 1, and 23 and 4, both on 16 December. The viewer line uses 1 and 4. The line cannot tell when either point first became known.

**5.4.** A historical sequence beginning 22 days before startup once suggested a longer response horizon. Its 14 consecutive admitted dates ended nine days before startup, since 22 − 9 + 1 = 14. A shifted interval, filtering or the source's earlier behavior could explain this. An accumulated series can also contain many successive responses. Neither the oldest retained row nor the length of a sample array changes the local eligibility rule.

**5.5.** An intermediate policy also compared timestamps. It kept the same complete pair and protected a strictly newer previous pair, but allowed different amounts with an equal incoming timestamp. With 0/0 stored and 4/3 received at the same time, this policy and first admission disagree. A revision of the eligibility rule by itself changes no archived amount. The relevant evidence is a later admitted difference for the same key.

See [rolling paths and referrers](05-Rolling-paths-and-referrers.md) for a different use of the recent window.
