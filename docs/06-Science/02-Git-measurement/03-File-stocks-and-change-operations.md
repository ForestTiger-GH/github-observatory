# Why a copy can grow stock with zero net endpoint bytes

Copy a 16-byte file to a second path. The tree now contains two files and 32 stored bytes by path. The copy operation can report 16 bytes before and 16 after. Their difference is zero because the original file survives. To measure growth, compare the two stocks.

The Observatory's 31 December 2026 measurements use distinct units for tree entries, blob paths, operations, changed paths and comparison endpoints. The examples below use controlled trees. The archive totals refer to direct daily evidence through 30 December.

1. Establish the tree perimeter and its completeness.
2. Select the comparison for each commit.
3. Count primary paths and the two sides of each operation.
4. Predict the result of a move, copy, link or repeated edit.

## 1. What a file count includes

**1.1.** A tree records named entries. A blob holds the bytes of a tracked file or of a symbolic link. More than one path can reference the same blob. On a [selected state](01-Commit-graphs-and-dated-state.md) count each qualifying path once, preserving its prefix. A shared subtree under two prefixes supplies two sets of paths. Fetching an object once can save time. Counting it once would instead measure distinct storage objects.

| Entry | Stock contribution | Exclusion |
| --- | --- | --- |
| Regular or executable file | One `files_present` and the blob length in `file_bytes_present` | No working-copy conversion or external payload |
| Symbolic link | One file and the length of the stored link bytes. A complete kind breakdown can count `symlinks_present`. | Do not follow the link. |
| Directory | One `directories_present` for each included directory | The tree root contributes none. |
| Submodule reference | One `gitlinks_present` | No nested repository files, payload or link blob bytes |

**1.2.** A known empty tree gives zero entries. An unreachable tree does not. After a truncated recursive listing, complete traversal can still be established by obtaining the immutable immediate entries of the root and recursively visiting every promised subtree. Start again from the root to avoid double counting the truncated prefix. Check identities and duplicate paths. A missing child, a truncated immediate listing or an exhausted entry limit leaves completeness unproved. Directories also consume traversal capacity. The September 2026 method withheld the count on truncation. All 28 last tree counts in that sample were marked exact. This gives no estimate for larger trees. With successful recursive recovery, both an initially truncated and a complete first listing can lead to exact counts. Their frequency cannot then be read from that outcome alone.

**1.3.** Suppose the root contains a file and a directory containing a second path to the same file. A successful expansion yields three entries and two file paths. After only the root listing two entries are known, including one file. Claiming exactly two files from the entry count could be numerically lucky. It has no proof. Conversely, complete enumeration with a missing blob length can support an exact file count while the byte sum remains incomplete. Measured bytes, [provider size and provider language bytes](../01-Observation/02-Provider-state-and-description.md) have different perimeters.

## 2. A change needs a pair of trees

**2.1.** Select the comparison using the event's ordered parents. A root compares with the empty tree. A one-parent commit compares with its parent. A merge compares with its first parent, including for a merge with more than two parents. Keep the merge comparison in the integration channel. Comparing a merge to every parent would count a different population and can represent the same change several times.

**2.2.** In the native method, take the complete paths, modes and full object IDs for the old and new sides. Read NUL-delimited records so spaces, tabs, line breaks and undecodable filename bytes do not split or merge names. A rename or copy carries two names. Missing sides are distinct from present zero-length files. Unsupported modes, invalid object identities or interrupted enumeration cannot supply an exact operation set. File contents, inventories and path identities are transient inputs to the aggregate.

**2.3.** Pair moves and copies under exact-content detection, including unchanged copy sources. A modified move can therefore appear as a deletion and an addition. A 50% similarity threshold with copies disabled could better follow intended edits in some refactorings, but it changes both the permitted pairings and the operation counts. Ties among identical sources can leave attribution dependent on the comparison implementation. A provider's count of changed files carries no equivalent pairing evidence. Its historical unknown contribution must remain distinguishable from measured zero changes.

**2.4.** A large response can succeed without being exhaustive. In the provider interface considered in December 2026, recursive trees can be truncated at 100,000 entries or 7 MB. The default paginated commit detail can stop at 3,000 files, and comparison results can expose at most 300 changed files on the first page. More pages of commits need not supply more file changes. Bounded native comparison avoids these response limits while introducing its own object, disk and time limits. An incomplete provider series remains useful within its stated scope. It cannot fill a missing native pair by addition.

## 3. Count operations, primary paths and sides separately

**3.1.** Every operation has one primary path and at most two contributing endpoints. Classify the destination when it exists and the deleted source otherwise. The operation count belongs to that primary classification. Before bytes and removed text belong to the old endpoint's classification. After bytes and inserted text belong to the new endpoint's classification.

| Metric | Unit recognized once per occurrence | Primary path |
| --- | --- | --- |
| `files_added` | Addition | New |
| `files_modified` | Modification, including a possible mode-only change | New |
| `files_deleted` | Deletion | Old |
| `files_renamed` | Detected move | Destination |
| `files_copied` | Detected copy | Destination |
| `files_type_changed` | Change of entry type | New |
| `files_unknown` | Accepted change with residual operation class | New if present, otherwise old |

**3.2.** Within one measured tuple use its direct `file_change_occurrences` when supplied or the sum of its seven operation components at the applicable coverage. Adding both doubles the evidence. Deduplicate primary path identities for `unique_changed_paths` within one repository, UTC day and channel. Daily cardinalities sum to path-days. The distinct set across days cannot be recovered from its sizes. Two operations on Monday and one on Tuesday can describe one repeatedly edited file. Even two different paths on the same day can describe one edited move.

**3.3.** For `file_bytes_before` and `file_bytes_after`, add full stored blob lengths over their respective participating sides, including link blobs. An absent endpoint contributes no file. A gitlink has no blob length. A present but unmeasured blob can leave a subtotal. Gross volume adds both sides when they are compatible, with coverage for each. Net stock change requires comparable trees and a common population. For example, 2,048 measured bytes can be displayed as 2.048 decimal kB or 2 binary KiB. Changing the divisor cannot reconcile different populations.

## 4. Worked changes

**4.1.** Start each case from one regular 16-byte UTF-8 file with three LF-terminated lines. Exclude its original creation from the operation counts.

| Case | Operations and distinct primary paths | File stock change | Text implication |
| --- | --- | --- | --- |
| Exact copy to another name | One copy, one path | +1 file and +16 bytes | Equal text on the compared sides, no changed lines |
| Exact move | One rename, one path | No change in count or byte total | A new classification is possible even with no text change. |
| Move and append a single exclamation point after the last LF | One deletion and one addition, two paths in this fixture | Same file count, +1 byte | Three lines removed, four inserted |
| Replace with a symbolic link storing nine bytes | One type change, one path | Same file count, −7 bytes | Three lines removed, no applicable inserted text |
| Change only the executable bit | One modification, one path | No change in count or bytes | Zero changed text |

**4.2.** For two same-length modifications of that file on Monday and one on Tuesday, count three operations, two path-days and one distinct path across the two days if its identity is available. Monday alone carries 32 before bytes and 32 after bytes. The ending stock can remain 16 bytes. An addition followed by deletion can even leave both opening and closing stocks empty.

**4.3.** Across 4,394 directly evidenced repository-day channels, all distinct-path counts were at most their operation counts. Ordinary work had 214,254 operations and 142,982 path-days. First-parent integration had 12,432 and 11,171 respectively. Of 52 merge groups with commits, three had zero operations. These are counts of occurrences within their channels. Combining them would not identify the amount of original work.

See [text and encoded bytes](04-Text-segments-and-encoded-bytes.md) for what an edit counts and [material classification](05-Material-roles-and-aggregation.md) for which labels survive.
