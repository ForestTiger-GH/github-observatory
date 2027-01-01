# Public record layouts and evidence identity

A state file can contain two answers for the same metric on the same day. One describes an acquisition and the other a reconstruction. A calendar file can contain no quantitative state at all and still be essential to the answer for that day.

This candidate inherits the four public CSV forms of December 2026. Header examples give the decoded column names in order. The concrete limits and stable output conventions below are FIXED for the candidate. A name after a rule key and `#` addresses the exact column of that layout.

1. Recognize an archive edition and its record boundaries.
2. Resolve a calendar key and its evidence.
3. Identify the source and family of a state block.
4. Distinguish the two descriptive views.
5. Recognize a valid stable representation.

## 1. Common contract

**1.1.** `W-ARCHIVE-EDITION` **Inherited.** Interpret these files together at one Git revision under the applicable measurement edition. A partition date is a real Gregorian UTC date, written YYYY-MM-DD. A year directory must agree with the date. Each file has exactly its own header and width. Use UTF-8, comma separators, double quotes for quoted fields, doubled internal quotes and LF record endings. Retain the content of quoted fields, including permitted line breaks. A blank field denotes the absence defined for its column. A missing file by itself establishes no value.

**Check.** A quoted description containing a comma, a pair of quotation marks and a line break belongs to one record. A reader counting physical lines cannot establish the number of descriptive changes. A date missing from the calendar can still be within a covered interval ending next year.

**1.2.** `W-CELL-TYPES` **Proposed.** Require plain regular files at the specified locations. Use ASCII decimal digits for identifiers, counts and sizes, no sign or leading zeros apart from zero itself. A [repository ID](../02-Repository-population/01-Repository-identity-and-discovery.md) is positive. Write UTC instants with a date, T, two-digit hour, minute and second separated by colons, optionally a decimal point and one to six fractional digits, then Z. Apply the [clock and precision requirements](../02-Repository-population/03-Reporting-days-and-evidence-time.md) before storage. Quantitative fields exclude ASCII controls and DEL. Never trim, replace characters, change a date to fit a directory, or round an invalid value into the accepted domain.

**Check.** A string of digits beginning 01 cannot identify a second repository alongside 1. A blank instant has no midnight default. Strict typing can reject a readable export. Accept a different spelling only through a separately specified representation proving value, precision and identity preservation.

## 2. Calendar evidence

**2.1.** `W-CALENDAR-RECORD` **Inherited.** In `observations/YYYY/YYYY-MM-DD.csv` the path gives one reporting day. Store membership, dated events and lists, their controls, state confirmations and interval evidence here. Use these columns.

```csv
repository_id,repository,metric,file_type,role,kind,channel,item,value,status,observed_at,window_start_utc,window_end_utc,time_basis,basis,scope_start_utc,scope_end_utc,reason,expected
```

The unique within-day key comprises repository_id, metric, file_type, role, kind, channel and item in that order. Apply the [measurement register](../03-Measured-quantities/01-Measurement-keys-and-reductions.md). Portfolio discovery and cohort confirmations leave both ID and repository blank. The optional repository label attaches to the observation. The three material fields identify one assigned tuple or stay blank together. A channel separates Git populations. An item selects exactly the label, family or scope allowed for the metric.

**Check.** Two confirmations of different families for ID 11 are different keys. Two history intervals with different starts but the same ID, scope and end cannot occupy separate rows under the same reconstruction key. A change to the clock or repository label cannot resolve that collision.

**2.2.** `W-CALENDAR-PROOF` **Inherited.** Interpret the remaining columns by their metric.

| Columns | Protected meaning |
| --- | --- |
| value, status, expected | A permitted amount or control count, scope status and possible counted denominator under the [coverage rules](02-Coverage-and-partial-amounts.md). |
| observed_at, time_basis | The paired UTC evidence instant and its role. A dated acquisition follows the reporting day. Preserve separately the role of a subsequent verification. |
| window_start_utc, window_end_utc | Two strictly ordered ascertained rolling source instants, otherwise both blank. |
| scope_start_utc, scope_end_utc | Ordered inclusive closed dates only for refresh or reconstruction. Refresh ends no later than its partition. Reconstruction ends on its partition. |
| basis | Comparable membership evidence on a Git channel proof, common flow control or empty marker, tree evidence on a reconstructed tree range, or ordered ID exclusions on a cohort. Else blank. |
| reason | Applicable limitation of a control or the specific exception carried by a compact form. No arbitrary diagnostic text. |

**Check.** A one-day reconstruction may have identical scope dates. The same instant repeated for both ends of a rolling window fails. A refresh on 4 January can verify observations through 2 January. It cannot cover 5 January.

**2.3.** `W-REPEAT-CELLS` **Inherited.** In repository, observed_at and time_basis only, a single equals sign reuses the most recent preceding nonblank literal of that column for this ID on this reporting day. Blanks stay blank and leave the prior literal available. Interpret repetitions in physical order. Reject a repeat with no source in that scope. Clock inheritance from a control is a separate semantic relationship.

**Check.** After a literal clock for 11, a blank for 11 and another clock for 12, a repeat for 11 resolves to the first clock. It cannot take the second. Starting at the final row without its preceding context gives no trustworthy value.

**2.4.** `W-LIMITATION-VOCABULARY` **Proposed.** Limit public reasons to the following conditions. Apply each only to the scope actually affected. Unresolved status without a known cause can leave the reason blank.

| Boundary | Code and condition |
| --- | --- |
| Provider | `source_permission` for denied scope, `source_rate_limited` for request limits, `source_invalid` for invalid evidence, `source_unavailable` for a failed acquisition |
| Graph and tree | `graph_incomplete` for incomplete ancestry, `tree_truncated` for incomplete traversal |
| Blob | `blob_fetch_failed` for missing bytes, `blob_size_limit` for the size boundary |
| Text | `unsupported_encoding`, `text_diff_timeout`, `text_diff_failed`, `text_memory_limit` or `text_disabled` for the respective decoding, deadline, comparison, memory or mode limit |
| Resources | `run_budget` or `disk_budget` for exhausted work or storage allowance |
| Evidence still due | `pending_replay` for deferred measurement, `bucket_omitted` for a missing returned date, `bucket_expired` for a date outside the available opportunity |

A complete scope can carry a limitation only for disabled text on an empty marker or unsupported encoding on a qualified tree range. Neither qualifies unrelated measures. Keep volatile operating details out of the public record.

**Check.** A failed request cannot leave an omission eligible for late views by choosing a more convenient reason. A detailed error string might speed diagnosis but can reveal the object or observer. Admit another public code only if its bounded meaning changes permitted use or recovery and its disclosure is authorized.

## 3. Quantitative repository state

**3.1.** `W-STATE-RECORD` **Inherited.** In `observations/repositories/<repository_id>/YYYY/YYYY-MM-DD.csv` the path gives both ID and date. Use these columns.

```csv
source,metric,file_type,role,kind,item,value,status,observed_at,time_basis,expected
```

The first row of each contiguous block names its source. A blank source continues the current block. The metric determines its family. Use the six [state families and source restrictions](../03-Measured-quantities/01-Measurement-keys-and-reductions.md#6-supporting-evidence). Open at most one block per source and family. The within-block key comprises metric, the material triple and item. Only observed_at and time_basis support repetition. Each block starts with fresh repetition context. Omit the descriptive label and operational reason from state payload. The absolute vector includes its limitations.

**Check.** An observed tree and a reconstructed tree can each give a file count on 1 January. A repeated clock on the first reconstructed row cannot refer to the observed block. A row switching to reachable commits with blank source fails even when the previous row was observed.

## 4. Descriptive records

**4.1.** `W-CATALOG-RECORD` **Inherited.** In `metadata/repositories.csv` retain one [latest descriptive vector](../02-Repository-population/02-Descriptive-state-and-order.md) per ID, with its own clock. Use these columns.

```csv
repository_id,repository,description,created_at,visibility,archived,fork,observed_at,time_basis
```

**Check.** A later admitted name under one ID changes its single entry. It cannot create a second member or change the historical name attached to a calendar fact.

**4.2.** `W-DESCRIPTION-RECORD` **Inherited.** In `metadata/history/<repository_id>/YYYY.csv` retain dated changes by ID and reporting date, with matching path, in strictly increasing date order. Use these columns.

```csv
date_utc,repository_id,repository,description,created_at,visibility,archived,fork,observed_at,time_basis,source_commit
```

Each change has its own acquisition after its date. An archived change uses run_start_proxy and identifies the original archive commit. A live one uses source_observation and leaves source_commit blank. No cell repetition applies to either descriptive form.

**Check.** A live change with a retained predecessor's archive commit misstates its origin. A literal equals sign in a description remains text.

## 5. Stable output

**5.1.** `W-ARCHIVE-SPELLING` **Proposed.** For new entries use one consistent calendar label per ID and date where supplied. Require an ASCII owner starting with an alphanumeric followed by up to 38 alphanumerics or hyphens, a slash, then one to 100 alphanumerics, dots, underscores or hyphens apart from the names dot and double dot. Preserve the observed spelling. Descriptive files require the label. Limit description text to 2,048 code points, excluding C0 controls except tab, CR and LF. Use lowercase public, private or internal and lowercase true or false. Preserve blank historical flags and missing historical creation times as unknown. Write a source commit as its full 40 or 64 lowercase hexadecimal digits.

**Check.** A later recovery under a renamed ID can retain the original dated label. It cannot use the new spelling to join historical records or authorize a new public path. A wider name grammar would cover more imports. Extend only after verifying unambiguous resolution and safe disclosure under the new grammar.

**5.2.** `W-ARCHIVE-ORDER` **Proposed.** A new canonical representation uses UTF-8 without a signature. Sort quantitative rows lexicographically by the stated text key in Unicode code point order, within blocks for state. Sort blocks by source then family with the same order. Use the available repetitions for equal nonblank literals. Quote quantitative cells only for a comma or double quote. Quote every descriptive cell including header cells. Order the latest catalog by numeric repository ID. Require at least one observation in each quantitative file and block. Identical admitted evidence at the same edition and settings must reproduce identical bytes. A newly generated representation must also preserve the intended expanded evidence.

**Check.** Calendar ID 11 sorts before 2. In the catalog 2 precedes 11. Reordering already compressed rows can redirect a clock. Supporting several valid output spellings could aid interoperability but obscure changes on replay. A separately typed read-only export can vary if it proves equivalence for its declared use.

**5.3.** `W-CANONICAL-FORMS` **Proposed.** For a new canonical write use the [licensed omissions](03-Sparse-amounts-and-empty-channels.md#1-omitted-scalar-values) wherever the exact amount, status, label, clock and support can all be restored. Omit a reproducible link count even if positive. Preserve the presence of independently measured amounts and explicit denominators. For a complete daily pair with both quantities zero and the same support, store the control alone. Retain both rows for every other complete pair. Where a marker reproduces all established evidence use history.empty in preference to flow.empty, then flow.empty in preference to separate rows. Otherwise keep the separate evidence. Never create an empty flow to enable compression.

Require a single fixed spelling for each remaining equivalent form within the encoding edition. The edition must settle inherited detail cells, sparse detail, time precision, state anchors, interval boundaries and [group confirmations](04-State-vectors-and-dated-confirmations.md#3-shared-confirmation) before it can claim repeatable output. Compare the same starting archive and authorized scope. Preserve untouched files. Old valid input spellings remain readable without requiring their conversion.

**Check.** The same supported views pair of zeros reads identically from one row and three rows. Only the single control qualifies as the canonical new output. Four views with zero unique views still need three rows. Retaining every explicit zero would ease inspection at a cost on sparse days. Prefer that policy only if independent detail needs its own unrecoverable evidence.
