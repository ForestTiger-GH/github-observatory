# GitHub Observatory — Complete daily records and joint dimensions in two CSV files

**Research date** 2026-12-31 · **Evidence through** 2026-12-30 UTC · **Subject** Complete daily persistence, dimensional analysis, historical reconstruction and record size · **Status** Tested research proposal

**The unit of delivery is the entire day's evidence in at most two ordinary CSV files with the same date prefix.** Use `YYYY-MM-DD_REPOSITORIES.csv` for repository-level observations and `YYYY-MM-DD_DETAILS.csv` for joint breakdowns, source lists, analytical mappings and the evidence needed to interpret the observations. No compressed container, third data file, mandatory external dataset or separate long-form archive is part of this proposal. A short activity summary can be derived from the pair. It cannot define the scope of collection.

**The two-file limit is feasible.** A local trial constructed 581 dated pairs and recovered all 1,517 published input CSVs byte for byte, including descriptive history. On 30 December, 39 repository rows and 3,334 detail rows preserved 338 stock coordinates, 47 change coordinates and the independent audience and language observations. There were no discrepancies in 841 checks of related totals. The trial also exposed a cost. Repeating confirmed state and retaining fine-grained evidence increased raw bytes by 77.63% against the current storage layout. The result establishes preservation at this evidence cut and identifies where to improve compactness. No production writer or collection policy changed.

## Contents

1. **What the pair must preserve** — define the meaning of complete data and the two-file boundary.
2. **How a reader opens a day** — choose the appropriate rows and reconstruct a material breakdown.
3. **Which dimensions survive** — distinguish population, event, state, list and classification coordinates.
4. **How the pair was constructed** — follow the two tables, evidence placement and reconstruction rules.
5. **What the experiment established** — inspect the latest day, full-corpus replay and adverse cases.
6. **Where compactness costs space** — compare a single CSV, two CSVs and the current physical layout.
7. **How daily corrections should work** — handle late data, linked dates, publication failure and changes of evidence.
8. **Assessment and remaining decisions** — separate the supported design from work still requiring proof.
9. **External sources** — locate statistical, tabular and provider definitions.

## 1. What the pair must preserve

### 1.1 Complete means every retained distinction

A repository can have ten ordinary commits and ten recorded operations. One possible history concentrates the operations on a single text document. Another spreads them across ten binary files. Even adding the number of paths leaves open which roles, file types and content kinds intersect. The usefulness of a compact record depends on the questions it still answers.

| Requirement | Evidence that must travel with the data | A superficially compact failure |
| --- | --- | --- |
| Population | Stable IDs, positive or negative presence where established, discovery outcome, independent historical scopes and dated descriptions | Applying today's roster to all earlier dates |
| Activity | Both parent classes, paths, operations, before and after bytes, inserted and removed text, applicable coverage and graph membership | One combined changes column |
| Material | The original joint file type, functional role and content kind, attached to its repository, source or channel and day | Three marginal tables that lose the intersections |
| Stock | Observed and reconstructed state, direct measurements, unchanged confirmations, ranges, family-specific clocks and limitations | A last-known number silently counted as a fresh measurement |
| Audience | Both daily count and unique pairs, separately admitted paths and referrers, observed ranks, windows and availability | Turning top lists into daily totals or blanks into zero |
| Classification | Measured coordinates plus the selected reading maps, primary sector and overlapping memberships | Replacing measurement categories with today's chart labels |
| Integrity | Status, subtotal, expected population where recorded, acquisition basis, corrections and binding of the two files | A visually complete table with no way to detect a stale companion |

The bound is all observations and descriptive data **admitted into the published collection**. It excludes operational retries, private checkpoints, credentials, unretained provider payloads and content the collector does not admit. Private navigation stays suppressed. Git paths, branches, authors, messages, file contents and file inventories do not enter either file. A publicly admitted Traffic path is a source-specific navigation observation. It is separate from Git material classification.

The term “all” cannot create unavailable observations. A lost source item, a missing bucket or a clock already reduced to a group bound remains limited. The trial preserved every physical name found at the cut. Nine of the 76 catalog names lacked physical rows. Some are restored by expansion or aggregation. Others require new evidence or a future fixture. Their absence cannot establish a series of zeros.

### 1.2 What transfers from compact statistical records

The applicable Stratbox principle is to place a distinction at the smallest scope that still lets the reader use it. A single issue can state the common date once. The channel belongs with the activity. A changing classification belongs with the measured tuple or an explicitly selected mapping. A limitation belongs with the population it actually limits.

The Tabularium office example demonstrates why the designation following a date matters. An institution observed in a region and an official territorial aggregate can share a date label while using different populations and clocks. Removing repeated administration can improve both tables. Joining unlike rows by date alone would destroy their meaning.

Wickham's account of observational units motivates a clear repository grain [S1]. W3C's tabular model distinguishes keys and interpreted values [S2]. Under a two-file ceiling, several kinds of detail must share a physical CSV. They remain separate logical relations selected by an explicit scope. The model accepts that cost to keep a usable primary table and a bounded number of files.

## 2. How a reader opens a day

### 2.1 The two entry points

| File | Row identity | First use |
| --- | --- | --- |
| `2026-12-30_REPOSITORIES.csv` | One repository ID in the issue | Open directly, filter by name or sector, inspect activity, audience and stock. |
| `2026-12-30_DETAILS.csv` | Scope and relevant coordinates within the issue | Filter to a family, join by ID, inspect the original breakdown or resolve an exception. |

These names describe the tested daily output. The 30 December primary file has 49 named columns. The first columns identify the repository, its confirmed presence, sector and assignment state. Other fields carry descriptive attributes, last push, provider size, stars, forks, subscribers, views and clones with their daily uniques. Eleven activity measures occur once for each parent class. Stock follows, with the description at the end. There are no run identifiers or per-call diagnostic columns.

In the second file the following header stays the same across the experiment.

```csv
repository_id,scope,file_type_or_item,role,kind,measure,value
```

These fictional rows show how a single reader can recover quantities with different units.

```csv
repository_id,scope,file_type_or_item,role,kind,measure,value
101,stock.observed,py,implementation,text,files_present,12
101,stock.observed,py,implementation,text,file_bytes_present,21600
102,stock.confirmed,md,documentation,text,files_present,5
101,flow.non_merge,py,implementation,text,files_modified,3
101,flow.non_merge,py,implementation,text,lines_added,64
101,linguist.observed,Python,,,github_language_bytes,19800
101,paths,/example/atlas,,,path_views,7
```

The example illustrates the syntax. In a real issue the direct or confirmed origin applies to the whole selected state family for a given ID and source. Different repositories can contribute direct and confirmed stock on the same day. A file count, byte amount and path-list count remain distinct measures.

### 2.2 Practical reading routes

| Scope or field | What the reader can select | Guard against error |
| --- | --- | --- |
| `present` | Confirmed members of the reporting cohort | Require complete discovery for a portfolio denominator. An independent evidence row does not confer membership. |
| `stock.observed`, `stock.confirmed` | Material in directly observed or validly reconfirmed stock | Take the one admissible observed vector per ID and family. Select material rows by their complete joint coordinates. |
| `stock.reconstructed` | Git-derived historical state | Keep its population separate even when every amount agrees with observed stock. |
| `flow.non_merge`, `flow.merge_first_parent` | Changes by tuple and operation, endpoint bytes, inserted and deleted text | Ordinary flow includes roots. Merge flow compares to the first parent. |
| `linguist.*` | Provider language bytes by reported language and origin | An extension-to-language mapping has a separate meaning. |
| `paths`, `referrers` | Per-repository source list item, views, uniques and recorded rank | Read each list with its own coverage. A missing rank cannot be inferred from physical row order. |
| `mapping`, `project`, `cohort` | Format group, mapped language, role grouping and memberships | Select relevant IDs with set union before reducing. Mappings apply at the declared reading edition. |
| `legacy`, `subtotal.*` | A distinct earlier population or the known amount under incomplete coverage | Keep partial amounts out of exact totals. |
| `evidence.*`, `issue` | Supporting observations, control scopes and pair identity | Exclude these from routine statistical pivots. Preserve the issued CSVs when creating a working extract. |

A material pivot starts with one scope family and one measure. Select `file_type_or_item`, `role` and `kind` together. The same field holds an item label for list or language observations, or a subject for evidence. Blank role and kind in a list record have no statistical meaning. A blank repository ID is admissible for portfolio-wide controls, a shared mapping or the issue itself.

### 2.3 A reproducible read of the complete day

The following standard-library probe assumes the tested files in the working directory. It checks the clean, complete file-count population for this date. It assumes verified pair identity and checks only this measure. Other days can require a scalar-only fallback or a refusal to form an exact sum.

```python
import csv
from collections import Counter
from pathlib import Path

def read(table):
    path = Path("2026-12-30_" + table + ".csv")
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, strict=True))

repos = {r["repository_id"]: r for r in read("REPOSITORIES")}
by_tuple = Counter()
for r in read("DETAILS"):
    if r["scope"] not in {"stock.observed", "stock.confirmed"}:
        continue
    if r["measure"] != "files_present" or not r["role"]:
        continue
    key = (r["repository_id"], r["file_type_or_item"], r["role"], r["kind"])
    assert key not in by_tuple
    by_tuple[key] = int(r["value"])

by_id = Counter()
for (rid, file_type, role, kind), amount in by_tuple.items():
    by_id[rid] += amount
assert set(by_id) == set(repos)
assert all(by_id[i] == int(r["files_present"]) for i, r in repos.items())
print(len(repos), len(by_tuple), sum(by_id.values()))
```

The observed result was 39 repositories, 338 joint stock coordinates and 38,238 tracked blob paths. This check is sensitive to a missing nonempty tuple and to adding the same coordinate twice. A different test must check the actual coordinate keys. For example, swapping two roles can leave the total unchanged.

## 3. Which dimensions survive

### 3.1 Preserve intersections before producing totals

Consider two possible inventories. Both contain six Python files and four Markdown files. Both contain six implementation files and four documentation files. If all six Python files are implementation in one inventory, and four Python files are documentation in the other, the marginal counts still agree. The number of Python implementation files is six in the first case and two in the second.

Every material coordinate in the prototype therefore keeps the stable ID, reporting day, applicable state source or Git parent channel, file type, role and kind together. Its measure completes the key. Git path identities remain outside the collection. Stored roles and kinds such as `unknown` carry information. Their amounts contribute to a complete physical total when coverage permits, while an interpretation requiring fully resolved classifications may remain uncertain.

| Question | Correct source and operation | What would go wrong |
| --- | --- | --- |
| How many text documentation files exist in a particular format? | Select the observed stock source, file count, text kind and documentation role. Map the original file types through the selected format group. | Independent totals by type and role cannot reconstruct the intersection. |
| How many ordinary operations affected data? | Filter ordinary changes and the corresponding file operation measures. The Data role group includes both data and collected data. | Adding the repository operation total again doubles the amount. |
| How much material was read or written across changes? | Distinguish before and after endpoint blob sizes from inserted and removed text bytes. Preserve the side's tuple. | Subtracting the two flows does not generally give a stock change or an amount of newly authored code. |
| How many paths changed over a month? | Daily distinct path counts can be added as path-days. Repeated work can have multiple occurrences on one path. | The archive lacks the path identities required for period-wide deduplication. |
| Which projects contributed to a portfolio view? | Resolve sector and assignment state, then union the selected project or cohort memberships. | Summing overlapping memberships gives some repositories extra weight. |

The primary file keeps the stable ID as text and a readable name. The display label is outside the identity key. One ID in the confirmed cohort has two historical labels. The grouping selected for the experiment is the taxonomy at the evidence revision applied to every date. It does not assert that a grouping was historically in force. A sector label alone cannot distinguish an explicit residual classification from an unassigned repository. The test file therefore carries `sector_assigned`.

### 3.2 Separate evidence times

The filename date identifies the UTC reporting day. It does not establish one common sampling instant. The schedule targets 02:17 UTC. At actual startup the collector fixes the latest fully closed UTC day. Git activity uses the UTC committer date within the selected reachable graph. A stock observation can include a commit from the open day. Traffic uses its source bucket date. A later acquisition or historical reconstruction has its own clock.

The observed source can have a direct block, an individual confirmation or a group confirmation excluding certain IDs. The trial materialised the confirmed values for direct reading while retaining the confirmation evidence and anchor day. A group clock can be a conservative bound. Copying it onto every member as an exact acquisition instant would overstate what is known. A last-known state without valid confirmation is outside the exact daily stock answer.

Reconstructed ranges have an independent meaning. They can support Git evidence on dates without owner discovery and even without a physical calendar file. The trial preserves inclusive range endpoints, scope, acquisition and basis where present. It does not manufacture a newly observed portfolio or expand all intervening calendar dates into empty pairs. This distinction limits how far a single historical pair can answer questions about earlier or later dates.

### 3.3 Keep the provider's source populations intact

GitHub defines UTC-aligned daily views and clones over a recent window. Popular content and referrers are independently returned top lists over a window [S3]. Preserve daily counts and uniques as a pair per family. Preserve each list's item identity, measures, available order, acquisition time and coverage. Unknown window endpoints stay unknown. Neither list is an exhaustive detail breakdown of the reporting day's views.

A requested repository might have a complete empty list, an unavailable list, an inapplicable list under the disclosure policy or a partial list. Zero item rows cannot distinguish these cases. GitHub Linguist has a similar empty-list issue but measures a different population. An observed zero, a missing list and an unknown category require different treatment even when no positive scalar is visible.

## 4. How the pair was constructed

### 4.1 Evidence cut and acceptance levels

The input was the immutable Observatory revision `7afe4e55e9f3eef6f42b33562cdbefefc30c1b1d`. All 581 calendar files, 896 repository state files and 40 descriptive files entered the test. The observation dates span 2021-03-05 through 2026-12-30 with gaps. No live Traffic acquisition, collector run, Git replay of monitored repositories or remote repair was used. The existing measurement vocabulary and reading semantics were held fixed.

| Level | Check | Meaning of success |
| --- | --- | --- |
| Structural | Pair identity, complete file names, parseable CSV, field widths and stable keys | Both parts can be addressed at one issue. |
| Statistical | Select a valid population, compare scoped answers and recompute compatible totals from detail | Tested reader questions survive the new representation. |
| Physical | Reverse the complete set of dated pairs and compare every original path and byte | Every distinction encoded in the frozen published input survived this transformation. |
| Operational | Demonstrate concurrent collection, retries, remote consistency, correction release and independent consumers | Outside this local experiment. |

The physical test is stronger than matching totals. It is also narrower than certifying that the underlying provider was complete. The trial used the frozen field catalog, the canonical CSV encoding routines and the defined ordering in its decoder. A reader needs the format definition, but reconstruction needs no parallel data store. There is no embedded dump of an old CSV, compressed payload or opaque serialized table in a field.

### 4.2 Building the primary table

1. Take the union of IDs in the dated evidence, including independent Traffic, Git history, direct stock bodies and descriptive changes. On the final cut include the IDs needed for the retained latest descriptive view. Use a single repository row and keep the membership indicator separate. A missing membership observation remains empty.
2. Select the dated presence label where available, then a supported local label or descriptive fallback. Preserve label differences in the detail evidence. Bind dated descriptive changes independently of the latest view. Keep the descriptive reference clock and any retained historical source revision.
3. Read canonical logical observations after resolving repeat markers, compact empty channels, proven scalar zeros and state confirmations. Use single-ID, single-day, single-channel queries at the fixed revision with no additional history watermark. Use the observed, confirmed partition policy for primary stock. Keep reconstructed evidence distinct.
4. Fill amounts only from exact answers. The tested activity columns for each channel cover commits, distinct paths, operation occurrences, bytes before and after, lines added and deleted, characters added and deleted, and text bytes added and deleted. Material operation kinds remain in the detail rows. Partial known totals go to scoped subtotal records.
5. Sort textual IDs by their numeric order. Write UTF-8 CSV with a header, comma separation, standard quote escaping and LF termination. The experimental writer omits primary columns empty over the whole issue, except identity. Readers bind by column name. A missing column does not confer zero. The design trade-off of this choice is measured in §6.

### 4.3 Building the detail table

The detail row is a tagged observation. A control and a measured quantity are different kinds of observation. The tag is part of the key. A stock tuple, a top-list item, a language, a portfolio mapping and a provenance statement cannot collide by sharing one label.

| Record group | Physical treatment in the experiment | Inverse condition |
| --- | --- | --- |
| Direct scalar | Lift an original value into its matching primary column only when its scope and value agree. | Restore only quantities physically present under the supported suppression rules. A stored zero may need an explicit marker. |
| Direct material | Keep one value for its exact tuple, measure and scope. | Preserve explicit text zeros, scalar fallbacks and the difference between absent coordinates and measured zero. |
| Confirmed state | Copy the confirmed material and language values into readable scopes and retain the original family anchor and confirmation. | During reconstruction do not turn the copied values into a second direct state block. |
| Evidence | Record controls, amounts, clocks, status, denominators, reasons, source windows, graph bases, range endpoints and exclusion sets in typed rows. | Preserve empty controls and the distinction between an inherited and an independently supplied field. |
| Descriptions | Preserve latest and dated occurrences even where the vector agrees with the primary row. | Restore original occurrence dates, observation times, clock bases, archived commit references and literal text. |
| Reading maps | Carry the classification edition, observed type mappings, role groups, sector assignment and applicable memberships. | Recompute selected reporting cuts without replacing the original measured categories. |
| Issue binding | Carry the day, evidence revision, layout identifier and two integrity checks inside the second CSV. | Detect accidental mismatches, missing members and altered values without a third file. |

For a partial material scope, the measured values remain available under their original axes. Their presence does not upgrade the scope. Read the control and any narrower qualification before reducing. Where an applicable exhaustive control proves a suppressed zero, that zero may be restored. An empty set of details by itself proves nothing about completeness.

### 4.4 Reversibility and the two-file boundary

The prototype used the following conventions to make a reversal test possible. These describe an experiment. A maintained implementation would need a versioned reader with equivalent tests.

1. For a day, expand label and clock repeats within their legal partitions before moving fields. State source continuation is resolved per ordered source-family block. A physical state row and an expanded confirmation are distinguishable throughout.
2. Bind calendar metadata to the day or the Git channel and state metadata to its source. Use complete status by default for ordinary admitted quantities. Item and language details can inherit their parent status. A control without an amount can carry its status as its value. Record exceptions when a field differs from its applicable default.
3. Share a recurring acquisition time or channel basis only inside its repository and scope. Override that value explicitly for differing metrics. Keep source-clock, run-start proxy and reconstruction semantics. The experimental marker `stored_zero` denotes a physically retained scalar zero. The token U+007E in a technical override denotes an explicitly empty attribute. It must remain distinct from literal source strings.
4. Resolve confirmations against the observed family and its retained date. A positive primary amount copied from a confirmed family does not create a physical row for that day. Earlier source state and range records remain in their corresponding dated pairs. The historical corpus therefore supports chronological reconstruction.
5. Reverse lifted fields, rebuild the original calendar and state blocks in canonical key order, and restore scoped repeats. Regroup dated description changes by repository and year. Restore latest descriptive rows in numeric ID order and the original all-fields-quoted descriptive encoding. Compare complete reconstructed bytes with independently read inputs.
6. Retain the reader's original field vocabulary and ordering. The permissibility of factoring a clock depends on the data. A future case with two item-specific or tuple-specific qualifiers that share the same coarse override key must use the full coordinate or fail closed. Silently accepting the last one would destroy evidence.

The issue description uses a primary-file SHA-256 digest and a second digest over the ordered detail body excluding its own digest row. The trial canonicalises detail order for validation. A normal sort in a viewer is harmless. Persistently rewriting the primary CSV, even to reorder it, changes its byte digest. A new valid publication must rebind the pair. These checks detect accidental damage. They do not authenticate a publisher or prevent coordinated rewriting. The external revision identifies the release. The internal checks tie its component files together.

## 5. What the experiment established

### 5.1 The 30 December issue

| File | Rows | Columns | Bytes | Interpretation |
| --- | ---: | ---: | ---: | --- |
| REPOSITORIES | 39 | 49 | 12,396 | 23 of 1,911 cells were empty. Six were descriptions, 17 were unresolved or inapplicable quantities. |
| DETAILS | 3,334 | 7 | 229,930 | Every row had a measure and a value. Inapplicable coordinates account for empty fields. |
| Pair | 3,373 | Two schemas | 242,326 | One complete published-day representation, including readable confirmed detail. |

The row count in the second file is a real usability cost. Select by scope before inspecting values. The first 1,829 rows are statistical details, subtotals or reading maps. The final 1,505 are supporting evidence and issue fields. For a simple pivot, a reader can select the already validated exact data by scope. They are necessary to challenge missing data or reconstruct this edition.

| Scope group | Detail rows | What was actually present |
| --- | ---: | --- |
| Direct stock | 557 | 151 joint coordinates |
| Confirmed stock | 728 | 187 joint coordinates |
| Ordinary flow | 288 | 47 joint coordinates |
| First-parent merge flow | 0 | All 39 merge counts were established as zero. The channel and its evidence survive. |
| Known stock subtotals | 2 | Measured lines and characters under incomplete text coverage |
| Linguist | 31 | Seven directly supplied language amounts and 24 confirmed, spanning ten distinct labels |
| Popular paths | 90 | 30 admitted items with rank, views and unique views |
| Referrers | 21 | Seven repository-item observations with the same three measures |
| Reading maps and memberships | 112 | 34 language mappings, 34 format mappings, 13 role mappings, 11 project and 20 cohort memberships |
| Controls and provenance | 1,500 | Calendar, source, channel, confirmation and descriptive evidence |
| Issue binding | 5 | Issue day, layout, evidence revision and integrity checks |

The joint measurements cover 34 observed file types, 13 roles and three content kinds. The stock distinguishes text, binary and unknown. Two of 39 sector results use the unassigned route. There were 195 observed state family selections, made up of 43 directly supplied blocks and 152 confirmations. A reader who opened only physically changed stock bodies would miss much of this day.

There were 39 inapplicable LFS coverage controls. No LFS payload amount was invented. The observed tree text family had one partial repository scope. Its 18 measured text coordinates supplied known lines and characters but the overall exact fields remained empty. The day also contained partial ordinary text work under a run budget limitation. An absence of text change values on the affected scope cannot be treated as inactivity.

### 5.2 Independent reductions on the published pair

A separate pass read the two test CSVs without consulting the source amounts and compared reductions against populated primary totals. Empty sums were used only on the already established exact scopes at this cut. The operation sum uses the mutually exclusive operation measures, excluding other quantities in the same rows.

| Recalculation | Exact comparisons | Disagreements |
| --- | ---: | ---: |
| Stock files and bytes over joint material keys | 78 | 0 |
| Stock lines and characters over exact scopes | 76 | 0 |
| Operation counts and before and after endpoint byte amounts, both channels | 234 | 0 |
| Added lines, characters and text bytes, both channels | 231 | 0 |
| Deleted lines, characters and text bytes, both channels | 222 | 0 |
| **Total** | **841** | **0** |

The test also checked the uniqueness of the material coordinate plus measure key and the bounds on both Traffic pairs. The sum of observed file bytes across repository stocks was 5,548,740,631 at this cut. The underlying term counts bytes by tracked path. The sum is not the size of unique content or a Git pack.

The checks do not claim independent acquisition. Both representations descend from the same collected evidence. The two-file read tests additive agreement. The physical comparison tests preservation of identity and distinctions that totals can miss.

### 5.3 Full-corpus round trip

| Input and output | Observed result |
| --- | --- |
| Calendar input | 581 CSVs with 85,549 physical records |
| State input | 896 CSVs with 50,097 physical records |
| Descriptive input | One latest file with 39 rows and 39 history partitions with 50 dated changes |
| Dated output | 581 pairs, exactly 1,162 CSVs, all with data rows |
| Repository rows | 4,468, including 3,286 positive discovery members and 1,182 independent evidence rows |
| Detail rows | 266,630, including 64,422 stock, 32,419 flow and 2,127 legacy records |
| Recovery | The same 1,517 paths and 11,287,652 original bytes, zero file differences |

The 581 dates are reporting labels on the physical source partitions. Only 100 have complete discovery. Of the others, 287 explicitly lack observation of that cohort and 194 have no discovery control. Each issue was allowed to carry meaningful independent evidence. Excluding the latter dates would have discarded much of the historical collection.

Using every possible field on each historical date would have generated avoidable blanks. The experimental presence-based policy produced 12 observed column counts, ranging from four to 49. A stable consumer should use declared field names, understand permissible absent families and reject unknown semantics. Column count alone cannot identify a schema. A fixed primary header is preferable if an operational reader cannot handle optional columns safely.

The check included sparse history, both sources of stock, range evidence, metadata changes, older activity measures, conditional zeros and the day with incomplete discovery between 1 and 3 December. It did not establish the performance of continuous generation or the validity of an unobserved future shape.

### 5.4 Damage and stale-file challenges

The reader accepted the original pair and a reversal of detail rows after canonical ordering. It rejected each of the following modifications to the 30 December issue.

| Challenge | Failure detected |
| --- | --- |
| Remove the final integrity record or drop a material record | Incomplete binding or altered body |
| Duplicate an existing detail | Unexpected additional content |
| Remove one repository from the primary table | Primary digest mismatch |
| Substitute only the 29 December primary or only its details | Different evidence issue |
| Claim 29 December for the unchanged pair | Wrong issue day |
| Change a measurement name while preserving CSV syntax | Altered detail content |

A complete replacement of both files with a consistent earlier edition needs a freshness check against the intended publication revision. A valid pair cannot prove it is the newest pair. A further necessary challenge is a validly formed but semantically wrong file produced by a faulty writer. Digests do not replace the scoped reductions and independent checks above.

## 6. Where compactness costs space

### 6.1 Equal-content comparison with a single plain CSV

For a fair single-file alternative, use the same seven-column detail form. Add primary field names with their order, one identity and order row per repository, and one row per nonempty primary field other than ID. Retain the issue checks and all detail rows. Parse back into two streams and require exact equality to both trial streams. That check passed for all 581 dates. A different single-file encoding might do better. This comparator isolates what the primary matrix saves.

| Layout | Files over these dates | Data rows | Total raw bytes | Raw bytes on 30 December |
| --- | ---: | ---: | ---: | ---: |
| Universal long comparison | 581 | 441,006 | 27,147,721 | 324,129 |
| Two-file trial | 1,162 | 271,098 | 20,050,445 | 242,326 |
| Primary portion of the trial | 581 | 4,468 | 1,271,813 | 12,396 |
| Detail portion of the trial | 581 | 266,630 | 18,778,632 | 229,930 |

The pair saved **26.14%** of raw bytes against the tested single-file representation and 25.24% on the last day. It gives a regular table for repository questions without requiring a pivot. A single physical file remains attractive for simple atomic download, but its extra rows and repeated field labels have a measurable cost.

### 6.2 Why this still exceeds current storage

The original published observation and description files totalled 11,287,652 bytes. The paired representation grew by 8,762,793 bytes. It materialises confirmed values for direct daily reading, repeats some usable aggregates alongside their breakdowns, brings descriptions and analytical mappings into the issue, and makes previously implicit proof explicit. This is a genuine disadvantage if total bytes dominate. A claim of archive-wide savings would be incorrect.

The trial spent 10,224,546 bytes on the 142,293 evidence and issue rows alone, about 51.0% of its total raw size. The remaining bytes include the primary table, details, measurements, reading maps and headers. Simply deleting the evidence would remove the distinctions needed to prove completeness. The largest optimisation opportunity lies in avoiding repetition of shared proof without creating an external store.

| Candidate | Likely saving or benefit | Cost and evidence required |
| --- | --- | --- |
| Shared defaults for correctly bounded families | Fewer repeated status, clock-basis and reason rows | Validate membership and overrides, including exceptions inside an otherwise complete family. |
| Use separate typed numeric columns for dense stock measures inside DETAILS | Fewer repeated tuple keys | Evaluate structural blanks for list and control rows, mixed scopes and scalar fallback. Keep a single proper header. |
| Move repeated type definitions into the in-file mapping scope | Smaller repeated vocabulary | Maintain obvious names and complete local resolution even after a sort. Recheck readability with a spreadsheet import. |
| Emit only moved state and a reference to yesterday | Strong reduction of repeated quantities | Fails the self-contained daily reading goal when a confirmed vector is needed. Retain only as a comparison. |
| Drop zero rows, merge controls or status-qualified subtotals | Attractive superficial reduction | Reject when a quiet repository, missing amount or independent source becomes indistinguishable. |
| Opaque serialized cells or an external evidence bundle | Shifts the apparent byte cost | Reject. Data must remain inspectable as CSV and the delivery must fit within the two dated files. |

The experiment did not measure Git pack growth, file-opening speed or maintenance costs. A smaller file count does not settle those questions. For this use, compare the cost of extracting a particular intersection, the number of repeated service fields, the frequency of genuine missing observations, total bytes and reversibility together.

## 7. How daily corrections should work

### 7.1 One consistent publication

A future collection should freeze the reporting day once, establish the admissible evidence and construct the pair for that day and for any affected prior days. A date prefix alone cannot establish that two downloads belong to the same revision. The prototype uses an in-band issue record with the common UTC date and revision, the layout and the two checks. Version identification supports reproducibility across changes [S4]. No separate manifest or status file is required.

| Change | Affected record set and safe treatment |
| --- | --- |
| Scheduled collection or a rerun | Retain confirmed pairs including zeros. Complete only unresolved eligible evidence. Reproduce the same logical records for identical inputs and definition. |
| Later exact views evidence | Revisit the original UTC bucket and bind the actual later acquisition clock. Reissue its pair consistently. |
| Omitted clones | Keep the actual omission under the present policy. A later views result cannot identify a clone count. |
| Git membership revision | Retract superseded quantities, keep pending coverage explicit and update every date whose answer changes, including range-dependent dates. |
| State correction | Determine which later confirmations depend on the older vector. Preserve the earlier confirmed meaning before replacing the anchor. |
| Revised grouping | Keep measured tuples and IDs stable. Declare the mapping edition separately from the measurement clock. A chart regrouping cannot rewrite physical history. |
| Partial publication | Withhold the inconsistent revision. Keep the last verified issue visibly dated and distinguish pending work from confirmed current data. |

The existing older-views rule is particularly narrow. It can complete a recorded `not_observed` and `bucket_omitted` views control from an exact eligible match within the previous 14 closed UTC days. It does not license updating historical clones, replacing a complete zero, filling an old missing control or copying a rolling count.

### 7.2 Avoid introducing a second permanent representation

The target under the stated constraint is a dated pair that owns the complete persisted observations for its day. The comparison used today's source representation as a test oracle. A design that permanently required that source in parallel would fail the purpose of this research. Software and a versioned interpretation contract can remain separate from the data. The operational history of the pairs can rely on repository versioning rather than additional date-suffixed copies or a side archive.

The current writer has its own admissible paths, publication verification, historical reconciliation and consumer interfaces. The proposed layout would need to pass those controls and produce equivalent results for those readers. In particular, Observatory measures its own repository. The chosen data paths and the replacement of old data affect future tree size, material role assignment and the measured change history. Those effects should be quantified before adopting a physical replacement.

## 8. Assessment and remaining decisions

**Prefer the two regular CSVs for the complete daily product.** The primary matrix preserves a recognisable portfolio table. The companion keeps joint dimensions, variable-length source populations and scoped evidence. The file-count limit is satisfied even on incomplete dates. A separate summary file, exception attachment, lookup download or compressed delivery would exceed the stated model.

The working prototype is a preservation benchmark. The amount of technical detail in the second table is its principal weakness. Optimising that representation is worthwhile only while the same files remain sufficient to recover the full measured content and to perform direct analysis.

| Acceptance question | Evidence now | Remaining condition |
| --- | --- | --- |
| Can all stored observations and descriptions fit? | Yes at the measured revision, with byte-identical recovery across every input CSV. | Exercise all catalog variants, new statuses, literal overrides, item-specific clocks and partially supplied controls. |
| Are the useful breakdowns directly accessible? | Yes for the demonstrated day, including joint material coordinates and independent provider populations. | Test additional days with active merges, partial discovery, source overlap and changes to the classification vocabulary. |
| Is the pair complete in isolation? | The demonstrated day supports direct observed stock and activity reading. Earlier range-based history and issue evolution require the corresponding dated pairs. | Decide how much applicable reconstructed state to materialise on otherwise unobserved dates. Never infer a historical scan. |
| Is it compact enough to replace the current writer? | The primary is dense and the pair is smaller than the tested universal long form. It uses more bytes than today's storage. | Measure a leaner proof representation, Git growth over consecutive changes, publication time and reader cost. |
| Can existing production storage be removed now? | No disposal or conversion was performed or validated operationally. | Require independent semantic replay, failure recovery, a verified publication boundary and a separate decision on implementation. |

This scope is sufficiently tested to distinguish the complete daily product from a selected activity view. Further work is most valuable where it can change that assessment, particularly on the cost of repeated proof, unsupported source shapes, user comprehension of the mixed detail table and verified publication across corrections.

## 9. External sources

The following sources were checked on 2026-12-31. The quantitative results above come from the stated local experiment.

| Reference | Source and specific contribution |
| --- | --- |
| S1 | [Hadley Wickham, Tidy Data, Journal of Statistical Software 59(10)](https://www.jstatsoft.org/article/view/v059i10) explains why different observational units should remain distinguishable and why variables in a stable population work well as columns. |
| S2 | [W3C, Model for Tabular Data and Metadata on the Web](https://www.w3.org/TR/tabular-data-model/) distinguishes cell text, interpreted values and primary keys. [W3C, Metadata Vocabulary for Tabular Data](https://www.w3.org/TR/tabular-metadata/) defines references between table keys. These concepts support the join and the separation of lexical blanks from statistical absence. |
| S3 | [GitHub, REST API endpoints for repository traffic](https://docs.github.com/en/rest/metrics/traffic) describes the daily and weekly views and clones buckets, their UTC alignment and the different scope of popular path and referrer lists. |
| S4 | [W3C, Data on the Web Best Practices](https://www.w3.org/TR/dwbp/) recommends version indicators and a history of versions. This supports identifying editions independently from their reporting dates. The exact two-file integrity mechanism is a local proposal. |
