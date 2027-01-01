# How much changed when the file count stayed the same?

A large edit can leave the number of files unchanged. In the proposed Git measurements, a **stock** describes one selected version. A **flow** counts events and changes during a period. These examples show what the two can tell you and why a byte count cannot settle a text question.

1. Choose a version and count the paths it contains.
2. Count operations against the correct parent.
3. Compare stored bytes and measured text.

## 1. Three paths can use just two stored objects

**1.1.** A Git commit records a version and links to earlier commits called parents. A **tree** lists the entries in that version. For observed stock, start at the exact commit selected during observation. For [historical reconstruction](../../03-How/03-Git-measurement/02-Commit-days-and-stock-selection.md#3-choose-the-root-of-a-stock), within eligible history follow first parents from the selected tip to the first commit dated on or before the day in question. Take its tree. Count reachable commits through **all** parents, counting each commit once. An ancestor dated later can be reachable even though its event is outside the requested day. Reconstruction alone cannot show what a user actually saw then.

**1.2.** Check [the repository and full object identifier](../../02-What/03-Measured-quantities/05-Git-graph-and-dated-populations.md#1-pinning-one-source). SHA-1 uses 40 hexadecimal digits and SHA-256 uses 64. Repeating an example in both formats can give the same quantities without making the identifiers interchangeable. An inaccessible version gives no new count. A [proved empty repository](../../02-What/03-Measured-quantities/05-Git-graph-and-dated-populations.md#2-reachability-evidence) has zero observed reachable commits. A first commit with an empty tree has one reachable commit. Both can have zero files.

**1.3.** A **blob** stores file bytes. Suppose two ordinary paths each refer to the same two-byte text ending in a line feed. A third eligible file contains one byte that cannot be decoded under its rules. The [tree measurement](../../03-How/03-Git-measurement/03-Tree-traversal-and-blob-volumes.md#2-establish-independent-quantities) gives three files and five bytes. Two lines are known over two of the three eligible files. An exact line total is unavailable. A symbolic link counts as a file with its own link bytes. A reference to another Git repository counts separately as a gitlink.

**1.4.** A provider's [language byte totals](../../02-What/03-Measured-quantities/02-Provider-state-and-language-coverage.md#4-a-complete-map-can-be-empty) use its own classification. A provider size field cannot replace measured tree bytes either. A small Git Large File Storage pointer has its own stored bytes. Optional [pointer inspection](../../03-How/03-Git-measurement/03-Tree-traversal-and-blob-volumes.md#3-decide-declared-payload) separately reads the declared payload size. A fully checked malformed extension can disqualify a declaration and contribute zero declared bytes. Even a valid declaration proves no transfer or availability of the payload.

## 2. Three operations and two path-days

**2.1.** In one repository, suppose three ordinary commits each replace a single byte in the same one-byte file, twice on Monday and once on Tuesday. The [daily path count](../../03-How/03-Git-measurement/04-File-comparisons-and-directional-amounts.md#3-count-the-day) counts that path once each day. There are **three operations, two path-days and three bytes on each side**. We know there is one distinct path across the period only because the example says so. The two daily counts alone also fit two different paths.

**2.2.** An ordinary commit is compared with its parent, a first commit with an empty predecessor. A merge has several parents. Its [separate comparison](../../02-What/03-Measured-quantities/07-File-operations-and-endpoint-counts.md#1-one-comparison-per-event) uses the first recorded parent. If the merged tree matches the second parent, changes relative to the first can still be substantial. Adding that work to ordinary changes can count an effect again.

**2.3.** For a [move or copy](../../03-How/03-Git-measurement/04-File-comparisons-and-directional-amounts.md#2-resolve-the-operations), exact identity and entry type matter. Suppose paths a and b shared the same regular file contents. Now a changes, b disappears, and c and d arrive with the original contents. The design counts a modification of a, a rename from b to c and a copy from old a to d. In a separate case a disappeared path and a new path with edited contents, without an exact source, give a deletion and an addition.

## 3. A change of encoding with zero changed lines

**3.1.** Suppose a short text with a byte-order mark, two plain letters and a line feed moves from UTF-16LE to UTF-32BE. The [two endpoints](../../03-How/03-Git-measurement/04-File-comparisons-and-directional-amounts.md#4-separate-the-amount-on-each-side) have eight and sixteen bytes. If the [decoded segments agree](../../02-What/03-Measured-quantities/08-Text-eligibility-and-edit-units.md#3-changed-segments), a complete comparison finds zero changed lines. A size increase of eight bytes cannot tell you that.

**3.2.** A path can have its own encoding rule. Equal stored bytes alone cannot settle a comparison under different rules. If the other side is unreadable, a known line may already match it. Keep the [limitation on edited text](../../03-How/03-Git-measurement/05-Text-recognition-and-edit-alignment.md#4-settle-the-two-populations) and any independently established sizes. A disabled comparison gives no measured zero.
