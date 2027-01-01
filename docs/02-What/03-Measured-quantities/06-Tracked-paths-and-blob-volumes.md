# Tracked paths, stored bytes and declared payload

Two tracked names can refer to the same bytes. A file count treats those paths separately. A pointer to a large file has a small stored length and can describe a much larger external object. The three answers require different evidence.

The candidate inherits the December 2026 tree perimeter and [stock measures](01-Measurement-keys-and-reductions.md#3-git-event-and-stock-fields). The proposed path validity and pointer conditions are FIXED for the candidate.

1. Establish which tree entries can count.
2. Count files, directories, references and stored bytes.
3. Distinguish a pointer from its payload.
4. Qualify an incomplete result and a measured zero.

## 1. Tree coverage

**1.1.** `W-TREE-POPULATION` **Inherited.** Use the [selected tree](05-Git-graph-and-dated-populations.md#4-two-stock-populations) with its repository, source and reporting date. Count each nonroot entry by full Git path. Preserve the path prefix through every directory. Count repeated subtrees once per placement. An exact whole-tree result requires evidence for all children. A partial listing can support only what it establishes.

**Check.** The root contains a file and a directory with a second path to the same blob. The complete result has three entries and two files. After observing the root listing alone only one file is evidenced. The directory itself consumes an entry. Adding a truncated recursive prefix to a second complete traversal would count some paths twice.

**1.2.** `W-GIT-PATH` **Proposed.** A logical path is the exact byte sequence of repository-relative segments separated by slash. Distinguish case, Unicode spellings, tabs, spaces, line breaks and undecodable bytes. Reject empty, dot, double-dot or NUL-containing segments. Each path must have one consistent entry, object identity, type and mode within the selected tree. Require complete, compatible identities for the root and every contributing subtree. Duplicate entries, a file with descendants, a mismatched child or unsupported mode defeat completeness. Preserve no public inventory.

**Check.** Two byte-distinct names that a display converts to the same replacement character still count twice. A repeated entry at the same path does not. Normalizing names would simplify cross-platform display but collapse actual entries. A separate display spelling can be used if underlying identity is preserved and its exposure is authorized.

## 2. Logical entries and physical quantities

**2.1.** `W-TREE-ENTRIES` **Inherited.** Count ordinary and executable files and symbolic links in `files_present`. Count a symbolic link also in `symlinks_present`. Count directories excluding the root and submodule references separately in `directories_present` and `gitlinks_present`. A submodule reference is a gitlink. Neither a directory nor a gitlink contributes a blob path. No link traversal or submodule content is part of this measurement.

**Check.** With five regular files, one executable, two symbolic links, one directory and three submodule references there are twelve entries, eight files and two links. Adding the two links to the eight files a second time would overstate the file count.

**2.2.** `W-BLOB-BYTES` **Inherited.** Sum exact stored blob lengths in bytes for the eligible paths, including the bytes stored in link blobs. Each participating path contributes its own length, even when the object has already contributed elsewhere. A known zero-length blob contributes a measured file and zero bytes. Exclude checkout transformations, decompressed application content, Git storage overhead and external payloads.

**Check.** Two regular paths to a 16-byte blob and one nine-byte symlink give 41 bytes across three paths. A missing size for the link leaves 32 known bytes over two of three paths. The file count can remain exactly three. One successful read of the shared blob does not reduce its contribution to 16.

## 3. Large File Storage declarations

**3.1.** `W-POINTER-POPULATION` **Inherited.** Optional Large File Storage inspection measures the sum of qualifying declared payload lengths by regular file path. Each qualifying path contributes separately. The declaration is neither a transfer nor a check of payload existence. Preserve the independent measurement of the pointer blob. No permission to retrieve an external object follows.

**Check.** Two paths to the same 130-byte pointer declaring 2,048 bytes each give 260 stored bytes and 4,096 declared bytes. The two quantities cannot be combined into an observed storage bill or used as proof of two distinct payloads.

**3.2.** `W-POINTER-ACCEPTANCE` **Proposed.** Apply the following bounded version-one recognition policy equally in both Git object formats.

- Fewer than 1,024 bytes, no carriage return or NUL, final LF. The first line consists of `version`, one ASCII space, and the canonical lowercase HTTPS identifier with host `git-lfs.github.com` and path `/spec/v1`, without credentials, port, query, fragment or extra slash.
- Each further line consists of a unique nonempty key of lowercase ASCII letters, digits, dot or hyphen, one ASCII space and a nonempty value that does not begin with a space. The initial version key cannot recur.
- Require `oid` with the prefix `sha256:` and exactly 64 lowercase hexadecimal digits, and `size` in unsigned canonical decimal from zero through 2⁶³ − 1. No leading zero except for zero itself.
- Reserve every key starting with `ext-` for an extension. Require one or more ASCII decimal digits immediately after that prefix, a hyphen and a nonempty suffix of allowed key characters. Require distinct numeric priorities and the same digest syntax for extension values. A malformed extension disqualifies the entire declaration. Well-formed additional fields outside the reserved prefix have no effect on the amount.

**Check.** With inspection enabled and complete, an otherwise valid declaration of 100 bytes containing `ext-x-a` and a syntactically valid digest contributes zero declared bytes. Replace the key with `ext-1-a` at an unused priority or `other-x-a` and the declaration contributes 100. A valid 1,023-byte record qualifies. A 1,024-byte record, a size of `01` or two priorities spelled 1 and 01 cannot qualify. More permissive recognition could follow other producer variants while changing which declarations enter the aggregate. Extend this policy only with an explicit compatibility test and a distinct measurement edition for changed outcomes.

## 4. Empty and incomplete work

**4.1.** `W-STOCK-COVERAGE` **Proposed.** Distinguish enumeration of entries, file detail, known sizes, text eligibility and regular paths inspected for declarations. For enabled inspection, a known disqualifying size or a completely inspected nonpointer gives no declaration and contributes measured zero. A missing size or contents that leave qualification possible keep that path unresolved. A known valid declaration of zero also contributes zero. The sum alone cannot distinguish the two cases. Incomplete enumeration leaves unbounded missing entries even if every returned file was measured.

**Check.** A known size of 2,000 bytes rules out a qualifying pointer even if the blob is unreadable. A missing 120-byte blob leaves that decision open. Requiring all bytes in both cases would spend resources without changing the first result. Revisit the shortcut if the size ceiling or target recognition policy changes.

**4.2.** `W-STOCK-EMPTY` **Proposed.** For a complete population with no blob paths, return zero files, zero stored blob bytes and zero for enabled text and pointer measures. Within a nonempty blob population report an enabled specialized measure as inapplicable if no path is eligible or unresolved for that measure. Disabled text remains unmeasured. Pointer inspection outside the selected mode is inapplicable. Neither case establishes a measured amount. A remaining unresolved candidate prevents a claim of inapplicability.

**Check.** A tree containing only a submodule reference has zero files. A tree with one symlink has one file and no eligible pointer or text file. A regular file recognized as binary is outside text but can still be assessed for a pointer declaration. A uniform zero for every empty eligibility set would simplify summation while concealing that difference. A separately labeled derived sum can define its own empty-set convention without rewriting coverage.
