# GitHub Observatory — Functional Model for Complete, Compact Daily Collection

**Date:** 2026-12-02  
**Status:** Research proposal; collection semantics and implementation changes remain proposed.  
**Scope:** Repository discovery, canonical Git activity, material composition, file sizes, GitHub snapshots, audience observations, collection quality, and historical recovery.  
**Evaluation baseline:** `main@624e0cadc94bb3481bb41550a44cf2c4503a0a03`.  
**Companion:** [Technical architecture](./GitHub_Observatory_Collection_Technical_Architecture_2026-12-02.md).

GitHub Observatory should become a compact statistical evidence system for the quantitative evolution of software, documents, research, knowledge, and data. Its durable foundation should be one portfolio-wide CSV partition per completed UTC day, containing jointly classified observations with explicit measurement methods, times, and coverage. Detailed source material should exist only during processing. This document proposes that functional model; it does not declare that the target collector already exists.

The governing idea is **rich temporary observation, sufficient permanent statistics, explicit limits on interpretation**. This document owns purposes, concepts, measurement meanings, aggregation rules, priorities, and completion conditions. The companion owns field names, algorithms, modules, physical layouts, publication mechanics, and verification. Their cross-references intentionally replace duplicate specifications.

## Contents

1. Recommended decisions — the proposed destination and its essential commitments.
2. The collection product and its limits — the meaning of universal coverage.
3. Observation families — state, change, composition, attention, and quality.
4. Repository identity and observation universe — discovery and lifecycle.
5. Time and historical truth — dates, snapshots, revisions, and cutoffs.
6. Canonical history and merge semantics — what counts as activity.
7. File operations and distinct paths — event meanings and counting boundaries.
8. File weight, text volume, and content measurement — bytes, kilobytes, lines, and LFS.
9. Joint classification — formats, languages, material roles, and origin.
10. Attribution across changed classifications — old and new sides of an operation.
11. The daily information product — grains, row types, and sparse representation.
12. Coverage and confidence in numbers — exact values, partial results, and missing evidence.
13. Permitted aggregation — the mathematical contract for future consumers.
14. Incremental collection and corrections — efficiency without invalid arithmetic.
15. The daily operating procedure — collection, validation, and publication.
16. Historical reconstruction — recoverable and irrecoverable information.
17. Audience observations — daily Traffic and rolling discovery snapshots.
18. Repository grouping — analytical classification without rewriting facts.
19. Publication and privacy — compact public evidence and transient private detail.
20. Optimization and resource budgets — where work can be avoided safely.
21. Delivery stages and completion conditions — when collection is ready.
22. Explicit limits and architectural decisions — what the foundation can promise.
23. External sources — provider facts supporting particular measurement boundaries.

## 1. Recommended decisions

| Code | Proposed decision | Functional consequence |
| --- | --- | --- |
| FC-01 | Store one completed UTC day in one portfolio-wide CSV. | Repository count and material diversity increase rows, rather than multiplying daily files. |
| FC-02 | Retain joint material coordinates. | Format × language × role × origin intersections remain available. |
| FC-03 | Separate event flows, observed stocks, and rolling windows. | Consumers can choose a valid aggregation for each measurement. |
| FC-04 | Measure file weight in integer bytes. | Decimal kB and binary KiB remain exact derived presentations. |
| FC-05 | Preserve the current canonical-reachability interpretation of Git activity. | Old dates may be revised after merges and history rewrites. |
| FC-06 | Count ordinary-commit and merge-first-parent changes separately. | Integrated changes are never silently added twice to a primary work-volume series. |
| FC-07 | Make coverage part of the observation. | A known subtotal cannot masquerade as an exact complete total. |
| FC-08 | Rebuild affected repository-days after historical changes. | Daily distinct-path counts remain valid without retaining path identities. |
| FC-09 | Keep no permanent file, patch, or commit-event ledger. | Storage remains statistical; exact replay depends on source availability. |
| FC-10 | Preserve existing GitHub metadata, language, and audience observations with their own meanings. | The new material model expands evidence rather than discarding existing useful families. |
| FC-11 | Use API-first collection and an explicitly bounded exactness escalation. | Large changes receive truthful partial coverage unless an approved exact source can complete them. |
| FC-12 | Finish the collection foundation before visualizations and productivity models. | Later consumers reuse a stable measurement contract. |

These are recommended research decisions. Adopting them into the product requires changes to its current semantic and implementation owners. Creating these two research documents alone changes neither stored data nor collector behavior.

## 2. The collection product and its limits

### 2.1. Universal means a common quantitative model for the actual portfolio

The model must work for a software platform, a statistical data corpus, a maintained knowledge base, a methodology, an investment project, a profile repository, and an automated collection system. A programming-only model would fail this requirement. Markdown can be research or data; Python can implement a product or automate imports; JSON can be configuration or a contractual schema.

Universality has three concrete meanings:

| Code | Required universality | Boundary |
| --- | --- | --- |
| U-01 | Every discovered repository has stable identity and explicit observation status. | Visibility and permissions limit what the credential can discover. |
| U-02 | Every observed tracked material enters the same classification and measurement system. | Unsupported classification becomes `unknown`, with measured volume retained. |
| U-03 | Different consumers reuse the same primary quantities. | Consumers remain bound by the retained grain and aggregation rules. |

Universality does not imply storing every GitHub object, every version of every file, or every conceivable metric. The foundation is complete when it covers the known material and measurement variants and truthfully represents source limits.

### 2.2. The source boundary remains deliberate

The primary domain is the canonical Git content and activity of automatically discovered repositories, together with already useful GitHub state and audience observations. Untracked local files, ignored files, unreachable temporary work, external databases, and content behind submodule or LFS references are outside the ordinary Git-tree total.

The collector stores evidence. Rankings, investment judgments, developer efficiency, inferred human effort, inferred AI contribution, token estimates, monetary estimates, and quality scores belong to later analytical work. The quantity of modified text is observable; its intellectual value requires another model.

Issues, pull requests, releases, Actions, deployments, and dependency analysis are recognized adjacent families. They receive no empty universal framework now. Add a family only when its metrics, source, grain, privacy, and lifecycle are separately specified. Reading workflow metadata is also distinct from launching workflows.

## 3. Observation families

| Code | Family | Question answered | Example | Temporal nature |
| --- | --- | --- | --- | --- |
| O-STATE | Repository state | What does GitHub report at observation time? | Stars, repository storage, canonical commit total | Observed snapshot |
| O-STOCK | Material stock | What exists in one pinned canonical Git tree? | File count and bytes by material role | Snapshot at a specific source state |
| O-FLOW | Commit activity | What changes occur in reachable commits assigned to this date? | Added lines, deletions, operation occurrences | Revisable event-day flow |
| O-COMP | Composition | How is measured stock or flow distributed? | Research Markdown versus implementation Python | Dimensions of stock or flow |
| O-ATTN | Audience | What attention does GitHub expose? | Daily views and clones, rolling top referrers | Daily source buckets or rolling snapshots |
| O-QUAL | Measurement quality | Which quantities can be relied on? | Known file statistics, source failures, coverage | Observation metadata |

Composition is primarily a set of coordinates, not another parallel numerical database. The same joint rows answer totals by format, role, language, or their intersection.

### 3.1. Event flow and state difference answer different questions

If a document is created, repeatedly edited, and deleted within one day, the end stock can be zero while activity is substantial. Summing edits records that sequence. Comparing two endpoint trees records its surviving effect. Both are legitimate measurements.

The foundation preserves activity and observed stock. Differences between two comparable stock observations can be calculated later. Exact endpoint file operations or content diffs require replay of those two source states; they cannot be reconstructed from aggregate stock numbers alone. An exact historic end-of-day tree is a separate reconstruction policy, not an automatic interpretation of an after-midnight observation.

## 4. Repository identity and observation universe

### 4.1. Stable identity owns continuity

The GitHub repository ID owns identity. Owner/name, description, visibility, archive state, and grouping are observed attributes. Renaming a repository preserves continuity; deleting and recreating the same name creates a new identity.

Automatic discovery remains normal operation. A manual allow-list must not become the ordinary source of portfolio membership. Archive and fork states are retained rather than used as silent exclusions. A fork is a distinct repository: identical content across repositories is counted once per repository, unless a downstream consumer explicitly chooses another portfolio definition.

### 4.2. Discovery has a coverage boundary

A fully paginated credential-visible scan is complete for that credential's accessible universe. It does not prove that the credential can see every repository owned by the account. A previously observed repository that disappears can have been deleted, transferred, hidden, or excluded by changed token permissions. A 404 also fails to distinguish these causes [S-08].

The model therefore distinguishes:

| Code | Universe condition | Required representation |
| --- | --- | --- |
| R-01 | Discovered and accessible | Normal observation row. |
| R-02 | Known repository absent from a complete accessible scan | Retain identity and last-seen information; mark absence and uncertain cause. |
| R-03 | Discovery failed or pagination incomplete | Preserve the prior universe and mark discovery partial; do not mark omitted repositories absent. |
| R-04 | No canonical commit exists and emptiness is positively confirmed | Exact zero Git stock and canonical commits. |
| R-05 | Canonical-head lookup failed or returned ambiguous authorization data | Unknown Git state, rather than empty repository. |
| R-06 | Repository not yet created on a historical day | Explicit lifecycle exclusion from that day's denominator. |

One repository summary row is expected for each repository in the applicable daily observation universe, including confirmed inactive repositories. Historical discovery time is evidence about when Observatory learned of an identity; it is not the repository's creation time or proof of historical portfolio membership.

## 5. Time and historical truth

### 5.1. UTC remains the canonical collection calendar

A day is the half-open interval `[00:00:00 UTC, next 00:00:00 UTC)`. The ordinary run targets the latest fully closed UTC day. The existing 02:00 UTC schedule is an operational target. Actual execution can happen later, and collection must retain actual times.

For user-facing local displays, consumers may show Moscow time. Exact Moscow-calendar daily activity cannot be recovered from UTC-only daily aggregates: that would require hourly evidence or source replay. A time-zone display conversion must not be presented as a re-bucketing of events.

### 5.2. Six temporal meanings remain distinct

| Code | Meaning | Example |
| --- | --- | --- |
| T-01 | Partition day | File holding the 1 December daily product. |
| T-02 | Event day | UTC date of a Git committer timestamp or a source Traffic bucket. |
| T-03 | Observation interval | Actual request start/end, including paginated source reads. |
| T-04 | Source state | Pinned canonical commit/tree used to measure stock and history. |
| T-05 | Data cutoff | Upper exclusive event boundary admitted by the run. |
| T-06 | Publication/revision time | When a replacement observation became available. |

The daily file is a physical partition, not a claim that every row describes midnight on its filename date. For example, a 1 December file can contain 1 December activity plus a stock observed at 05:12 UTC on 2 December. The stock must expose that actual time and be labeled as an observed-head snapshot. It must not be called the exact 1 December closing stock.

Metadata, languages, and Traffic can come from different source requests. A common run timestamp identifies an execution; it cannot substitute for every family's observation time. A repository total of canonical commits at the pinned head can include commits dated after the activity cutoff. Its snapshot meaning must survive this difference.

### 5.3. Current canonical history is revisable evidence

Git activity is attributed to each reachable commit's committer timestamp. It is not attributed to the time of push, merge, first observation, or publication. Newly reachable old commits revise old days; rewritten-away commits can disappear from the canonical retrospective.

Future-dated commits remain outside a closed-day activity series until their dates become eligible. The same head can therefore produce a newly eligible day later. An unchanged head is insufficient to conclude that no daily processing is needed.

A long-term record of when each commit first became reachable would require additional retained event evidence. That is outside the compact daily foundation. Historical reports use a declared canonical revision rather than implying an immutable account of all work ever observed.

## 6. Canonical history and merge semantics

### 6.1. Commit membership and diff basis are separate decisions

Commit membership is all distinct commits reachable from one internally resolved canonical head. Branch names remain resolution details, absent from observation dimensions. Traversal must deduplicate commits by identity and pin the head for the complete pass.

The following measurement policy is recommended:

| Code | Commit kind | Count | File-change basis | Interpretation |
| --- | --- | --- | --- | --- |
| H-ROOT | No parents | Included in all and non-merge totals | Empty tree to root | Initial tracked material in this history. |
| H-ORD | One parent | Included in all and non-merge totals | Parent to commit | Ordinary committed changes. |
| H-MERGE | Two or more parents | Included in all and merge totals | First parent to merge result, separately | Material integrated into the first-parent state, including any merge-result changes. |

The primary ordinary-change series combines H-ROOT and H-ORD. The merge series remains separately filterable. Summing these two series is permitted only as an explicitly named sum of both diff families, never as unique work or unique content produced.

First-parent traversal would exclude other reachable commits. It is therefore a different membership policy, not a substitute for separating merge diffs. Git's first-parent and merge-diff controls support different questions [S-03, S-04].

### 6.2. Merge-only changes and duplicated integration remain visible

A merge result can include conflict resolutions absent from ordinary commits. Excluding merges entirely loses those changes. Conversely, its first-parent diff can include the full side-branch integration already represented in ordinary commits. The separate merge series preserves visibility without claiming exact isolation of conflict-resolution effort.

Octopus merges follow the same first-parent convention. A squash merge appears as an ordinary commit in canonical history; the source branch's unreachable commits are outside the observed canonical graph. Cherry-picked commits with different identities are distinct commits. These cases show why Git change volume cannot equal unique intellectual effort.

Provider aggregate statistics are useful cross-checks. Their exact merge and file-operation conventions must be validated before using them as replacements for the selected file-level measurement method. Parent count alone does not establish a file diff.

## 7. File operations and distinct paths

### 7.1. Count occurrences rather than invented file identities

| Code | Operation | Functional meaning |
| --- | --- | --- |
| A | Added | A tracked path is introduced in the chosen diff. |
| M | Modified | Content or relevant tracked attributes of an existing entry change. |
| D | Deleted | A tracked path is removed. |
| R | Renamed | The selected source method detects a move or rename. |
| C | Copied | The selected source method positively detects a copy. |
| T | Type changed | Git entry kind changes, subject to method support. |
| U | Other/unknown operation | An observed change cannot be assigned a supported operation. |

One occurrence belongs to one selected commit diff. A path modified ten times in ten commits contributes ten occurrences. Creation followed by deletion contributes one A and one D even if no file survives the day.

Rename/copy detection depends on the source method and similarity policy [S-03]. A detector being disabled does not prove no real-world copying occurred. A method can have an exact zero detected copies while copy detection itself is explicitly out of scope. The model must preserve this capability distinction rather than advertising absolute file histories.

Mode-only changes and executable-bit changes can have zero textual churn and nonzero occurrences. A symlink-target change is a change to the stored link text. Submodule updates change a gitlink reference rather than the contents of another repository. Such entries must not be expanded into ordinary file contents.

### 7.2. Unique changed paths have a narrow, useful meaning

Define the primary path of an occurrence as the destination path for A, M, R, C, and T, and the source path for D. The daily distinct count is the size of the set of primary paths touched under that rule. A rename contributes its destination once to this count; old and new endpoint counts are a different optional metric.

This is path distinctness, not persistent file identity. Delete/recreate at one path, rename chains, and case-only renames remain governed by exact path bytes and the selected case-sensitive Git semantics. File-system case folding must not alter source identity.

Distinct paths must be calculated independently at repository-day and material-bucket level. The same path can change role or format within a day and appear in multiple buckets. Consequently, summing bucket distincts can exceed repository distincts. A period sum is **path-days**, not unique files over the period.

## 8. File weight, text volume, and content measurement

### 8.1. File size is a required primary observation

The core must measure the byte size of tracked blob entries at the pinned stock tree and preserve corresponding aggregate sizes by joint material category. Per-file sizes are temporary inputs; their classified sums are permanent observations.

| Code | Quantity | Meaning | Core priority |
| --- | --- | --- | --- |
| B-STOCK | Tracked blob bytes present | Sum of source blob sizes over included paths | Required |
| B-BEFORE | File endpoint bytes before changes | Sum of old blob sizes over applicable operation occurrences | Required when endpoint enumeration is complete |
| B-AFTER | File endpoint bytes after changes | Sum of new blob sizes over applicable operation occurrences | Required when endpoint enumeration is complete |
| B-REPO | GitHub repository storage quantity | Provider-reported repository `size`, retaining its reported unit | Preserve |
| B-LFS | Declared LFS payload bytes | Sizes declared by validated pointer contents | Additional bounded capability |
| B-TEXT | Added/deleted text bytes | Exact changed text spans under a defined diff method | Additional content measurement |

The Git tree exposes blob sizes and entry kinds [S-01]. If two paths reference one blob, both contribute to logical material volume. This measures files present at paths, not deduplicated object storage, compression, network transfer, or disk blocks.

The raw canonical unit is an integer byte. Presentations use explicit labels:

\[
\mathrm{kB}=\frac{\mathrm{bytes}}{1000},\qquad
\mathrm{KiB}=\frac{\mathrm{bytes}}{1024}.
\]

For example, 2,048 bytes is 2.048 kB or 2 KiB. No rounded kilobyte column is stored beside the byte source merely to make display easier. GitHub's reported repository storage field remains separately named; its number must never be treated as the sum of current file sizes.

### 8.2. Endpoint bytes are not changed-content bytes

Editing one line in a 10 MB CSV can yield approximately 10 MB before and after the operation. Those endpoints describe the scale of affected files. They do not mean 20 MB of content was rewritten, uploaded, or generated.

Summing endpoints across commits intentionally repeats a file each time it changes. Their difference is the sum of selected endpoint size deltas. It need not equal a daily stock difference over a reachable DAG or under different observation times. For added files, the old endpoint contributes known zero; for deleted files, the new endpoint contributes known zero. Unknown endpoint resolution is distinct from these structural zeros.

### 8.3. Special Git entries have explicit inclusion rules

| Code | Entry/material | Required interpretation |
| --- | --- | --- |
| E-REG | Regular or executable blob | Count one file and its source bytes. |
| E-SYM | Symlink blob | Count separately by entry kind; include stored link-text bytes, without dereferencing. |
| E-SUB | Gitlink/submodule | Count as a submodule reference; embedded repository files and bytes are outside the stock. |
| E-TREE | Tree/directory | Count directory entries if collected, excluding the root; no blob bytes. |
| E-LFS | LFS pointer blob | Include pointer bytes in Git stock; payload quantity remains separate. |
| E-ARC | Archive or Office container | Count outer tracked file bytes; embedded entries require another explicit measurement family. |

LFS stores pointers in Git rather than payloads [S-07]. Pointer text changes do not measure payload lines. A matching attribute pattern alone does not validate a pointer or prove a payload exists. Validated declared payload sizes can be measured without downloading payload bodies; coverage must state which candidates were inspected.

### 8.4. Lines and characters require a declared method

Added/deleted lines are high-priority change metrics. Binary entries have no applicable textual line count. Missing or truncated patches do not establish that a file is binary. A method must distinguish known text with zero line edits, known binary, unknown text eligibility, and unavailable line statistics.

Text-stock line counts, characters, and changed text bytes are a subsequent bounded capability. A reproducible definition should specify encoding acceptance, BOM handling, newline treatment, and a final unterminated line. A practical text-stock line rule is LF delimiters plus one final line when nonempty content lacks a trailing LF; empty text has zero lines. It is a declared physical-text measure, not semantic code statements or parsed data rows.

Unicode character counts must identify code points rather than UTF-8 bytes or visual graphemes. Unsupported encodings remain unmeasured unless an explicit decoder is added. A physical CSV line is not necessarily a logical record, and a notebook file's JSON diff is not a count of edited code-cell lines. Minification, formatting, generated data, and line-ending changes can dominate line counts.

Characters and exact changed text bytes require complete source changes or a complete normalized diff, not estimates from visible patch snippets. They must never block the cheaper, required stock-byte and supported line-statistics collection.

## 9. Joint classification

### 9.1. Coordinates express independent meanings

| Code | Coordinate | Meaning | Examples |
| --- | --- | --- | --- |
| K-EXT | Extension | Normalized filename suffix under a declared rule | `py`, `md`, `tar.gz`, extensionless |
| K-FMT | Format | Syntactic/container family | Python source, Markdown, CSV, archive, image |
| K-LANG | Language/syntax | The recognized material language | Python, SQL, Markdown, JSON, not applicable, unknown |
| K-ROLE | Material role | Functional purpose | Implementation, research, data |
| K-ORIGIN | Material origin | Declared/recognized provenance | First-party, generated, vendored, imported, unknown |
| K-ENTRY | Git entry kind | What Git stores | Regular blob, symlink, gitlink |
| K-CONTENT | Content kind | Measured or declared text/binary eligibility | Text, binary, unknown |

Each included entry receives one value on each applicable coordinate. The collector does not attach multiple roles that would multiply a file's weight. A mixed document receives a deterministic primary role or unknown; exact internal topic or code-block allocations require a separate model. A format-family label, such as structured text or Office container, can be derived from the versioned format dictionary; it need not duplicate the stored joint key.

Format, syntax, role, and origin are independent classification axes. Origin properties can overlap in reality. To retain one additive origin coordinate, the proposed operational precedence is positively identified `generated`, then `vendored`, then `imported`, then explicitly established `first_party`, otherwise `unknown`. A higher-priority property wins; secondary provenance is intentionally not recoverable from that one label. `generated` describes an artifact property, not the actor who authored a commit. Imported data can be mechanically transformed; first-party code can be AI-assisted; authorship cannot be inferred reliably from these material categories.

### 9.2. The material-role vocabulary remains finite

| Code | Role | Included purpose |
| --- | --- | --- |
| M-IMP | `implementation` | Product implementation and substantive software behavior. |
| M-TST | `tests` | Tests, fixtures where governed by test context, and verification. |
| M-DOC | `documentation` | Explanatory material for users and maintainers. |
| M-SPC | `specification` | Schemas, interfaces, contracts, requirements, and standards. |
| M-RES | `research` | Investigations, design analysis, and experimental studies. |
| M-KNW | `knowledge` | Maintained knowledge and methodological corpora. |
| M-DAT | `data` | Observed, imported, generated, or curated information arrays. |
| M-CFG | `configuration` | Runtime and tooling configuration. |
| M-AUT | `automation` | Collection, scheduled operations, workflow and process automation. |
| M-BLD | `build` | Building, packaging, and distribution. |
| M-AST | `assets` | Images, audiovisual resources, and other presentation assets. |
| M-OTH | `other` | A known purpose outside the declared substantive categories. |
| M-UNK | `unknown` | Insufficient evidence to assign purpose. |

`other` is a positive classification; `unknown` is a lack of determination. Neither should be a silent repository-wide default. The unclassified byte and change volume should remain measurable so that classification quality can be improved where it matters.

### 9.3. Rules should be deterministic and economical

Use common rules for established names, suffixes, and directory contexts, plus narrowly scoped repository-specific rules where actual meanings differ. Specific semantic rules precede broad defaults. A data repository must not cause every Markdown file, including its README, to become data automatically.

Extensionless names, dotfiles, compound suffixes, upper-case suffixes, ambiguous languages, and text formats with binary-looking extensions need explicit handling. Filename extension is evidence about format; it is insufficient proof of physical encoding or content kind.

Optional bounded reads can resolve a shebang, attributes, or validated pointer. Content-derived classification increases source access and cost; rules must say when it is required. Treat attributes as data and do not execute external filters or helpers. Never run repository code to classify it.

Each release of the classification rules has a version/fingerprint. A rule change can revise historical material distribution even if raw Git content has not changed. Reclassification requires source replay because aggregated rows cannot be redistributed accurately after their path evidence has been discarded.

### 9.4. GitHub languages retain their separate meaning

GitHub language byte totals are provider observations. Linguist applies its own categories and exclusions and can lag repository changes [S-06]. They neither partition the entire tracked corpus nor allocate changes to individual files. Preserve them as separate observations rather than forcing Observatory material totals to reconcile with them.

## 10. Attribution across changed classifications

An occurrence can move between roles, formats, or origins. Keeping only one endpoint's classification would lose information about what was removed or introduced. The following rules resolve the issue without storing file identities.

| Code | Metric | Attribution rule |
| --- | --- | --- |
| A-OP | Operation occurrences | Destination classification, except deletion uses source classification. |
| A-DEL | Deleted lines, characters, and old endpoint bytes | Source-side classification. |
| A-ADD | Added lines, characters, and new endpoint bytes | Destination-side classification. |
| A-UNI | Bucket unique primary paths | Same primary-path rule as occurrences. |
| A-STK | Stock files and bytes | Classification in the pinned stock tree. |

A pure rename from documentation to research therefore records one rename in research, source endpoint bytes in documentation, destination endpoint bytes in research, and no content additions/deletions when the selected diff reports none. A bucket can legitimately contain directional bytes or deleted lines with zero primary operation occurrences. Validation must allow this.

For a source method that exposes only destination context and cannot resolve the old endpoint, old-side classification remains unknown. Using the destination class for every deletion would produce convenient but semantically incorrect intersections.

The joint table can answer how much data, code, or research was added/deleted. It cannot answer exact role-to-role transfer matrices once before/after pair identities have been discarded. That is an intentional boundary rather than a missing join to be reconstructed heuristically.

## 11. The daily information product

### 11.1. One physical partition can contain several declared grains

The core has a repository summary level and jointly classified material detail. Material flows and material stocks have different temporal meanings. Existing language and rolling audience observations have other grains. The proposed CSV consequently uses six explicit record types:

| Code | Record type | One row means |
| --- | --- | --- |
| D-REP | `repository` | One repository's daily summary, source statuses, observed metadata, and daily audience buckets. |
| D-FLOW | `material_flow` | One repository-day × history kind × joint material tuple. |
| D-STK | `material_stock` | One repository's selected observed tree × joint material tuple attached to the daily product. |
| D-LANG | `github_language` | One source language's reported byte value at its observation. |
| D-REF | `traffic_referrer` | One public top-referrer item in one selected rolling observation. |
| D-PATH | `traffic_path` | One public popular-path item in one selected rolling observation. |

The six tags prevent semantic overloading of two loosely defined row types. They do not create six parallel databases. All daily observations still occupy the same day file, and each metric has one authoritative grain. Adding future record types requires a concrete family contract rather than a generic property/value escape hatch.

Repository control totals and material details intentionally overlap for reconciliation. Consumers select one level; summing both doubles the data. A field applicable to another row type is blank and inapplicable, not zero.

### 11.2. Joint storage preserves useful intersections

Store the tuple rather than separate totals by language, format, and role. A Python test, Python implementation, and imported Markdown data remain distinguishable. Independent marginal tables would lose those intersections permanently.

Avoid all possible zero combinations. Material rows exist for observed stock, measured changes, or an explicitly needed coverage result. A repository with no activity still has its repository row and, when measured, stock rows. Absence of a material tuple means zero only when the relevant family is complete and its representation is declared exhaustive; otherwise it is unknown.

### 11.3. The file-count benefit remains real

The number of permanent data files grows by approximately 365 or 366 per year, excluding compact registry and operational partitions. The number of rows depends on observed material combinations, merge series, provider languages, and allowed rolling items. It does not grow in direct proportion to every changed path.

This is an output-size benefit, not a promise of constant collection cost. Ten thousand changed Markdown files can produce a few aggregate rows while still requiring ten thousand transient file observations.

## 12. Coverage and confidence in numbers

### 12.1. Availability, completeness, and activity are separate axes

| Code | Axis | Representative states |
| --- | --- | --- |
| Q-AV | Source availability | Available, unavailable, not observed, intentionally not collected. |
| Q-CO | Coverage | Complete, partial, unknown. |
| Q-AC | Confirmed activity | Activity present, confirmed none, undetermined. |
| Q-ME | Measurement applicability | Applicable, inapplicable, unsupported by this profile. |

`no_activity` is a conclusion from a complete observation, not an alternative to completeness. A repository can have complete activity observation with zero commits, partial stock classification, and unavailable Traffic simultaneously. One all-purpose status string cannot represent this adequately.

The technical contract may encode these axes in a compact finite status vocabulary, but it must preserve the distinctions.

### 12.2. Known sums need their denominators

For each required family, retain enough evidence to distinguish expected work from obtained work: expected and processed commits, enumerated changes, known and unknown line-statistics occurrences, endpoint sizes measured, complete stock entries, and classification-unknown counts or bytes.

An expected number can itself be unknown. It must not be filled from the number already returned and then used as proof of full coverage. A successful capped endpoint is still capped. If a family is only partly observed, either expose an explicitly named known subtotal with coverage, or leave its exact-total field unknown; never present the subtotal as the total.

Classification unknown is different from enumeration unknown. Complete enumeration with unknown roles still provides an exact total file count and byte volume. Conversely, perfect classification of a truncated list does not make the repository complete.

### 12.3. Quality is preserved through corrections and failures

An unsuccessful refresh must not overwrite previously valid facts with zeroes or partial values. Retained last-good facts keep their source time and revision, while the latest attempt records failure and freshness. A report must be able to see both. Completeness and currency are independent: after a graph or method change, complete prior-revision facts remain historical evidence and are explicitly stale for the new requested basis. They must never stand in for complete current-canonical measurements. Dirty dates still awaiting replay receive visible stale/pending status, even when their old numbers are retained.

A repository-day with one missing commit cannot publish exact repository-wide distinct paths because the missing commit might touch any path. Known line sums may remain useful as lower bounds, while unique-path completeness stays partial. The collector should not manufacture precision from the independence of unrelated families.

## 13. Permitted aggregation

The foundation supports broad analysis because its arithmetic is specified, not because every column can be summed.

| Code | Quantity | Across days | Across disjoint material buckets | Across repositories |
| --- | --- | --- | --- | --- |
| G-ADD | Commit counts | Sum under a consistent canonical revision | Unallocated; use repository rows | Sum repository commit occurrences; shared commits can repeat across forks |
| G-OPS | File-operation occurrences | Sum within a declared history/diff policy | Sum primary operation allocation | Sum repository occurrences |
| G-LINE | Added/deleted lines and text bytes | Sum comparable known/complete quantities | Sum directional allocation | Sum repository quantities |
| G-END | Endpoint file bytes | Sum as repeated affected-file volume | Sum old/new allocations separately | Sum, retaining the endpoint interpretation |
| G-PATH | Daily unique primary paths | Sum only as path-days | Not generally additive | Sum as repository-scoped path counts, not content uniqueness |
| G-STOCK | File count and bytes present | Select/as-of, difference, or time-weighted calculation | Sum at the same source state | Sum selected repository snapshots with freshness/skew disclosed |
| G-AUD | Daily views/clones | Sum daily source counts | No material allocation | Sum observations |
| G-UNIQ | Daily audience uniques | Not exact period uniques | No material allocation | Not portfolio-unique people |
| G-ROLL | Rolling referrers/popular paths | Select observations; no window summation | No inferred referrer-to-path join | Compare cautiously under same window semantics |
| G-RATE | Shares, growth, churn, ratios | Recalculate from suitable primitives | Recalculate | Recalculate with valid denominators |

### 13.1. Version compatibility is part of aggregation

An identical column name is insufficient. Source method, merge policy, rename/copy detection, classification version, text method, and temporal basis can change the meaning. Consumers must select compatible evidence, report a discontinuity, or request replay under one method.

Summing partial numbers can provide a labeled known subtotal. It cannot provide an exact total unless coverage for the requested universe is complete. A ratio with an incomplete denominator requires an explicit analytical convention rather than silent calculation.

### 13.2. Weekly and annual products remain derived

No permanent weekly, monthly, quarterly, annual, or sector-total canonical tables are required. A reader selects daily partitions spanning the requested dates, validates expected days and repository coverage, filters row types and measurement profiles, and applies the proper operator. File count and byte sum support average file size at one snapshot; medians, percentiles, size histograms, largest-file listings, and per-file size histories are outside the retained sufficient statistics and require source replay or a separately justified extension.

A range crossing December and January works by dates rather than hard-coded year names. Leap years and missing files must be handled explicitly. A missing day is missing evidence, not an inactive day.

### 13.3. Stock comparisons need matching source semantics

Comparing a Monday observation at 02:05 with a Tuesday observation at 18:20 measures that interval, not two exact midnight closes. A portfolio stock assembled from different repository times is an observed portfolio with time skew. Such a view remains useful when the selected times and maximum permitted staleness are explicit.

Raw total bytes and classified stock can reconcile within one pinned tree. GitHub storage and language totals need not reconcile with them. A sum of every non-merge diff in a branching graph also need not equal a stock delta. These are different source quantities.

## 14. Incremental collection and corrections

### 14.1. Small checkpoints can avoid large repeated detail reads

The desired economy is to avoid fetching complete file details for unchanged history every day. Retain a protected checkpoint per repository with the last published canonical head, cutoff, method/classifier versions, and outstanding repair scope. It is service state, not a new public history ledger.

Use transient old/new reachability analysis to identify days whose commit membership changed. Then rebuild every affected repository-day from the newly pinned canonical graph. Fully reprocessing an affected day avoids incorrect distinct-path arithmetic and handles cross-category changes.

### 14.2. Historical correctness places a limit on optimization

| Code | Situation | Required behavior |
| --- | --- | --- |
| I-SAME | Same head and same methods | Reuse validated history facts; still close newly elapsed eligible days, retry partials, refresh observed families. |
| I-FF | New reachable history with proved ancestry | Determine the full newly reachable set, including old-dated side-branch commits; rebuild affected days. |
| I-DIV | Rewritten or divergent history | Determine added and removed membership, or rebuild the complete current reachable date domain. |
| I-LOST | Missing checkpoint or unavailable old head | Reconcile against current history and stored day keys; clear disappeared flow partitions explicitly. |
| I-CLS | Classification/method change | Replay affected source evidence; do not algebraically redistribute old aggregate buckets. |
| I-PART | Previous incomplete processing | Retry missing/affected repository-days without treating the checkpoint as complete. |

The implementation must not stop at the first old-dated commit, at one encounter of the old head, or after a fixed look-back window and call the result exact. Git topology and timestamps are different orderings [S-04].

Without a permanent per-commit ledger, graph membership discovery may still involve complete metadata passes. This is acceptable: avoiding repeated expensive file-detail reads gives substantial value while preserving compact state. A promise that every historical commit is read exactly once would conflict with replay after rewrites, method changes, and checkpoint loss.

### 14.3. Flow corrections must preserve independent observations

Rebuilding 1 December activity on 10 December must not replace its original stock snapshot, language observation, or expired Traffic evidence with 10 December values. Only the affected observation families are replaced. A later source revision can correct old flow, while old observed snapshots retain their actual times.

Publication is a replacement of the canonical partition, not an adjacent `v2`, `fixed`, or duplicate day file. Git provides file revision history; the data directory retains one selected daily product. Service metadata records which operation replaced which family.

## 15. The daily operating procedure

| Code | Stage | Required outcome |
| --- | --- | --- |
| P-01 | Establish run identity, target date, deadline, and budgets | One explicit execution and event cutoff. |
| P-02 | Discover the accessible universe completely | Stable identity set with discovery coverage. |
| P-03 | Resolve and pin each repository source state | Consistent Git history and tree basis. |
| P-04 | Determine dirty and newly eligible repository-days | Explicit replacement scope. |
| P-05 | Enumerate temporary history/file evidence | Complete or explicitly partial source facts. |
| P-06 | Classify both operation endpoints and stock entries | Versioned joint coordinates. |
| P-07 | Aggregate stock, flows, and existing provider families | One measurement owner per grain. |
| P-08 | Validate invariants and publication boundaries | Exactness, reconciliation, temporal, and privacy checks. |
| P-09 | Stage and publish all affected daily files consistently | Durable accepted observation revision. |
| P-10 | Advance recoverable checkpoints and clean temporary detail | No checkpoint ahead of published facts. |

Source-family failures remain isolated. A failure to obtain popular paths must not discard successful clone counts; a binary file must not invalidate an otherwise complete tree-size observation. Required-family failures produce an explicit degraded or failed run outcome.

Ordinary collection has priority over expensive historical backfill because Traffic has a short recovery window. Backfill processes bounded chunks and can yield to routine collection. Both share safe publication semantics and exclusive write coordination.

## 16. Historical reconstruction

| Code | Historical quantity | Supportable reconstruction | Limit |
| --- | --- | --- | --- |
| BF-GIT | Commit counts and supported file changes | Replay currently available canonical Git objects. | Lost/unreachable objects and changed membership limit claims. |
| BF-STK | Material stock at a specified commit | Read its available tree and required contents. | Does not establish which commit was the actual default head at a historical midnight. |
| BF-CLS | Historical material distribution | Apply a declared rule version to historical evidence. | Describes that rule's interpretation, not undocumented past intent. |
| BF-META | Stars, forks, storage, descriptions, language snapshots | Preserve observations that were actually recorded. | Present values cannot fabricate past observations. |
| BF-TRF | Daily views and clones | Retain historical observations and refresh obtainable source buckets. | Expired missing Traffic cannot be regenerated from Git. |
| BF-ROLL | Referrer/path top lists | Preserve observed rolling snapshots. | Current top lists cannot reconstruct past windows. |

Historical replay must fill new daily fields only when evidence supports their meanings. Existing aggregate `changed_file_occurrences` cannot be split retrospectively into creates/deletes or material categories. Existing commit totals cannot be split into merge and ordinary counts without replay.

When a repository was not known on a past date, reconstructed Git activity may still be useful as an explicitly retrospective current-portfolio series. It must not imply that Observatory observed that repository then. Distinguish retrospective inclusion from contemporaneous discovery.

Backfill should be resumable by completed repository-day/chunk work. If the private checkpoint is lost, the daily database remains readable and recoverable through source replay. Losing technical state increases cost; it must not make published facts uninterpretable.

## 17. Audience observations

### 17.1. Preserve daily source buckets while available

GitHub documents a recent 14-day window for views/clones, with UTC-aligned daily buckets [S-05]. Fetch the available window routinely, retain only closed days, and refresh those days while the source can revise them. Use returned bucket dates and any supported source bounds; do not substitute the run date.

Views, clones, and their daily uniques need independent statuses. A successful empty response requires an explicit tested source rule before omitted dates become confirmed zero. A missing bucket, unavailable permission, and zero activity are different observations.

Where a response differs from the documented window, preserve valid returned dates and record the actual coverage; do not extrapolate undocumented availability. Provider documentation is a planning bound, not a reason to discard additional observed evidence or assume it will remain obtainable.

### 17.2. Rolling top lists remain non-additive snapshots

Popular paths and referrers are rolling top lists, not daily counts [S-05]. Keep one selected observation per daily product with its actual observation time, provider-window semantics, and top-list limit. Unknown exact window endpoints remain unknown rather than invented midnight boundaries.

An item absent from a top list is not proven zero. Summing overlapping daily observations multiplies the same traffic. Subtracting consecutive top lists does not yield exact daily traffic. Referrers and paths are separate marginal lists; there is no evidence for a referrer-to-path join.

Private navigation and referral detail remains suppressed. Aggregate private Traffic is retained only where authorized and available. Public popular-path data is an explicitly allowed provider family, distinct from a Git source-file inventory.

## 18. Repository grouping

The proposed sector vocabulary is:

| Code | Sector |
| --- | --- |
| S-PLT | Platforms |
| S-IAI | Intelligent Architecture & Infrastructure |
| S-CGE | Cognitive Engineering |
| S-DAT | Data |
| S-BUS | Business |
| S-TRD | Trading |
| S-OTH | Others |

Analytical groups such as ARMADA, Methodology, Cognitive Knowledge Bases, and Programming are independent, potentially overlapping memberships. They do not replace sectors and must not multiply canonical facts.

Project grouping is keyed by repository ID and kept separate from primary material measurements. New repositories can be explicitly unclassified until a meaningful assignment exists. `Others` is a positive grouping decision rather than a default for missing work.

A mapping must declare whether a report uses today's classification over all history or an effective-dated historical classification. Changing sector membership under the former policy should not rewrite daily source observations. Overlapping group totals are useful views but cannot be summed as a partition of the portfolio.

## 19. Publication and privacy

### 19.1. Public facts and temporary evidence have different owners

The public observation product may contain approved high-level repository identity/metadata, aggregate classified volumes, coverage, and allowed audience observations. Source paths, directory trees, file bodies, commit messages, author identities, diffs, and private navigation details remain outside the permanent product.

Git OIDs and operational source references belong in protected checkpoints when needed for replay. Public revisions should be opaque local provenance tokens, without path hashes or reversible source identifiers for private detail. Even hashing common paths can expose likely names through guessing.

Logs and error messages must follow the same boundary. A safe CSV with an unsafe exception log is still a leak. Failed API payloads, response bodies, native Git diagnostics, and temporary directory names must be sanitized before publication. Source-controlled hooks, filters, and code must never execute merely because the collector reads a repository.

### 19.2. Compact material categories still reveal high-level facts

Adding role/language/format breakdowns exposes more about private repositories than a single file count. This is within the intended high-level observation model, but the publication schema must be deliberate. Unknown values do not justify retaining paths as an expedient.

Temporary content reads require a protected runtime and bounded lifetime. Cleanup removes transient detail after successful or failed processing, subject to controlled crash cleanup. No contents belong in public workflow artifacts or caches. A native Git escalation must use protected ephemeral storage rather than create permanent mirrors by default.

## 20. Optimization and resource budgets

### 20.1. Prefer cheap complete evidence before content reads

| Code | Optimization | Preserved invariant |
| --- | --- | --- |
| OP-TREE | Reuse the already required tree enumeration for file counts, formats, and blob-byte sums. | One complete pinned source tree. |
| OP-SAME | Reuse stock aggregates when the tree and classifier are unchanged. | The reused observation remains tied to that source state; metadata still refreshes independently. |
| OP-DIRTY | Fetch detailed changes only for affected repository-days. | Whole-day distincts and classified totals are rebuilt. |
| OP-META | Use compact commit metadata to plan detailed work. | No timestamp heuristic replaces exact membership reconciliation. |
| OP-BLOB | Reuse endpoint sizes/content transiently by blob identity. | Count path multiplicity despite object reuse. |
| OP-READ | Read contents only for explicitly required metrics or ambiguous classification. | Cheap stock bytes do not wait for optional text measurements. |
| OP-BOUND | Bound retries, concurrency, memory, temporary bytes, and per-run work. | Budget exhaustion becomes explicit partial work. |
| OP-ROLL | Prioritize expiring Traffic before replayable Git backfill. | Recoverable and irrecoverable source windows are treated differently. |

The API source has real completeness limits. GitHub caps commit file enumeration and comparison file lists, while recursive tree responses can truncate [S-01, S-02]. No amount of trusting HTTP 200 removes those limits. The technical design specifies detection and escalation.

### 20.2. API-first and exactness escalation are an explicit architecture choice

API-first preserves the existing lightweight dependency model. Complete tree traversal can resolve tree truncation. Large commit file lists can remain incomplete even after normal pagination. A bounded native Git execution profile can provide an exact selected diff method when available, at the cost of a new runtime dependency and temporary object access.

The recommendation is to keep APIs as the ordinary path and admit native Git only for a demonstrated exactness or scale requirement. Such an escalation must process the complete affected repository-day under one declared method. It must not fill a REST subtotal with differently defined Git numbers and label the mixture homogeneous.

If native processing is outside the accepted product boundary, publish honest partial coverage. That is a valid observation system, but it is not proof that every large commit has exact complete file analytics. The readiness criteria must expose any such limitation for the known portfolio.

### 20.3. Avoid infrastructure without an observation responsibility

The current scope requires deterministic classification, aggregation, source access, persistence, and checkpoint functions. It does not require a plugin framework, general event bus, database cluster, permanent repository mirrors, a public file registry, or a family of service managers. The companion proposes bounded modules for those responsibilities.

Performance should be judged by requests, processing time, peak temporary bytes, repair cost, and data completeness together. A fast run that silently loses capped file details has optimized away the product's purpose.

## 21. Delivery stages and completion conditions

| Code | Stage | Deliverable | Completion evidence |
| --- | --- | --- | --- |
| C-01 | Measurement contract | Daily grain, merge policy, size meanings, quality and temporal rules | Local fixtures demonstrate all known variants and invalid aggregations. |
| C-02 | Reliable source acquisition | Pinned history, full tree traversal, file pagination, endpoint sizes, isolated Traffic | Truncation, unavailable access, and rate-limit fixtures remain truthful. |
| C-03 | Joint classification and aggregation | Ordinary/merge flows, classified stock and required bytes | Control totals reconcile where mathematically required; unknown volumes remain visible. |
| C-04 | Durable daily publication | One canonical day file, safe corrections, minimal checkpoints | Crash/retry and concurrent-write cases preserve last-good evidence. |
| C-05 | Historical recovery and cutover | Replayable Git history plus faithful migration of existing observations | Known historical gaps and nonrecoverable fields are explicit; one canonical owner remains. |
| C-06 | Consumer access contract | Date-range selection, row-level filtering, aggregation operators | Cross-year, sparse-day, stock and distinct-path examples produce correct results. |

The immediate implementation program is C-01 through C-05. C-06 is the thin reading/interpretation contract required to make those files reusable; a dashboard and report product remain subsequent work.

### 21.1. Required collection capabilities

Core readiness requires automatic discovery, stable identities, closed UTC activity, pinned canonical state, ordinary/merge count separation, supported file operations, known/unknown line statistics, joint material attribution, stock file counts and byte sizes, endpoint size statistics with coverage, existing audience/language continuity, safe corrections, resumable backfill, and truthful terminal status.

The core must also demonstrate representative large-change behavior. Either the selected source obtains complete measurements for the known workload or the remaining exceptions are enumerated as a measured coverage limitation. An untested assumption that all commits fit API caps is insufficient.

### 21.2. Additional bounded measurements

Exact text-stock lines, Unicode character churn, changed text bytes, validated LFS payload totals, and richer state-delta replay can follow the core. Their fields and quality meanings should be compatible with the foundation, but their absence is represented as unmeasured rather than estimated.

Actions, releases, Issues, PRs, deployments, dependency analysis, AI token/cost estimation, and visual interfaces require their own later scope. No empty schema families or dormant collectors are needed to anticipate them.

### 21.3. Stop when known variants are covered and proved

Collection is ready when the agreed source universe and material variants are represented, the required quantities are measured or explicitly qualified, historical replacement works, the published database is independently readable, and the focused verification suite passes. Remaining optional metrics and unrelated technical debt belong to later work.

This condition preserves essential domain complexity while avoiding accidental infrastructure. It is stronger than counting how many endpoints the collector calls and more bounded than promising every possible future analytical question.

## 22. Explicit limits and architectural decisions

| Code | Boundary or decision | Consequence |
| --- | --- | --- |
| L-01 | Daily UTC is the retained event grain. | Exact intraday and alternative-calendar aggregation requires replay or new evidence. |
| L-02 | Paths and commit events are transient. | Exact period-unique files, author analysis, and arbitrary reclassification require replay. |
| L-03 | Git membership follows the observed canonical graph. | Historic numbers can change after merges or rewrites. |
| L-04 | Ordinary changes and merge integration remain separate. | No generic total can be called unique work. |
| L-05 | Stock is tied to actual observed state. | Daily partition names do not establish midnight stock. |
| L-06 | Source families have independent coverage. | Collection health cannot collapse unavailable Traffic into a full-success claim. |
| L-07 | No source can restore expired Traffic or lost GitHub snapshots. | Historical completeness is bounded and explicitly measured. |
| L-08 | File bytes are tracked blob bytes. | LFS payload, submodule content, archives, compression, and local disk size remain different quantities. |
| L-09 | Method/classifier versions qualify every observation. | Cross-version comparison requires compatibility or replay. |
| L-10 | APIs remain primary; native exactness escalation is explicit. | Native processing changes a runtime/source contract and must be adopted deliberately. |
| L-11 | One final canonical daily product replaces parallel material stores. | Legacy data migration is a bounded cutover, without a permanent compatibility collector. |
| L-12 | Six fixed record tags represent existing heterogeneous grains. | The universal CSV remains typed rather than becoming arbitrary properties. |

These boundaries make the foundation reusable and honest. The technical companion turns them into a concrete buildable contract and file-level implementation program.

## 23. External sources

Provider facts below were checked for this proposal on 2026-12-02. Design decisions, metric names, and completion criteria in this document are Observatory proposals rather than provider guarantees.

| Code | Specific supported claim | Primary source |
| --- | --- | --- |
| S-01 | Tree entries expose blob sizes and kinds; recursive trees can truncate and require subtree traversal. | [GitHub REST Git trees](https://docs.github.com/en/rest/git/trees#get-a-tree) |
| S-02 | Get-commit file enumeration is capped at 3,000; comparison file enumeration is capped at 300. | [GitHub REST commits](https://docs.github.com/en/rest/commits/commits#get-a-commit), [comparison](https://docs.github.com/en/rest/commits/commits#compare-two-commits) |
| S-03 | Git supports root comparisons, numeric line statistics, binary markers, and method-dependent rename/copy detection. | [git-diff-tree](https://git-scm.com/docs/git-diff-tree) |
| S-04 | First-parent traversal changes membership; timestamp filtering and complete traversal are different operations. | [git-rev-list](https://git-scm.com/docs/git-rev-list), [git-log merge diff controls](https://git-scm.com/docs/git-log) |
| S-05 | Traffic exposes recent daily UTC buckets and rolling popular-path/referrer observations. | [GitHub Traffic API](https://docs.github.com/en/rest/metrics/traffic) |
| S-06 | GitHub language statistics use Linguist classification/exclusions and need not equal the complete corpus. | [Linguist operation](https://github.com/github-linguist/linguist/blob/main/docs/how-linguist-works.md), [language API](https://docs.github.com/en/rest/repos/repos#list-repository-languages) |
| S-07 | Git LFS places pointer files in Git, with payload size recorded separately. | [GitHub Git LFS](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-git-large-file-storage) |
| S-08 | Private resources can return 404 when authentication is insufficient. | [GitHub REST troubleshooting](https://docs.github.com/en/rest/using-the-rest-api/troubleshooting-the-rest-api#404-not-found-for-an-existing-resource) |
