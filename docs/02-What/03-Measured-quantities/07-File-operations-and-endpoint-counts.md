# File operations, exact pairing and endpoint counts

A copy can increase tree size by 16 bytes while the operation reports 16 bytes on both sides. A rename can change the role of a file without changing one byte. To interpret the amount, separate the operation, its primary path and the two comparison endpoints.

This candidate inherits the December 2026 [operation and endpoint measures](01-Measurement-keys-and-reductions.md#4-file-activity). The explicit tie convention below is a proposed measurement policy. All decisions here are FIXED for the candidate.

1. Choose one comparison per commit.
2. Assign one class and primary endpoint per occurrence.
3. Resolve repeated identical sources.
4. Distinguish day-level paths and byte quantities.
5. Establish the limits of incomplete evidence.

## 1. One comparison per event

**1.1.** `W-COMPARISON-PARENT` **Inherited.** Compare a root to the empty tree, an ordinary nonroot commit to its sole parent and a merge to its first parent in recorded order. Keep the two [Git channels](05-Git-graph-and-dated-populations.md#3-closed-day-membership) separate. Require the actual pinned trees and the event's ordered parent relation. An absent parent in an incomplete graph cannot turn a nonroot into a root.

**Check.** Suppose a merge has the tree of its second parent and adds a file relative to the first. The integration result includes that addition even if a side commit already recorded it. Comparing to the second gives zero and changes the answer. Adding both channels as original work counts the contribution twice.

## 2. Occurrence and attribution

**2.1.** `W-CHANGE-CLASS` **Inherited.** A change occurrence is a comparison record for tracked file, symlink or gitlink entries in one commit. Use [exact Git path identities](06-Tracked-paths-and-blob-volumes.md#1-tree-coverage). Directories have no separate file operation. Attribute each occurrence to the joint material tuple of the destination if present, otherwise the source. Keep all seven classes disjoint.

| Class | Meaning | Primary endpoint |
| --- | --- | --- |
| Added | New unpaired path | New |
| Modified | Changed content or mode within the same entry type at one path | New |
| Deleted | Vanished unpaired path | Old |
| Renamed | Exact move to another path | New |
| Copied | Exact copy from an old path | New |
| Type changed | Same path switches between regular, symlink and gitlink entry types | New |
| Unknown | Established occurrence outside the resolved classes | New when present, otherwise old |

**Check.** A regular file becoming executable supplies one modification even with zero text change. A regular file becoming a symbolic link supplies one type change. A file replaced by a directory containing two unrelated files can supply one deletion and two additions. No fourth operation arises from the directory.

**2.2.** `W-CHANGE-TOTAL` **Inherited.** Count each established occurrence once. For the same grain consume either one independently supported `file_change_occurrences` amount or the sum of the complete seven-way split. Require agreement where both claim completeness. An unknown class counts toward occurrences. Missing comparison work cannot be counted as one unknown occurrence.

**Check.** Two unknown operations and a type change give three occurrences. An independently evidenced total of three without the component split cannot prove that the number of additions is zero. A missing comparison could contain zero or many operations.

## 3. Exact moves and copies

**3.1.** `W-EXACT-PAIR` **Inherited.** Use native Git evidence for exact content, including unchanged sources for copies. Pair only within one parent comparison. A similarity score below exact cannot establish a rename or copy in this definition. An exact identity can participate under more than one path. A changed path with edited content can be an unrelated deletion and addition under this rule.

**Check.** Start with a single path whose three LF-terminated lines take 16 bytes. An exact move to another name is one rename. Keeping the original and adding an identical second path gives one copy. Moving and appending an exclamation point after the last LF, with no other matching source, gives a deletion and an addition, three removed lines and four inserted lines.

**3.2.** `W-PAIR-TIE` **Proposed.** Give same-path continuity priority. Compare those paths as unchanged, modified or type changed. For the remaining disappeared and new paths, equality requires the same Git object identity and entry type. Ordinary and executable modes share a type. Include empty blobs. Use a separate equality class per type and identity. Within each class match disappeared paths in ascending unsigned byte order to new paths in the same order, one for one, as renames. A shorter equal prefix comes first.

Any remaining new path in that class is a copy if an old source exists. Choose the smallest old path in the class, including retained, changed and already paired sources. Otherwise it is an addition. Unpaired disappeared paths are deletions. The chosen source determines the old classification and before amount. An implementation's incidental traversal order cannot determine the winner. If incomplete inputs leave a pairing undecidable, withhold the affected classification and amount.

**Check.** Identical old paths a and b disappear and c, d and e appear with the same content. Expect a to c and b to d as moves, and a to e as a copy. Reverse the input order and keep all three decisions. Native Git 2.56.1 exact detection with unchanged copy sources can instead pair a to e as a move and a to c as a copy. Both give the same total. Different destination roles can receive the copy. Keeping one native version as the definition saves the cost of resolving ties separately, but makes this attribution depend on an implicit implementation choice. Prefer that alternative if the native pairing itself becomes the agreed quantity or resolving ties proves infeasible within budget. Preserve the measurement edition in either case. Earlier aggregates alone cannot be reassigned to the proposed pairs. No claim follows about which file an author actually copied.

## 4. Distinct paths and both sides of the comparison

**4.1.** `W-PATH-DAYS` **Inherited.** Count distinct primary paths within one repository, UTC event day and selected channel. No file filter qualifies this distinct count. Keep occurrences separate even when the primary path repeats. A sum of these daily cardinalities is path-days within the selected scope. The sum does not identify a distinct path set for a month or across repositories.

**Check.** Modify the same path twice on Monday and once on Tuesday. Report Monday as two operations and one path. Report the two days as three operations and two path-days. Editing a different path on Tuesday would leave those counts unchanged.

**4.2.** `W-ENDPOINT-BYTES` **Inherited.** Each participating old blob contributes its full stored byte length to before, under the old tuple. Each participating new blob contributes its length to after, under the new tuple. Include link blobs. An absent side or a gitlink has no blob endpoint. A zero-length blob contributes a measured endpoint. One copy source can contribute repeatedly. Preserve coverage separately for both sides.

**Check.** A 16-byte copy gives 16 before and 16 after although a comparable stock increases from 16 to 32. Two modifications between 16-byte contents give 32 on each side. Converting that file to a nine-byte symlink gives 16 before and nine after. None of these full lengths measures the volume of edited text.

## 5. Comparison limits

**5.1.** `W-FLOW-COVERAGE` **Proposed.** Require the complete event population and an exhaustive set of comparison records for exact channel totals. On a partial enumeration admit only provably stable contributions from identified comparisons and retain the limitation. An unresolved same-commit pairing cannot be rescued by comparison totals from another source. With known complete comparisons a missing blob length can still leave the operation count exact. A closed side with no blob endpoints contributes zero full bytes. [Text eligibility](08-Text-eligibility-and-edit-units.md) has its own coverage.

**Check.** A complete three-operation first comparison and a missing second comparison give at least three established operations when membership is verified. Within an unfinished comparison a new path may still pair with an unseen source. Withholding the entire day would avoid such mistakes but lose the first comparison. Do so where the retained prefix cannot be certified independently.
