# Reading a compact observation without losing its meaning

A blank clock, a repeated clock and a missing record have different meanings. Their interpretation depends on the type of file, the row's position and the scope that supports it. Sorting records before decoding can silently change the time of a measurement.

The layouts below apply to the December 2026 archive. Through 30 December there were 581 calendar files, 896 repository state files and 40 descriptive files. Their dates are sparse. A missing file alone says nothing about the amount.

1. Locate a calendar record and resolve its fields.
2. Open a repository state block and find the description separately.
3. Expand controls, empty channels and omitted amounts.
4. Test the interpretation against earlier representations and a known input.

## 1. Calendar records

**1.1.** A calendar file at `observations/YYYY/YYYY-MM-DD.csv` supplies the reporting date for every row. Use the fixed header in the order below, UTF-8, ordinary CSV quoting and LF record endings. Read fields as strings before typing. Splitting on commas breaks quoted fields such as lists of exclusions. Preserve leading information in identifiers. Reject a bad width, a conflicting key or a field from an incompatible layout.

```csv
repository_id,repository,metric,file_type,role,kind,channel,item,value,status,observed_at,window_start_utc,window_end_utc,time_basis,basis,scope_start_utc,scope_end_utc,reason,expected
```

**1.2.** Within the date the key is `repository_id`, `metric`, `file_type`, `role`, `kind`, `channel`, `item`. Resolve the [metric](02-Metrics-and-controls.md) before the other coordinates. A positive decimal ID survives a rename. A blank ID belongs to an owner scan or shared state confirmation. The qualified `repository` label is descriptive. A material detail uses all three joint coordinates. A common control or independent scalar leaves them blank. A Git channel separates ordinary events from first-parent merge comparisons. An item can identify a language, a bounded list entry, a state family or a reconstruction scope. These vocabularies have no common item axis.

**1.3.** A literal `=` in `repository`, `observed_at` or `time_basis` reuses the most recent nonblank value in that same field for that ID on this day. Hold three separate memories. A blank stays blank and leaves memory intact. A repeat without such a value fails. For example, after a literal label for ID 11, a blank for 11 and an intervening label for 12, a repeat for 11 still names 11's original label. Starting at the last row would lose the answer. A repeated ID, amount or status cannot be supplied by this convention.

**1.4.** Read the remaining fields by role.

| Fields | Interpretation |
| --- | --- |
| `value`, `status` | Nonnegative decimal amount, a UTC push instant, or a permitted absence. Use the [coverage rules](01-Amounts-and-coverage.md). A blank status on eligible detail inherits measured support from its enclosing control. A blank amount never means “copy the previous amount.” |
| `observed_at`, `time_basis` | Paired acquisition instant in UTC with Z suffix and basis. The clock follows the reporting day. `source_observation` dates source evidence, `run_start_proxy` substitutes a run start and `git_reconstruction` dates historical reconstruction. A detail can depend on its control's clock. An explicit subordinate clock must agree where the parent governs it. |
| `window_start_utc`, `window_end_utc` | Ordered source instants for a rolling observation. Both absent leaves the actual endpoints unknown. |
| `basis` | Opaque membership evidence for a channel or corresponding common flow control, tree evidence for a reconstructed tree interval, or the numerically ordered ID exclusions on a cohort. Interpret by record type. |
| `scope_start_utc`, `scope_end_utc` | Inclusive **dates** for a history recheck or reconstruction. A recheck ends no later than its partition. A reconstruction ends on its partition. |
| `reason`, `expected` | A scoped limitation and a possible count of eligible objects. A status-only control has no counted denominator. Preserve the affected side and unit. |

**1.5.** Reasons separate source permission, rate limit, invalid or unavailable reply, incomplete graph, truncated tree, missing or oversized blob, unsupported encoding, text timeout, failed comparison, memory limit, disabled text, elapsed or disk budget, pending replay and an omitted or expired bucket. A reason explains the scope carrying it. A later attempt may fail differently without changing the retained observation. Two apparent exceptions to a complete control are specific to compact forms. Disabled text qualifies only the two text controls of an empty channel. An unsupported encoding on a proved tree range qualifies incomplete tree text.

## 2. Dated state and descriptions

**2.1.** At `observations/repositories/<repository_id>/YYYY/YYYY-MM-DD.csv` the path supplies ID and date. The exact state header is shorter.

```csv
source,metric,file_type,role,kind,item,value,status,observed_at,time_basis,expected
```

**2.2.** An explicit `source` starts a contiguous block. A blank continues it. Infer family from the metric. Observed families are tree, reachability, provider counters, push, languages and retained legacy reachability. Only tree and reachability also admit the reconstructed source. A source change or family change requires a new block. Two openings for the same source and family are invalid. Reset both clock memories on opening, even for the same ID. Only those two fields support `=` here. Reusing the last clock of a different block could make yesterday's acquisition look current.

**2.3.** A block states absolute quantities and limitations for the submitted family. It is not a set of increments. A partial replacement can leave measures unavailable. Do not copy missing measures from a different acquisition. The state payload drops the descriptive label and operational reason. It retains status, clocks and any supported count denominator. A keyed tree interval can explain incomplete common text coverage by `unsupported_encoding` when the remaining controls are settled. A bare vector cannot recover every operational failure.

**2.4.** Read `metadata/repositories.csv` for the latest retained description by ID. Read `metadata/history/<repository_id>/YYYY.csv` for observed changes. The history header wraps the same nine fields in two additional ones.

```csv
repository_id,repository,description,created_at,visibility,archived,fork,observed_at,time_basis
date_utc,repository_id,repository,description,created_at,visibility,archived,fork,observed_at,time_basis,source_commit
```

The six descriptive fields run from label through fork status. Blank flags retain uncertainty. Visibility describes that acquisition. A quoted description can span physical lines. Dated changes follow strictly increasing reporting dates within the corresponding ID and year. An archived change carries the source commit with its run-start proxy. An ordinary change has source observation time. In the examined 50 changes, 46 had a proxy and four a source observation. Select [description and membership](../01-Observation/02-Provider-state-and-description.md) independently.

## 3. From stored records to usable quantities

**3.1.** Resolve shared confirmations against same-day discovery. Restore the channel proof of a fused marker before filling omitted counts. A complete common population can supply specified missing scalar zeros for provider counters, topology, reachability or commit counts. For commits use the matching channel proof's clock where available, then the census. Positive symlink detail prevents introducing a conflicting zero. Keep independent and partial evidence explicit. Only a value with reproducible attributes can be dropped without losing those attributes.

**3.2.** For a complete dated views or clones control with no pair fields, restore two zeros together with the control clock. If exactly one amount survives, refuse the pair. Check a present pair for a shared status and clock and for unique count no greater than total. A zero unique count does not itself imply zero visits. The same compact rule has no authority over a missing rolling item, a legacy count or an arbitrary material tuple.

**3.3.** For `flow.empty`, verify the matching complete census and zero count in this exact channel. For `history.empty`, also restore the matching channel proof carried by the marker. Fusion saves space only where label, membership basis and acquisition agree. Any supplied flow basis has to match its proof. A historical marker without one cannot establish membership equivalence. Reject a second marker or inline flow competing for the same channel.

**3.4.** A valid empty marker restores zero distinct paths and six controls for operations, paths, before bytes, after bytes, inserted text and removed text. With `text_disabled` the last two remain unobserved, with no count. The other four establish zero. A nonempty commit channel with no file operations retains ordinary controls. Conversely, an explicit zero commit count without flow support can give an exact commit answer and unknown file activity. All 3,484 direct zero channels examined had all six controls after expansion.

**3.5.** After expansion check unique keys, coverage associations, matching clocks, counts and dimensions. Reconcile positive memberships with a complete discovery count, both channels with a supplied complete census count, the file split with a counted complete file population and operations with their controlling occurrence count. Provider lists need their item counts and the appropriate item constraints. Only after these checks can [confirmations and ranges](04-Confirmations-ranges-and-corrections.md) resolve other dates.

## 4. What a successful decode leaves unproved

**4.1.** Take the [January views case](../01-Observation/04-Daily-traffic-and-late-views.md#4-a-one-second-difference-and-a-second-eligible-day). Keeping the control and deleting both positive fields from 4 views and 3 viewers yields a structurally valid compact zero. Deleting only the unique field fails. When both dates are eligible, moving the intact pair to the wrong one can preserve the total. Check identity, family, exact bucket, amounts, label and acquisition against the authorized input while available. Later decoding cannot recover a lost distinction.

**4.2.** Two earlier layouts illustrate the danger of checking totals alone. Across the same 355 daily partitions, a wide format and its successor had 296 and 103 columns on 30 November respectively. The former had 4,628 repository controls. Only 3,054 keys had family acquisition evidence or an associated source record. Of these, 2,223 established presence and 831 had no membership answer. Treating every original control as evidence of presence would add 2,405 unsupported memberships. Even a recorded first and last sighting cannot fill the interval.

**4.3.** In that conversion 2,110 language items, 2,306 path items and 503 referrers lost their individual clock fields to parent records. All 4,919 clocks agree across the formats once the single matching date, ID and family control supplies the clock. Comparing the physical child fields alone fails every match. The 71 retained run summaries cannot establish a history of every failure. A version of the archive organized only around the latest usable facts cannot be inverted into an attempt log.

**4.4.** A separate change removed measurement labels and paired proof values on 1,075 empty channels. Across 71,920 logical keys the examined amounts, timing, statuses, bounds, counts, reasons and labels survived. On each affected channel, commit counts remained verified zeros. Additions gave zero for ordinary reading and no answer with a verification threshold. This agreement shows compatibility for those four readings per channel. A common historical label still cannot prove identical classification, encoding or work limits across methods. Such a comparison needs retained method evidence or compatible remeasurement.
