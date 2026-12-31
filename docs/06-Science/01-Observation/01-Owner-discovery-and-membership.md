# Which repositories do 23 views cover?

On 17 October 2026 the Observatory recorded 23 views across 32 repositories. All 32 contributed a measurement. Ask about the 39 repositories in the 30 December set instead and the same 23 views become a subtotal. Seven answers are missing. The first decision in interpreting a figure is which repositories had to contribute.

These are readings of the archive through 30 December 2026. The rules below describe normal discovery in the 31 December 2026 edition. The examples with small numeric identifiers isolate what even a successful scan leaves uncertain.

1. Choose the observer and the unit of identity.
2. Decide whether the traversal established a set.
3. Compare a repeat with a completed or interrupted scan.
4. Calculate coverage without selecting by success.

## 1. Identity follows the repository

**1.1.** A repository has a stable GitHub identifier, `repository_id`. Its qualified name, `repository`, locates it under an owner at an observation. A name can change and a vacated name can be taken by another ID. Suppose 11 moves from name a to b and 12 takes a. The history of 11 crosses the rename. Combining all measurements labeled a would splice two histories. Even a single traversal can pass identity checks with two distinct IDs sharing a label. A lookup by name alone then has no unique answer.

**1.2.** Discovery is automatic. The authenticated owner scan asks for owned repositories visible to its credential, including eligible restricted entries. Public-only discovery has a smaller potential scope. Matching sets under two observers do not establish equal access. Neither observer is a census of everything a person has worked on. A repository returned as an archived project or a fork can still belong to the set. Analytical projects, colors and sector assignments play no part in that selection.

**1.3.** A later repository response is checked against both ID and qualified name, ignoring case in the name comparison. A legitimate rename between discovery and the response can therefore block that measurement. It preserves the identity across dates without establishing that this particular request reached the intended object. A change in the observer's permissions can separately alter discovery, access to a metric and the right to expose detail.

## 2. What a complete traversal proves

**2.1.** The observer first establishes the owner's login and positive numeric account ID. A different owner login on a returned entry falls outside the set. A matching login with a conflicting account ID defeats the scan. Accepted entries need a positive numeric repository ID, a consistent qualified name and resolved visibility. Public-only discovery additionally requires public visibility and an explicit false private flag. Duplicate IDs invalidate a complete result.

**2.2.** Follow the next page while the source supplies a continuation, even on a short page. A failed next page, a repeated continuation, an empty continued page or a malformed page leaves the suffix unproved. A successful empty traversal that ends immediately can establish an empty set. Failure before the first result cannot. A prefix can support particular sightings if independently validated, but its size supplies no complete denominator.

**2.3.** Even a valid final page is limited evidence. Suppose a position-based listing is ordered a, b, c, d with two entries per page. Page one returns a and b. Remove a before page two. The third position now contains d. The combined answer a, b, d has no duplicate and misses c. A lost continuation can have a similar effect. Repeating the scan might expose movement. Equal repeats cannot exclude a transient loss between them. To claim one instantaneous account inventory requires a stable source snapshot or equivalent consistency evidence spanning all pages.

**2.4.** For a reporting day D, read the status and count in `coverage.discovery`. Reconcile a complete count with the distinct IDs whose `repository_present` equals 1. The scan clock identifies the recorded acquisition, generally the final receipt. It cannot date each individual sighting. The normal writer records positives. A missing row for an ID outside the complete set means it was outside that recorded traversal. An explicit measurement lookup can still give no value. A measured 0 requires evidence of absence in that scope. An incomplete traversal cannot establish it.

Deletion, transfer away, reduced permission, page movement and an interrupted request can all deprive a reader of a sighting. None is singled out by a gap. A last-seen flag is cheap for current lookup but loses the successive populations needed to distinguish these questions. Writing a daily negative for every other ID would require an independently justified universe against which to test absence.

## 3. A repeated day has two populations

**3.1.** Let A be the first completed membership for D and B the newly observed set on a repeat targeting D. The recorded set remains A. A difference is reported and the repeat continues only for IDs in both sets. This protects the denominator of the earlier evidence. Replacing A with B could give a more recent inventory but would silently transfer earlier measurements to a different question.

| Case | Recorded A | Repeat B | Meaning for D |
| --- | --- | --- | --- |
| Same size | 11, 12 | 12, 13 | Only 12 can continue. Keep 11's evidence. No membership for 13 follows. |
| No overlap | 11 | 12 | No common repository to process. The original population still has one member. |
| Failure | 11, 12 | First page only, then denial | A survives. There is no complete B to compare. |
| First failure | Unknown | Failure before any item | No completed denominator. The expected number could be positive. |

**3.2.** The intersection rule needs an already completed A. Suppose only a partial sighting of 11 survives and a fresh complete traversal returns 12 alone. Replacing the count with one and adding 12 leaves two positives. The day fails validation. Reconciliation has to account for the surviving rows as well as the new count. This is a constructed failure. No partial discovery with that shape occurred in the examined archive.

## 4. Reproduce the two readings

**4.1.** Freeze an archive edition and choose the expected set before reading amounts. For a known set P and one day, let M contain those members with an admitted complete daily views pair. Compute the sum of the view counts for M, once per ID. Report measured members over expected members, |M| over |P|. A measured zero contributes one member and zero views. The sum is a complete total only when M covers P. With no measurement for any member of a nonempty P, withhold the amount. An explicitly empty selection has additive sum zero and no defined coverage fraction.

| Scope | On 17 October | On 30 December | Suitable question |
| --- | --- | --- | --- |
| Dated owner set | 23 views, 32 of 32 | 275 views, 39 of 39 | What did the visible population receive on each date? |
| Fixed 30 December IDs | 23 known views, 32 of 39 | 275 views, 39 of 39 | What is known on both dates for these particular IDs? |

**4.2.** From 21 September to 30 December inclusive, 100 of 101 days have a complete traversal. The exception is 2 December. Even a dated Git event cannot reconstruct that owner set. There were 3,286 repository-days in the 100 dated sets. Holding the final 39 fixed gives 3,900. The extra 614 repository-days comprise 103 measured zeros and 511 without amounts, counted separately for views and for clones. The sums of available contributions do not change. Complete daily results become partial on 83 dates for views and 68 for clones. Neither a blanket assignment of zero nor a count of 614 failed requests explains these cells.

**4.3.** For a comparison that deliberately excludes arrivals and departures, choose a common cohort with evidence of eligibility at both ends. This controls composition at the cost of selecting survivors. The difference between 275 and 23 alone cannot isolate growth among continuing members. Restricting the population to repositories with answers after seeing the results would conceal missing evidence. A [grouping rule](../05-Comparison-and-display/01-Profiles-and-comparable-populations.md) can also change the selected set with discovery held fixed. Record its edition separately.

For the clocks behind a rename or an apparent sighting before creation, see [descriptions and provider state](02-Provider-state-and-description.md) and [the reporting day](03-Closed-days-and-evidence-clocks.md).
