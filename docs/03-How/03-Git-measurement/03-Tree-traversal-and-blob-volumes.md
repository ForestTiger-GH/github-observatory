# Counting a tree and inspecting stored declarations

A successful size lookup can settle three path contributions at once. It cannot certify that a fourth path was absent. The candidate separates the proof of enumeration from the proof for each file.

1. Expand the tree once per placement.
2. Count entries and establish file sizes.
3. Inspect optional Large File Storage declarations.
4. Close the populations independently.

## 1. Enumerate an identified tree

**1.1.** `H-TREE-WALK` **FIXED.** Realize [W-TREE-POPULATION](../../02-What/03-Measured-quantities/06-Tracked-paths-and-blob-volumes.md#1-tree-coverage) and [W-GIT-PATH](../../02-What/03-Measured-quantities/06-Tracked-paths-and-blob-volumes.md#1-tree-coverage) for a root supplied by [H-STOCK-FRONTIER](02-Commit-days-and-stock-selection.md#3-choose-the-root-of-a-stock), an independently proved tree under [H-GRAPH-LIMIT](01-Git-pin-and-ancestry-verification.md#4-separate-the-surviving-claims) or a comparison endpoint. Use [H-OBJECT-CONTEXT](01-Git-pin-and-ancestry-verification.md#1-bind-repository-and-object-format) for identity and access. Keep the path inventory in protected temporary work. The root itself has no entry. For a qualified empty source start with an empty observed inventory.

1. Open a pending list of directory placements with the root at the empty prefix. Require the exact selected object for each listing. Prefer direct native tree entries with byte-preserving boundaries. A complete equivalent listing must prove tree association, the full segment bytes, identities, types, modes and completeness through every child. Display names alone cannot serve.
2. Reject an empty segment, slash inside a segment, NUL, dot or double dot. Join segments with one slash byte. Keep literal backslashes, tabs, LF, case and byte distinctions. Check the type and full object value against the parent. Detect inconsistent duplicates, duplicate entries even if identical, impossible descendants, unsupported modes and ancestor cycles. Never open a path from the tree as a host path.
3. Record each verified entry at its full placement. Schedule every directory with its own prefix. A prior complete listing of that object can supply the children again under another prefix. Do not descend into a link. Close only when all placements terminate successfully and agree. On truncation resume with the same root and verified placement boundary or replace the incomplete traversal. Do not append overlapping traversals.

A missing listing leaves an open denominator. Preserve individually proved placements that survive the fault. Conflicting identity can defeat the affected subtree or the entire root. A single recursive listing avoids extra requests. Use it when its completeness and path fidelity are demonstrable. Otherwise spend the extra requests within limits or keep the gap.

**Check.** The same child tree appears at x and y, each with a file whose name contains LF. Expect two directories and two files. An object-level visited set would lose a file. Give y a different child identity and remove proof of its listing and only x's file remains established. A byte-distinct y name that prints like x still defines another placement.

## 2. Establish independent quantities

**2.1.** `H-TREE-AMOUNTS` **FIXED.** Realize [W-TREE-ENTRIES](../../02-What/03-Measured-quantities/06-Tracked-paths-and-blob-volumes.md#2-logical-entries-and-physical-quantities), [W-BLOB-BYTES](../../02-What/03-Measured-quantities/06-Tracked-paths-and-blob-volumes.md#2-logical-entries-and-physical-quantities) and [W-STOCK-FIELDS](../../02-What/03-Measured-quantities/01-Measurement-keys-and-reductions.md#3-git-event-and-stock-fields) for each selected source and date. Use the reachability result of [H-STOCK-FRONTIER](02-Commit-days-and-stock-selection.md#3-choose-the-root-of-a-stock) separately. On [H-TREE-WALK](03-Tree-traversal-and-blob-volumes.md#1-enumerate-an-identified-tree) classify each valid mode as below. Preserve the presence of the entry even when later inspection fails.

| Git mode in octal | Increment | Further work |
| --- | --- | --- |
| 040000 | One directory | Child entries |
| 100644 or 100755 | One file | Blob length, kind and tuple, eligible text and optional declaration |
| 120000 | One file and one symlink | Link blob length and tuple only |
| 160000 | One gitlink | No blob, descent or checkout |

Ask for the stored blob's uncompressed logical byte length at its exact identity. Verify type and nonnegative integral length. Require agreement with any complete contents. On conflict withhold the disputed size and uses relying on it. For each file use [H-MATERIAL-BUCKET](06-Path-classification-and-edition-changes.md#3-decide-the-role-and-tuple) for the joint tuple and increment its file count. Add the entire known length to that tuple once per file, including zero and link bytes. Use [H-MATERIAL-CHARGE](../01-Run-control/05-Execution-bounds-and-replay-order.md#2-capacity-before-use) before any content read. [H-SEGMENTS](05-Text-recognition-and-edit-alignment.md#2-establish-segment-boundaries) on complete text supplies lines and code points. A qualifying declaration supplies its stated length. Deliver a separate control for each population. Neither the classification nor an inability to read contents changes a proved mode.

**Check.** Two executable paths share a 16-byte object, a link holds nine bytes, and there is one directory and one gitlink. Expect five entries, three files, one symlink and 41 bytes. Losing the link size alone leaves 32 bytes measured on two files. Counting unique objects could answer a storage question but would change the path-weighted result. Use that approach only for a separately defined population.

## 3. Decide declared payload

**3.1.** `H-POINTER-TEST` **FIXED.** Realize [W-POINTER-POPULATION](../../02-What/03-Measured-quantities/06-Tracked-paths-and-blob-volumes.md#3-large-file-storage-declarations) and [W-POINTER-ACCEPTANCE](../../02-What/03-Measured-quantities/06-Tracked-paths-and-blob-volumes.md#3-large-file-storage-declarations) for every regular path of [H-TREE-AMOUNTS](03-Tree-traversal-and-blob-volumes.md#2-establish-independent-quantities) when this option is enabled. Keep the stored size even if inspection is disabled. A verified length of at least 1,024 bytes settles a nonpointer without a content read. Otherwise require the complete blob within [H-MATERIAL-CHARGE](../01-Run-control/05-Execution-bounds-and-replay-order.md#2-capacity-before-use). A missing size or bytes leaving qualification possible is unresolved. A conclusive rejection contributes zero. Do not contact a payload store.

Parse raw bytes. Require final LF, no CR or NUL and a first line formed from ASCII `version `, the lower-case scheme `https`, a colon and two slashes, `git-lfs.github.com` and `/spec/v1`. No extra bytes. For each following line split at the first ASCII space. Require a previously unseen nonempty key using only a–z, digits, dot and hyphen. Include version in the seen set. Require a nonempty value whose first byte is not a space.

- Require one `oid` value of `sha256:` followed by exactly 64 lowercase hexadecimal digits and one `size` value of ASCII decimal digits from 0 to 9,223,372,036,854,775,807 with no leading zero except 0 itself.
- For every key starting `ext-`, read one or more digits, a hyphen and a nonempty suffix in the key alphabet. Require an unused numeric priority, comparing after removing redundant leading zeros, and the same digest form as oid. Any malformed reserved key rejects the declaration. Other well-formed extra fields add nothing.
- If all tests pass, credit the size for this path. Repeat for every placement even on shared content. A syntactically valid claim of zero and a failed syntax test give identical amounts. Only the former qualifies as a declaration.

**Check.** On an otherwise valid size-100 record, a valid digest at `ext-x-a` yields zero. Replace x by 1 and expect 100. Add `ext-01-b` and expect zero. At exactly 1,024 bytes expect zero without reading the body. Treating every unfamiliar field as harmless increases compatibility but admits ambiguous extensions. Reopen with a distinct version and a measured compatibility comparison.

## 4. Close each stock population

**4.1.** `H-STOCK-SUPPORT` **FIXED.** Realize [W-STOCK-COVERAGE](../../02-What/03-Measured-quantities/06-Tracked-paths-and-blob-volumes.md#4-empty-and-incomplete-work) and [W-STOCK-EMPTY](../../02-What/03-Measured-quantities/06-Tracked-paths-and-blob-volumes.md#4-empty-and-incomplete-work) with [W-COVERAGE-PROOF](../../02-What/04-Evidence-preservation/02-Coverage-and-partial-amounts.md#1-amount-and-scope) and [W-POPULATION-BALANCE](../../02-What/04-Evidence-preservation/02-Coverage-and-partial-amounts.md#3-grain-and-consistency). For the same observation count distinct measured units against their own expected set. Use [H-TREE-AMOUNTS](03-Tree-traversal-and-blob-volumes.md#2-establish-independent-quantities) for all entries, all blob paths with detail and all blob paths with size, each separately. For enabled text count measured text paths against known text and unresolved possible text. For [H-POINTER-TEST](03-Tree-traversal-and-blob-volumes.md#3-decide-declared-payload) count settled regular paths over all regular paths. Require enumeration before closing the corresponding whole-tree population. With incomplete enumeration keep only supported subtotals and any independently known bounds.

With proved zero blob paths supply zero files and bytes and measured zero for enabled text and declarations. In a nonempty file population remove conclusively ineligible paths from the specialized population. If none qualify and none are unresolved give inapplicable. Disabled text stays unmeasured. Pointer inspection outside the mode is inapplicable. A missing necessary read never becomes a negative test. Recheck that entries equal files plus directories plus gitlinks, with symlinks contained in files, wherever exhaustive. A single success flag would simplify storage but erase independent size and content failures. Collapse only with a proof that every affected control remains recoverable.

**Check.** Three regular paths consist of one measured text, one measured binary and one unsized unresolved file. Two links have known lengths. Both inspections are enabled and both inspected regular paths fail pointer syntax. Expect file detail 5/5, sizes 4/5, text 1/2 and declaration coverage 2/3 with a subtotal of zero. With only a gitlink expect zero files and zero for both enabled measures. With only a link blob expect one file, text and declaration inapplicable.
