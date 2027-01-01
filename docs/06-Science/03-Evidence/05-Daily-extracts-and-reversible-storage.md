# Which answers survive a smaller file?

A ten-column table can show a day's activity for every discovered repository. It cannot by itself tell when each count was obtained or why a particular cell is blank. Conversely a faithful copy of every stored byte cannot restore a reply the archive never retained. The useful test of a representation is what a reader can recover after the original is removed.

The comparisons use observations through 30 December 2026. Daily extracts, paired files and factored layouts are alternatives evaluated on those observations. They are separate from the [stored layouts](03-Calendar-state-and-compact-records.md).

1. Choose what has to survive.
2. Recover eight daily amounts and their exceptions.
3. Test a two-file issue for a richer question.
4. Distinguish integrity, currency and statistical meaning.
5. Compare space on matched terms.

## 1. Four different tests

**1.1.** Bind the original edition, permitted population, definitions and intended use before comparing outputs.

| Reader's question | Equality to test | What a passing comparison leaves open |
| --- | --- | --- |
| Can I read the selected number? | Same keys, exact amounts and positions without an exact answer | Reasons, known subtotals, other measures and clocks |
| Can I challenge the number? | Same supporting scopes, measurements, limitations, membership, times, sources, methods and permitted uses for that question | Original order, explicit versus implied values where immaterial, information outside the chosen scope |
| Can I reconstruct the stored edition? | Same path set and every original byte, using only the supplied material and declared decoding contract | Facts lost before storage, earlier versions, validity of acquisition |
| Can I rely on a delivery? | Authorized release, intended revision, coherent parts, checked corrections and safe behavior after interrupted delivery | Source truth beyond the relevant controls |

**1.2.** Raw equality can preserve the wrong interpretation. A seven-commit day followed by one without any history evidence can give seven when a reducer visits only existing values. A reader expecting two ordinary channel observations has a subtotal of seven on 1/2. With both channels, a supported zero merge count on the first day gives 2/4. The number survives. The answer to “how many in the period?” remains incomplete.

## 2. A daily activity table

**2.1.** Take only days with complete discovery. Include quiet members and keep ID as text with its dated label. Bind the day once per issue or retain it on each row if rows travel independently. Count these eight fields per ID, with no additional Git verification threshold.

| Population | Columns | Reason to retain the distinction |
| --- | --- | --- |
| Reachable events | Ordinary commits, merge commits | Integration can occur separately from ordinary work. |
| Ordinary file activity | Operation occurrences, distinct primary paths | Repeated work can touch one path several times. |
| Daily views | Views, unique viewers | One ID-day is the scope of the unique count. |
| Daily clones | Clones, source uniques | The family has independent admission and gaps. |

**2.2.** Keep exact numbers numeric. A blank means only “no exact amount supplied.” An adjacent archive with the same revision and reader can resolve it. A detached table can instead carry one exception per unresolved ID and field giving status, known amount if any and reason. A missing, extra or duplicated exception breaks this interpretation. These three attributes alone cannot recover a covered fraction, original source, membership proof or clock. An in-cell code reduces joins but needs a typed parser. Separate Git and audience tables help when permissions or delivery times differ.

**2.3.** Across 100 complete discovery dates the 3,286 ID-days yield 26,288 possible cells. Reading controls and compact records directly and querying by ID and date give the same 25,656 exact amounts. Of these 20,979 are zeros. None had a literal zero scalar at the requested key. Of the 632 remaining cells, 504 come from 252 omitted clone pairs, 120 from 30 rows without either pair and eight from two rows without the four Git answers. Even legitimate recovery of every omitted clone pair would leave 128 cells. No evidence here establishes such recovery. Filling earlier omitted views with zero would have missed 40 positive pairs among 252 later fills.

**2.4.** On 30 December the eight fields gave 312 exact amounts across 39 IDs. The numeric table occupied 2,320 bytes. There were 110 distinct nonempty acquisition instants and more than one per ID. The date in the filename alone cannot establish contemporaneous sampling. Over the full 100 dates there were 1,577 rows with all eight amounts zero. Removing these would make the expected population impossible to recover from the rows alone.

**2.5.** Expanding the selection can increase the fraction of resolved cells while reducing the number of usable complete dates. Add columns cumulatively, keeping the same 3,286 ID-days and requiring every selected amount to be exact for a complete row.

| Selection | Exact cells | Complete rows | Complete dates out of 100 |
| --- | ---: | ---: | ---: |
| Six commit and audience quantities | 19,088 / 19,716 | 3,002 | 67 |
| Add ordinary operations and paths | 25,656 / 26,288 | 3,002 | 67 |
| Add ordinary before and after bytes | 32,224 / 32,860 | 3,002 | 67 |
| Add ordinary lines in and out, merge operations and paths | 45,249 / 46,004 | 2,914 | 28 |
| Add observed files, file bytes, stars, forks and reachable commits | 59,364 / 62,434 | 783 | 5 |

The eight-field and fourteen-field fractions are about 97.60% and 98.36%. Complete dates fall by 39. Inapplicable and partial text sides both lack an exact amount for this test. They call for different explanations. A broader extract can serve more questions without improving the measurements.

## 3. A repository table with companion detail

**3.1.** For inspection of all retained evidence, consider one pair per physical calendar date. Use the union of dated calendar IDs, direct state subjects and description changes, including the latest description set at the last cut. This gives 4,468 rows across 581 dates. Of these, 1,182 have a basis other than positive discovery. Their presence in the delivery cannot certify membership. Of the dates, 287 explicitly lack observation of the roster and 194 lack a discovery control. A file containing only discovered members would lose independent evidence.

**3.2.** A main row can show the ID, dated label, presence when known, sector and assignment state, descriptive fields, provider observations, daily audience pairs and confirmed observed stocks. Keep eleven activity columns for each channel if a reader needs commits, distinct paths, operations, two endpoint byte totals, and inserted and removed quantities in lines, code points and encoded bytes. Include only exact values there. An experimental omission of wholly empty optional columns gave twelve header widths from four to 49. Resolve by name and edition. Fixed headers are safer for positional readers. An omitted column supplies no zero.

**3.3.** A possible detailed relation has seven fields.

```csv
repository_id,scope,file_type_or_item,role,kind,measure,value
```

Select scope and measure before interpreting any other coordinate. A row for an observed or confirmed stock carries a joint material tuple. A flow row carries its channel and side-specific tuple. A provider language or a rolling item can use the third field with no role or kind. A group control, mapping or edition record can lack a repository ID. Separate direct state, confirmation copies, reconstructed evidence, earlier populations and known subtotals. Keep actual measured categories even when delivering a selected classification map. Sharing a column does not confer common statistical meaning.

**3.4.** To see why intersections matter, suppose ten text files have type totals 6 and 4 and role totals 6 and 4. Set the first intersection to x. The other three cells must be 6 − x, 6 − x and x − 2 in row order. Every integer x from 2 to 6 is possible. Moving four files between intersections can preserve every reported margin. Conversely a scalar can be exact without a single known intersection.

**3.5.** For each of the 4,468 ID-days compare four observed stock measures (files, bytes, lines and characters) and nine per channel (occurrences, both endpoint sizes and the six text amounts). Query each total independently of the sum of supported joint facts. Of 98,296 cells, 80,160 have equal numeric results, 2,200 have a positive exact file total without numeric tuples and 15,936 lack an exact result. The scalar-only cases include 224 direct blocks and 1,976 confirmations. A sum of no rows is meaningful here only after coverage is established independently.

**3.6.** On 30 December, 338 direct or confirmed material coordinates support 38,238 tracked paths across 39 repositories. Yet on 17 November, 34 positive file totals rely on the scalar alone. On 2 December, 35 IDs have both daily audience pairs while all 140 observed stock cells in this comparison lack exact values. A single “complete day” flag would collapse incompatible answers.

## 4. Can both files be trusted together?

**4.1.** To reverse the pair, retain the original qualifications even when the main table already carries a number. Preserve every source, acquisition basis, window, proof, interval, exclusion, control, status, reason and known denominator at the scope where it can change. Mark a lifted physical zero separately from a zero supplied by expansion. A copied confirmation points to an anchor and must not become a second original block. Preserve dated and latest descriptive occurrences, their clocks and literal text. Keep suppression boundaries. A readable file containing newly joined detail can expose more than a published total.

**4.2.** Share a default only over its exact membership. Distinguish inheritance, an explicit empty override and a literal marker such as `~`. For example, reserving a blank to inherit and a tilde to clear a default leaves a literal tilde indistinguishable from a request to clear. A separate override type can distinguish them. Two item-specific clocks under one coarse key require two distinct coordinates. If the format cannot express them, reversal is undefined. Restore source blocks in order and reinstate repeats at their original scope. Rebuild descriptive histories by ID and year and compare the entire original path set and bytes. A reported reversal of all 1,517 files used the full chronological set of pairs and a fixed format. The original experimental encoder is unavailable for independent replay.

**4.3.** The problem of currentness survives even a correct inverse. For example, include the issue date, evidence revision and layout with a digest of the main file and a second digest of the canonically ordered detail body excluding its own digest row. A detail sort then preserves the check while rewriting the main file in another order changes its bytes. Validate unique keys and multiplicities as well. In the ten-file example both x = 2 and x = 6 can have identical main bytes. Either detail can pass the content checks with the other main file. Only a separately established intended edition distinguishes a valid older issue from the desired one. Integrity alone cannot identify the publisher or prove the statistical choice.

**4.4.** A historical date without a physical issue can still depend on a later [range record and an earlier anchor](04-Confirmations-ranges-and-corrections.md#3-intervals-can-reach-backwards). Recompute affected answers across the entire changed domain. An older view repair changes one day. A changed graph can retract several. A reading map can change a whole display with unchanged observations. Delivering each day in isolation would require replicated evidence and a way to invalidate all affected copies.

## 5. Space comparisons with an explicit denominator

**5.1.** Three uses of nineteen lead to different answers. The widest selection in §2 asks for 19 amounts per repository and day. The [December calendar](03-Calendar-state-and-compact-records.md#1-calendar-records) uses 19 fields to represent one record, with three material coordinates and a separate 11-field file for state. An earlier experimental layout proposed a single daily table of metric records, also 19 fields wide. Its field order was as follows.

| Position | Proposed contents |
| --- | --- |
| 1–3 | `repository_id`, `repository`, `metric` |
| 4–11 | `language`, `extension`, `format`, `material_type`, `origin`, `generation`, `git_kind`, `content_kind` |
| 12–15 | `channel`, `item`, `value`, `status` |
| 16–19 | `observed_at`, `window_start_utc`, `window_end_utc`, `time_basis` |

Both layouts name eleven fields in common. Only the first three occupy the same positions. A positional reader would interpret the proposed amount in column 14 as the calendar's clock basis. Matching by name also has limits. The eight joint axes in the proposal could distinguish a generated first-party file from a generated vendored one if both facts were established. The recorded file type, role and kind cannot establish that distinction. In the other direction the calendar can carry a proof basis, two scope dates, reason and expected count without inventing new records.

The space trial used UTF-8 CSV bytes with LF and ordinary quoting. The old 103-column archive occupied 7,707,327 bytes across 355 days. The experimental projection reported 5,256,344 bytes, omitting descriptions, path titles, attempts and much coverage. Denser simulations started from the 30 November 2026 sample of 449 wide rows or 587 projected rows. Add one wide row per tuple or repeat the coordinates for four stock amounts and twelve flow amounts per respective tuple.

| Added tuples | Wide rows | Metric rows | Wide bytes | Metric bytes |
| --- | ---: | ---: | ---: | ---: |
| None | 449 | 587 | 102,626 | 71,947 |
| 35 × 20 stock and 8 × 15 flow | 1,269 | 4,827 | 275,253 | 645,483 |
| 35 × 80 stock and 20 × 40 flow | 4,049 | 21,387 | 876,066 | 2,909,107 |

For the last row, 587 + 2,800 × 4 + 800 × 12 = 21,387. The row counts follow from the construction. The byte counts for the projections and simulations are reported results. Repeating them would require the original encoder and simulated values, which are unavailable here. The smaller sparse projection and larger dense examples depend on what was omitted and how many quantities share a tuple. Neither predicts the size of the December archive.

**5.2.** For the eight-field selection, 100 numeric tables occupied 196,445 bytes. Exceptions added 31,550. These costs exclude the archive. For the richer two-file experiment the reported 20,050,445 bytes are 26.14% smaller than one equal-content long table of 27,147,721 bytes and 77.63% larger than the 11,287,652 stored observation and descriptive bytes. The paired output duplicates confirmed state and includes maps and supporting evidence. The raw size comparisons can be recomputed from these figures. They do not predict download time, persistence cost or usability.

**5.3.** A separate reversible comparison used only the 1,477 observation files. Keep paths, vocabulary and canonical order fixed. Move only complete numeric material details with all joint coordinates, no extra attributes and no state block opening. Group by ID, channel and tuple in the calendar, or source and tuple within each repository state file. Use one column per measure and leave all other records in a residual stream. A blank matrix slot means no row was moved. Rebuild the detail rows and ordering before interpreting any repeats. Compare every path's bytes. For compression, sum independent gzip streams at level nine with a fixed timestamp.

| Layout | Streams | Raw bytes | Compressed bytes |
| --- | ---: | ---: | ---: |
| Original | 1,477 | 11,261,965 | 1,679,113 |
| Drop wholly empty columns per file | 1,477 | 10,794,278 | 1,644,860 |
| Fixed matrices of 16 activity or five stock columns with full residual headers | 2,728 | 7,417,106 | 1,595,731 |
| Only occupied measure columns and thin residual headers | 2,728 | 6,844,277 | 1,504,086 |

**5.4.** Each alternative restored all 1,477 originals byte for byte. The last moved 32,419 calendar and 40,194 state amounts. The 39.23% raw reduction became 10.42% after compression, with 1,251 more streams. A missing matrix cannot be interpreted as empty activity. Packed Git growth, cross-file binding, correction and reader costs remain unmeasured. Adding tracked exports can itself change the repository measured by the Observatory.

**5.5.** For questions spanning dates, keeping one compact evidence archive and deriving scoped views avoids repeated confirmation copies. A fixed, detached daily requirement would favor materializing more information. A single long table can reduce pairing mistakes when delivery is unreliable. A small activity table works where readers can resolve exceptions against the right archive. Choosing between these alternatives requires specifying the promised inverse, exposure and freshness before optimizing bytes.
