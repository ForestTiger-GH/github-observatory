# State vectors, dated confirmations and later corrections

An observation on 31 December can supply the stored value for 1 January. The evidence that the value still applied in January belongs to January. Preserve both facts when one date changes.

This candidate inherits the December 2026 state and confirmation forms. The restrictions on precision loss and the treatment of gaps are FIXED proposals. Apply the [state layout](01-Public-records-and-identity.md#3-quantitative-repository-state) and the separate admission rule for the family.

1. Determine the contents of one state.
2. Interpret a dated confirmation.
3. Identify the exact members of a shared confirmation.
4. Distinguish a carried answer from a confirmed answer.
5. Protect a later observation when an earlier state changes.

## 1. One timeline per subject

**1.1.** `W-STATE-VECTOR` **Inherited.** For one repository ID, evidence source and family, an admitted block gives the absolute vector for its reporting date. It includes all submitted amounts, statuses, controls and applicable denominators, even when incomplete. Choose that vector before choosing any quantity or material category. Keep observed and reconstructed state separate. Do not copy a missing amount from another vector. Another family's acquisition cannot fill or date this one.

**Check.** An earlier complete group of four provider counters includes three forks. The next date has two known counters and no fork answer. The new group has two known counters. The earlier fork count cannot complete it. A separately acquired push can still be established for that date.

**1.2.** `W-STATE-EQUALITY` **Proposed.** Require the same subject, source, family and compatible measurement interpretation. Compare the entire expanded keyed vector, including the presence of values, tuple and item assignments, amounts, statuses, denominator fields and the locations of explicit clock fields. Compare the meaning of any applicable limitation independently. A change to this content needs new state evidence. Identical content with a new acquisition is eligible for confirmation only with a unique effective clock and basis on each side.

**Check.** A complete 100 files and a partial subtotal of 100 differ. Two breakdowns with different assigned types differ even at equal totals. Storing only changes to headline values would cost less but lose both distinctions. A proof of equivalence for every supported selection could justify an alternative form of equality.

## 2. Individual confirmation

**2.1.** `W-STATE-DATE` **Inherited.** A block directly supplies its own reporting date. A coverage.state record confirms the unchanged observed vector for its named family on one date. A coverage.state_reconstructed record does the same for reconstructed Git stock. Resolve the last block of that ID, family and source on or before that date. Require a consistent underlying clock and basis. Apply the confirmation's clock and basis to the occupied clock fields, preserving blanks. Confirmation status complete refers to the confirmation. The vector keeps its own coverage. A same-date confirmation and direct block must agree on acquisition.

**Check.** A confirmed one-of-three partial sample is still one of three. Without an anchor a confirmation cannot supply the amount. An observed block cannot anchor a reconstructed confirmation even if the value is identical. A confirmation carrying git_reconstruction cannot renew a live acquisition.

**2.2.** `W-STATE-FAILURE` **Proposed.** Withhold a dependent answer and report the evidence defect for a missing required anchor, a conflicting same-date proof or an ambiguous acquisition. Do not pass through the defective date as if it were an ordinary gap. Independent dates and families remain usable where resolution does not depend on the defect. A wholly unsuccessful attempt can establish a limitation without displacing an independently admissible earlier measurement.

**Check.** A later family block can support its own date after an orphaned confirmation. An earlier unrelated family at the same ID cannot rescue the orphan. Discarding all state for that ID would also lose the valid later answer. Widen the hold if the source of the defect compromises that evidence too.

## 3. Shared confirmation

**3.1.** `W-COHORT-EVIDENCE` **Inherited.** At most one coverage.state_cohort per observed family and day confirms the positive IDs of [complete same-day discovery](../02-Repository-population/01-Repository-identity-and-discovery.md#3-what-survives-another-attempt) less the exclusions in basis. Exclusions are a comma-separated strictly increasing numeric list of member IDs, blank for none. Require a nonempty included set, no individual observed confirmation overlapping that family and no excluded outsider. Apply the single time basis and the **earliest** included acquisition as a conservative bound for each included member. Preserve independent evidence for excluded members. No roster or exposure change follows from an exclusion.

**Check.** With positive IDs 1, 2, 11 and 12 and exclusions 2,11 the group covers 1 and 12. Exclusions 11,2 or 2,2 or 99 are invalid. An observed individual confirmation for 12 conflicts. A reconstructed one for 12 belongs to another source.

**3.2.** `W-COHORT-PRECISION` **Proposed.** For new sharing require at least two unchanged individual confirmations with the same retained instant, basis and family, matching discovery labels and no same-date direct block in that family. Use at most one qualifying group. Keep other confirmed members individually visible. Require fewer bytes in the complete candidate calendar file than with those confirmations written individually, preserving the effective evidence exactly. Where several groups qualify, prefer the largest eligible group, then the earliest instant, then the lexicographically first time basis. Group all eligible members of the selected combination. Retain the conservative interpretation of earlier shared clocks even when a correction later requires a direct block.

**Check.** Two witnesses at 01:00 and 02:00 UTC would compact to a bound of 01:00. An individual freshness requirement at 01:30 can then no longer be proved for the second member. Preserve both times on new evidence. If both observations have a retained time of 01:00 the group loses no further precision. Broader grouping saves more space and is defensible for a use that requires only a shared lower bound. It would need explicit acceptance of the lost timing information.

## 4. A gap after confirmation

**4.1.** `W-CARRY-DATE` **Proposed.** Preserve separately the requested date, the date of the stored vector, the latest date of applicable evidence for that vector and the time and precision of that evidence. For an allowed last-known reading use the latest preceding date with a measured family vector, including a valid confirmation or [covered date](05-Reconstruction-ranges-and-tree-evidence.md). Treat an explicitly measured amount or complete measured scope, including a complete empty map, as measured family evidence. A failed family without any such evidence can be bypassed only with its failure visible. Do not bypass a measured vector to find an older desired field. Use only observations still supported in the selected edition. Never use a withdrawn vector or infer continuity across a withdrawal. A gap without retained evidence of its cause establishes no reason for the absence. A surviving earlier vector can answer what was last measured without attesting that it still applies. An unconfirmed carried value cannot become exact for the requested date.

**Check.** A direct 30 December vector is confirmed on 31 December at 02:05 UTC on 1 January. There is no new observation on 1 or 2 January. For either day a carried reading has the same 30 December anchor and the same 31 December confirmation. Returning the anchor's clock for the second gap alone would overstate the elapsed time. The anchor clock is sufficient for the different question about age since the stored vector.

## 5. Effect of an earlier correction

**5.1.** `W-CORRECTION-SURVIVAL` **Inherited.** For an authorized historical change preserve every other confirmed observation, including its limitations and recorded evidence clock. Where a later confirmation would follow the corrected block to different contents, materialize its original vector at the first affected confirmation date. An intervening independently sufficient block can already protect it. Carry on an unconfirmed date may change. Reconstructed intervals must also keep their [unaffected dates](05-Reconstruction-ranges-and-tree-evidence.md#2-corrections-and-overlap).

**Check.** IDs 1 and 2 have 256 language bytes each on 31 December. A shared confirmation on 1 January records 01:00 UTC on 2 January. Correct only ID 2 to 1,024 on 31 December. The January reading for 2 stays 256 with the recorded 01:00 support, even if an original later individual receipt was lost. Keep the group evidence and 1 unchanged. The new December evidence cannot backdate itself into the earlier edition.

**5.2.** `W-CORRECTION-SET` **Proposed.** Judge a set of authorized changes against one identified prior edition. Protect the original confirmed observations outside the declared replacement set even when several changed dates share one anchor. Preserve the source of a shared clock, including its bound on a materialized block. Reject a change that would recast that bound as a more precise individual observation. A repeat with identical admissions preserves the result. If the required provenance cannot be represented, withhold the affected change pending an authorized representation.

**Check.** A five-day series has observations A, gap, A, A, A, with the last three confirmed from the first. Replace the first and fourth dates by B and C. The third and fifth still need A at their own confirmation clocks. The gap can now carry B. Protecting only the first confirmation following the entire interval would lose the third date. Whole-series duplication avoids the dependency at the cost of more state and is attractive only where independent daily delivery is required.
