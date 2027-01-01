# Applying and correcting reconstructed intervals

A missing calendar file can lie inside a proved empty interval. A present file can override only part of that evidence. The candidate looks up every covering interval by subject before choosing an answer. Historical interval work has no right to change normal discovery or other observations.

1. Find each covered date and determine precedence.
2. Check tree identity and intrinsic limitations.
3. Reconcile all intersections and evidence times.
4. Subtract the authorized dates and rebuild the surviving pieces.

## 1. Find the supported dates

**1.1.** `H-RANGE-LOOKUP` **FIXED.** Realize [W-RANGE-SUBJECT](../../02-What/04-Evidence-preservation/05-Reconstruction-ranges-and-tree-evidence.md#1-inclusive-coverage) and [W-RANGE-PRECEDENCE](../../02-What/04-Evidence-preservation/05-Reconstruction-ranges-and-tree-evidence.md#1-inclusive-coverage) on [W-SUPPORT-FIELDS#coverage_reconstructed_range](../../02-What/03-Measured-quantities/01-Measurement-keys-and-reductions.md#6-supporting-evidence). From [H-CALENDAR-PROOF](03-Archive-files-and-logical-records.md#2-resolve-calendar-evidence) index complete git_reconstruction controls by ID and item, with both inclusive endpoints, acquisition, basis and reason. Verify that the end is the partition day, start does not exceed end, and the witness follows the closed end. Include single days. Discover all intervals intersecting the request including later partitions and years. A start-only or exact-filename search cannot answer this question.

| Item | Apply to a covered date |
| --- | --- |
| history | Supply an empty census in both channels. Supply no flow. |
| flow | Supply an empty census and measured empty file activity in both channels, respecting actual text settings. Unknown settings cannot establish optional measurement. |
| stock_reachable | Confirm the applicable reconstructed reachability block, with its limitations. |
| stock_tree | Confirm the applicable reconstructed tree block, with its limitations and any applicable proof. |

For a day with explicit daily census evidence use that evidence for the ID and both channels. Suppress every inferred empty census and flow implication there. A defective census is a defect, not permission to fall through. Never add interval and explicit amounts. For reconstructed stock locate the actual body and confirmation via [H-STATE-WITNESS](06-State-selection-and-correction-survival.md#2-locate-a-dated-witness). Require the compatible whole vector for each covered date. An interval cannot create its anchor, upgrade coverage or replace a direct acquisition. An explicit valid confirmation retains its own clock. Record additional qualifying checks separately. Keep every observed source independent.

**Check.** A flow range from 31 December through 2 January and a 1 January census without flow give known zero operations, unknown operations, known zero operations. This remains true if the explicit census is zero. A different family on 1 January alone would not suppress the interval. Always using the range would cost fewer lookups but could certify missing work.

## 2. Compare the selected trees

**2.1.** `H-TREE-RELATION` **FIXED.** Realize [W-TREE-PROOF](../../02-What/04-Evidence-preservation/05-Reconstruction-ranges-and-tree-evidence.md#3-identity-and-intrinsic-limits) on reconstructed stock_tree only. Within the authorized ID bind the actual selected root from [H-STOCK-FRONTIER](../03-Git-measurement/02-Commit-days-and-stock-selection.md#3-choose-the-root-of-a-stock) in its object format. Generate or verify an opaque, domain-separated keyed tree proof in protected work. Derive a stable namespace for that repository and key context and an independent identity for that repository's tree under the same context. Publish 16 lowercase hexadecimal digits for the namespace followed by 48 for the tree. Never expose the key, original object name or protected comparison inputs. Keep the tree proof distinct from event membership, reachability and measurement interpretation.

Use only admissible proofs. Under one repository and namespace, equal tree parts establish the same tree and different tree parts establish change. A missing proof, unavailable binding or a changed namespace leaves the comparison open unless independently verified selected objects settle it. A malformed supplied value or contradiction is a defect. Do not repair it by pretending it was missing. A lost key prevents deriving a comparable new value under that key. A valid older proof can still support its own scoped comparison.

**Check.** For the same ID, change the first 16 digits alone. The result is unresolved. Hold those 16 fixed and change the tree part on verified inputs. Revisit the tree even at equal file count. Using commit equality would exclude legitimate reuse across distinct commits naming one tree. Require the commit separately for a graph question.

**2.2.** `H-TREE-LIMIT` **FIXED.** Realize [W-ENCODING-LIMIT](../../02-What/04-Evidence-preservation/05-Reconstruction-ranges-and-tree-evidence.md#3-identity-and-intrinsic-limits) after [H-TREE-RELATION](07-Reconstruction-intervals-and-tree-proofs.md#2-compare-the-selected-trees) and [H-STOCK-SUPPORT](../03-Git-measurement/03-Tree-traversal-and-blob-volumes.md#4-close-each-stock-population). Permit unsupported_encoding on a keyed reconstructed tree range only on proof that every remaining text gap is intrinsic under [H-DECODE](../03-Git-measurement/05-Text-recognition-and-edit-alignment.md#1-inspect-a-regular-file) and all other required tree scopes have settled. Require evidence of the complete inspected content at the decision, applicable decoder and failed interpretation. Keep any supported subtotal and denominator. Attach the reason to the affected incomplete common text control on expansion. The complete marker confirms this limited vector.

On an unread blob, absent size, unavailable policy, time limit, memory failure or disabled text, refuse that explanation. Preserve actual qualifications separately. No corrective operation becomes authorized by a limitation. An unkeyed range cannot carry this exception.

**Check.** A known-length regular file fully inspected without a decisive binary witness or successful applicable decoding can qualify when it is the only gap. With the same amount and a timed-out inspection it cannot. Grouping all failures as permanent would reduce retries but hide recoverable evidence. Require proof of the intrinsic limit under the effective edition.

## 3. Resolve overlaps

**3.1.** `H-RANGE-JOIN` **FIXED.** Realize [W-RANGE-COMPATIBILITY](../../02-What/04-Evidence-preservation/05-Reconstruction-ranges-and-tree-evidence.md#2-corrections-and-overlap) and [W-RANGE-TIME](../../02-What/04-Evidence-preservation/05-Reconstruction-ranges-and-tree-evidence.md#2-corrections-and-overlap) for [H-RANGE-LOOKUP](07-Reconstruction-intervals-and-tree-proofs.md#1-find-the-supported-dates). Split the timeline at every change in the set of covering controls, applicable block, direct override or interpretation. Compare the full claims on each resulting segment, independent of file order. Verify both boundaries including a one-day intersection.

1. Require one subject and compatible scope, population, contents, method, proof and qualification. Count compatible overlapping emptiness once. Preserve a flow proof even when a history-only interval also qualifies. A time on history alone does not establish a file measurement.
2. On stock require the same [H-VECTOR](06-State-selection-and-correction-survival.md#1-identify-the-whole-state) result throughout the claimed part, including [H-TREE-LIMIT](07-Reconstruction-intervals-and-tree-proofs.md#2-compare-the-selected-trees) where present. Keep the original body's measurement clock, any confirmation and each applicable check separate. Use the latest qualifying check for the same evidence. A new check cannot predate the acquisition it purports to verify. Require an actual relationship even at equal retained seconds.
3. For an older surviving check with a later materialized anchor, require independent correspondence to the original vector and evidence it actually examined. Keep the former check in that role. Do not apply it to a new acquisition on the strength of value equality. Without that relationship withhold the dependent interval answer.
4. On a conflict, require an authorized replacement with its own proof. Otherwise identify the disputed dates and preserve the last valid edition. A defective input cannot be used to choose the greater amount, later clock or longest interval.

**Check.** Equal tree counts under different verified tree parts in the same namespace conflict at an overlap even if the clocks agree. A February materialization preserving January's supported vector can retain the January check. A new February acquisition cannot inherit it merely by displaying the same number. Latest-clock precedence requires a source with an authoritative supersession rule.

## 4. Revise only the authorized span

**4.1.** `H-RANGE-EDIT` **FIXED.** Realize [W-RANGE-DOMAIN](../../02-What/04-Evidence-preservation/05-Reconstruction-ranges-and-tree-evidence.md#2-corrections-and-overlap) and [W-CANONICAL-FORMS](../../02-What/04-Evidence-preservation/01-Public-records-and-identity.md#5-stable-output) on a proved change. Start with one resolved input under [H-RANGE-JOIN](07-Reconstruction-intervals-and-tree-proofs.md#3-resolve-overlaps). By ID, family and source collect the exact dates being replaced or withdrawn. Include every dependent representation and preserve unrelated dates even when they share one file. Use Gregorian day arithmetic, including leap day. Never round a request out to a partition or package.

For each existing affected interval subtract the whole replacement set. Emit maximal remaining consecutive runs at their own inclusive ends with the original proof, clock, reason and interpretation. Retain their necessary anchors under [H-STATE-CORRECTION](06-State-selection-and-correction-survival.md#5-preserve-later-observations). Keep disjoint old intervals untouched. Group new dates in increasing order for a given item into maximal consecutive runs with identical support, meaning, proof, limits, clock and verification. Break at a gap, changed vector, independent acquisition, incompatible anchor or direct event override. A one-day run can carry the only admissible tree proof. Do not shorten it away. Use the interval for a qualifying reconstructed run. Preserve a separate proof where required for a different acquisition.

Check each new position for an existing same-key record. Combine only on proof of complete restoration of the intended facts. If one slot cannot carry the necessary distinct evidence, hold the dependent revision. Remove stale carriers and insert their replacements in one candidate. Re-evaluate the entire old and new domains, all affected neighbors, the first surviving confirmation and the dates just outside the grant. Reject overhangs, uncovered residuals, false continuity or changed acquisition. On a lost working file recompute from the original edition and verified changes.

**Check.** Withdraw 29 February from 27 February through 2 March. The old runs now end 28 February and 2 March, the latter starting 1 March. On a request solely for 2 March an unsupported 1 March zero is a defect even if the requested amount is correct. Replacing entire enclosing intervals could reduce fragments only with authority and independent proof for every affected day.
