# Which prior answer survives a repeat?

**Author checks for P1–P5** under 17, [the definitions and sources](../coverage/SRC-013_Repository-population.md), H and DEC-003. The criterion is whether membership, the two descriptive views and event dates remain interpretable after a failed, repeated or late operation. Product behavior is tested only through isolated local functions and existing files. The proposed rules are an independent model of expected results. No source acquisition, deployment, collection entry point, repair or publication of observations.

## 1. Exhaust the sets for three IDs

Let each of the retained and new sets be a subset of 11, 12, 13. Vary prior completion, fresh completion and unchanged observer scope independently. Represent each set once by its members and separately by three binary positions. Check count, all three work entitlements, preservation of prior positives and whether a denominator is established. Hold other consistency and identity predicates true. No negatives in this grid.

- Of 512 combinations, 384 lack a usable fresh traversal. The previous status and positives survive. No new measurements rely on that scan.
- With two usable completed scans, 64 retain the first set and restrict normal work to common IDs. Twelve have equal sizes but differing members.
- With the first set incomplete, 27 of 64 permit settlement. For each ID there are exactly three options compatible with inclusion. The other 37 would leave more positives in the union than the new complete count. Twelve of these failures have equal old and new set sizes. Even a fresh empty scan cannot erase one prior positive.
- An explicit negative with incomplete discovery instead invalidates that starting evidence under S28. A separate public-only scan cannot complete a normal scan. For a qualified and an untyped numeric name test P01.1.2 against the selection and verifier disagreement at EVD-013.

Repeated the 50 local assertions of [EVD-004](EVD-004_Identity-and-population.md), including the malformed pagination, live rename, partial union and two profile comparisons. Recomputed the 3,286 positives through 30 December, with 23 lacking a dated description at that date and three predating their recorded creation date. No observed partial-positive conflict. This test establishes no snapshot isolation.

## 2. Try a later contact with the same value

Fix one ID, 1 January reporting date and valid 2 January UTC receipts. Use only a and b as names. Start with neither description. Enumerate all sequences of five submissions drawn from both names at seconds 10, 11 and 12 in a common minute. Check each prefix separately. A sequential submission sees the prior admission. This differs from two unordered first proposals, for which P02.2.1 requires withholding both on a conflict.

For H exercise observatory.py _record_repository_snapshot and metadata.py record_history with neutral complete descriptive fields, an empty in-memory quantitative context and an in-memory history substituted at read and write boundaries. Reuse an identical transition only for the same catalog pair, dated pair and incoming pair. There are 186 distinct transitions. Compare each with direct guards. The catalog guard checks greater or equal time and emits eligible evidence even for an unchanged vector, retaining its earlier clock in the catalog. Only that eligible evidence can reach history. An existing live point requires a changed value and strictly later time.

For the proposal require a strictly later witness to displace an existing one. An equal time with a different value records a conflict while protecting the existing value. Compare with the first submission at the largest clock seen in the prefix and, separately, the last actual vector change along strictly increasing clock records. The two questions have different expected clocks. Compare vectors exactly.

| Test | Result |
| --- | ---: |
| Ordered sequences | 7,776 |
| Prefix evaluations including repeated prefixes | 38,880 |
| H differing terminal vectors at the end of a sequence | 2,364 |
| H differing vectors across prefix evaluations | 7,464 |
| Proposed conflicts on ties across prefix evaluations | 5,184 |
| Proposed catalog and dated vector disagreements | 0 |

In particular a at 10, a at 12 and b at 11 exposes a second problem even when both H views agree on b. The later observation of a no longer guards against the stale change. Recording the receipt of the unchanged vector in the catalog protects this ordering without adding a dated row. It does disclose more timing and costs extra writes. The permissible transition to such retention stays with the maintainer. Check the visibility and change conditions again before adopting it.

For a *changed* vector additionally vary old and new clocks over the same three seconds, proxy origin of the old point, proof that the archived evidence already existed, prior vector conflict, a later recorded day and a same-day candidate. Treat any later day as a disqualifier, including inconsistent date combinations. The explicit rejection set and the positive conjunction agree for all 288 settings. Fifteen admit. Independently there are three increasing pairs times four live settings or one eligible archive setting, with no conflict or later day. This checks gate logic only.

Read the raw latest and dated CSVs from b1b11942, d417b067, 32eb72cc and 728932dd. Join by ID. Compare the terminal date in each history to the latest six fields. All shared 35, 36, 37 and 39 vectors agree. Each comparison has 35 different clocks. The constructed counts above are neither observed incidences nor probabilities.

## 3. Force an offset, a leap and a lost fraction

Across 2001 through 2400 take one second before, at and one second after 1 January and 1 March UTC midnight. Express each instant at offsets −12, −1, 0, +3 and +14 hours. Compare H latest_closed_utc_date with the boundary's calendar ordinal less one, subtracting another day only before midnight. All 12,000 agree. A local-date substitution gives 4,800 wrong answers. There are 970 leap-day labels. A new start two seconds later changes the cutoff in 4,000 cases. A wait of two seconds within the original attempt permits no such change.

At 23:59:59 UTC on 15 January 2027 start a grid of 20 instants at 100 millisecond intervals. Pair every start and end. Of 400 pairs, 210 are ordered, including ties. H sources.py received_at rejects 100 reversals across seconds. The other 90 reversals pass its comparison after truncation. P03.3.2 rejects all 190 reversals whenever that precision is available. If only seconds are available, subsecond order remains unknown. Endpoints on opposite sides of midnight also change the age of 1 January from fourteen to fifteen. Reapply M3 eligibility separately.

Registration across B and P checks six articles, 46 keys and 48 input uses. The 27 additional provisions have twelve inherited and fifteen proposed dispositions. All 230 single registration mutations across the two scopes fail. These checks do not prove all material inputs are present, validate every source relation or establish whole-WHAT readiness. Reopen for changes to observer scope, continuity of identity, access signals, acquisition precision, ordering, exposure or cutoff policy.
