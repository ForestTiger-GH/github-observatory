# Which repositories does a figure describe?

A total of 3,424 commits can be exact for the population visible on each day and partial for a fixed set of 39 repositories. Restricting the same records to members visible throughout gives 3,382. The discrepancy is reproducible from the population rule alone.

The examples use the Observatory's 31 December 2026 interpretation of evidence through December 30. A profile is a set of questions over one bound edition. Its fields can have different dates and levels of support.

1. Assemble a dated profile.
2. Select a population for the comparison.
3. Combine sectors, projects and other cohorts.
4. Distinguish a changed mapping from changed activity.

## 1. A profile can combine different clocks

**1.1.** Resolve one stable decimal repository ID. Attach the latest description for a present-day lookup or the applicable [dated description](../01-Observation/02-Provider-state-and-description.md) for a historical one. Keep the date, source and coverage of each measurement. A name can change and a project can outlive a name. Absence from a later scan neither removes earlier evidence nor establishes when access ended.

**1.2.** Consider four results for one repository in the November 2026 profile example. They can all be valid simultaneously.

| Profile question | Selection | Reading |
| --- | --- | --- |
| How many files were in the selected tree? | Reconstructed stock confirmed for November 30 | 1,485 files at that state |
| How much Python text was added? | November 1–30 inclusive, non-merge inserted lines, read-time language Python | 8,247 lines across 30 of 30 reporting dates |
| How many unique viewers did the provider report? | Daily views for November 30 | 3 on that date |
| How many popular paths were returned? | One complete rolling selection associated with November 30 | 10 items in the selection |

The file count is a stock and the lines are a flow. Their ratio would mix all files at one state with selected edits during a month. The three viewers cannot be distributed among ten paths from these observations. Replacing the November description by the latest one changes the label context alone.

**1.3.** To reproduce the profile, keep the archive edition, resolved ID, requested and selected dates, metric and units, evidence source, eligibility and reduction rules, channel and filters, measurement and grouping editions, freshness requirement and actual coverage. The acquisition clock, state anchor, verification clock and displayed date answer different questions. A prepared table saves repeated work if those dependencies and invalidation survive. A detached table can silently continue to show an earlier correction or assignment.

## 2. Three populations from the same 28 days

**2.1.** Use December 3–30 inclusive. For each date take the set of positive IDs in its complete discovery. Alternatively take the union or intersection of all 28 sets and request those IDs explicitly on every date. Count one scope per ID, date and Git channel. Combine root and ordinary commits with merge commits once each.

| Selection | Expected ID-days | Channel scopes supplying amounts | Recorded commits | IDs with positive activity | Active ID-days |
| --- | ---: | ---: | ---: | ---: | ---: |
| Each date's own set | 1,028 | 2,056 of 2,056 | 3,424 exact | 18 | 142 |
| Fixed union of 39 | 1,092 | 2,056 of 2,184 | 3,424 subtotal | 18 observed | 142 observed |
| Fixed intersection of 35 | 980 | 1,960 of 1,960 | 3,382 exact | 14 | 135 |

**2.2.** The union equals the December 30 set in this sample. Its extra 64 ID-days precede recorded creation and add 128 expected channel scopes. The unqualified fixed query has no amount for them. An eligibility rule excluding pre-creation dates would change the question. It would also require care with earlier imported events. The intersection omits 48 ID-days from the dated population and removes 42 commits on seven active ID-days. It isolates continuing members but selects survivors.

**2.3.** Count breadth by taking the union of active IDs, once per interval. Count exposure by summing eligible ID-days. Count active ID-days once each even if both channels have commits. With the dated population, 142 of 1,028 is the active ID-day fraction. Dividing 142 by 39 is not that fraction. For the common set, 14 of 35 IDs were active at least once. None of these quantities counts people.

**2.4.** For the same dated sets, views supply 5,581 over 1,027 of 1,028 scopes, clones 26,391 over 775 of 1,028. Both are subtotals. A complete discovery does not settle either family. Without a verified discovery denominator the implicit result stays uncertain even if filtering excludes every known ID. An explicit fixed request is still possible. Its meaning is restricted to that list. See [the daily denominator](../01-Observation/01-Owner-discovery-and-membership.md#4-reproduce-the-two-readings).

## 3. Sector, project and cohort are different relations

**3.1.** Under the December mapping, select a set of sectors by union. Select a set of projects and analytical cohorts by union as well. Intersect the two predicates with the chosen IDs. An omitted axis imposes no restriction. An explicit empty ID set selects none. Resolve each contributing ID only once before reduction. Repeating an ID or selecting a second project containing it cannot create a second observation.

**3.2.** The six-member Capital Management project and the four-member methodology cohort share one ID. Their union has nine. On October 17 the two daily view amounts were 2 and 20 and the union gave 20. On December 30 the two amounts were 6 and 6 and the union gave 6. With this additive measure the shared contribution is 2 + 20 − 20 = 2 in October and 6 + 6 − 6 = 6 in December. The arithmetic cannot establish whether the same people viewed different repositories.

**3.3.** After fallback, a primary sector partitions the selected set. Explicit Others, a known ID awaiting placement and an ID missing from the mapping can all appear in Others. Preserve assignment state when that distinction matters. In the 39-ID example three were explicitly residual and two had no assigned sector. A sector sum can include all five. Counting only explicit placements answers a narrower question.

**3.4.** Project membership can cross sectors. The December projects are Capital Management, Cybersecurity and Private. Only projects receive display symbols. Methodology and its extended selection are separate analytical cohorts. The project called Private differs from the latest visibility predicate by 22 IDs in symmetric difference. It confers no access right. Depending on an upstream project is insufficient evidence of participation.

**3.5.** A material view can identify candidates and state the evidence required. Inclusion among eight cognitive knowledge-base candidates does not prove that a particular file supplies qualified knowledge. Documentation and programming views likewise need the corresponding measured material. Uncreated products and proposed surfaces have no synthetic observations.

## 4. A changed historical chart with identical measurements

**4.1.** Keep the same 32 IDs visible on October 17 and compare their earlier assignments with the December mapping. The complete sector totals in each column sum to 32. The last column changes the population as well.

| Primary responsibility | Earlier 32 | Same 32 in December mapping | All 39 after December fallback |
| --- | ---: | ---: | ---: |
| Platforms & Systems | 3 | 4 | 6 |
| Intelligent Architecture & Infrastructure | 2 | 2 | 2 |
| Cognitive Engineering | 14 | 14 | 15 |
| Data | 4 | 3 | 3 |
| Business | 4 | 1 | 3 |
| Trading | 3 | 5 | 5 |
| Others | 2 | 3 | 5 |

Two Business assignments moved to Trading, one to Platforms and one Data assignment to Others. Four reassignments suffice. The earlier five-member program boundary also differs from the later six-member selection. No additional Git event is needed to move a historical contribution across groups.

**4.2.** One mapping across the series compares the past under a common interpretation. The December charts use this approach. Reproducing a former report instead requires its mapping and evidence editions. A third question concerns the assignment effective on each date. It needs dated membership decisions and a rule for unassigned periods. A change to a file containing assignments does not by itself establish the intended effective date. Even a reproducible reassignment cannot establish an unrecorded reason for the earlier choice.

**4.3.** A different language map can regroup a stored file type. A different measurement rule may require the path and content inspected at measurement time. The stored tuple alone cannot recover them. Before interpreting a movement as growth, hold constant or account for membership, assignment, unit, period, measurement and [query policy](02-Selection-coverage-and-reduction.md).
