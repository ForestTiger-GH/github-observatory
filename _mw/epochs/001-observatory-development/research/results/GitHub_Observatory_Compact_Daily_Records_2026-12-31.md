# GitHub Observatory — Compact daily CSV records with recoverable evidence

**Research date** 2026-12-31 · **Evidence through** 2026-12-30 UTC · **Subject** Daily repository activity, Traffic, coverage and lossless storage · **Status** Research result and tested proposal

**Give the reader one dated table with one row per discovered repository.** The strongest candidate has a readable name, a stable ID and eight daily counts. On 30 December it held 39 repositories in 2,320 bytes, with all 312 amounts established. Across 100 confirmed discovery dates, 25,656 of 26,288 amounts were exact (97.60%). The table is ready for direct reading in a CSV viewer or notebook. The archive would still answer when, how and with what coverage each amount became known.

**Most gaps in these eight measures came from missing Traffic evidence.** In a replay of first publications, 252 missing views pairs subsequently became 212 zero pairs and 40 positive pairs. Filling those gaps with zeros would have concealed real activity. The recommendation is to produce a reproducible daily record from admitted evidence, refresh affected dates, and keep proof available outside the ordinary rows. This study tested the representation locally. It changes no collection, publication, retention or historical repair policy.

## Contents

1. **The daily record** — inspect the proposed table and what its columns answer.
2. **Lessons from bank office records** — separate useful compactness from the appearance of completeness.
3. **Population and evidence** — reproduce the sample and distinguish three kinds of absence.
4. **Eight measures under test** — compare utility, coverage, alternative widths and quiet days.
5. **What arrived late** — compare first publications with the later archive and assess recovery.
6. **Competing CSV layouts** — measure the same answers under different encodings.
7. **Keeping evidence recoverable** — determine what may leave the visible table and test failures.
8. **Where the other observations belong** — preserve current and potential readers beyond the daily table.
9. **Lossless archive experiment** — compare physical layouts while retaining every input byte.
10. **Daily operation and verification** — define the consequences for publication, corrections and testing.
11. **Assessment and limits** — separate supported conclusions from remaining choices.
12. **External sources** — locate publisher definitions, comparative methods and counterevidence.

## 1. The daily record

### 1.1 What an analyst should be able to open

The immediate question is simple. Which repositories were in the observed portfolio for this closed UTC day, what work was recorded, and how much audience activity did GitHub report? An analyst should be able to sort a column, compare two repositories or load the file in a notebook without interpreting collection controls.

A candidate designation is `YYYY-MM-DD_ACTIVITY.csv` in a year directory shared by related statistical tables. The date identifies the UTC reporting day. The full designation selects the population and the meanings of the measures. The example uses fictional names and numbers.

```csv
repository,repository_id,commits_non_merge,commits_merge,changes_non_merge,paths_non_merge,views,unique_views,clones,unique_clones
example/atlas,101,3,1,7,5,12,4,0,0
example/birch,102,0,0,0,0,0,0,,
example/cedar,103,0,0,0,0,0,0,0,0
```

Atlas had seven file operations on five distinct primary paths. Its merge is visible separately. Birch has an exact zero for views and lacks an exact clones pair. Cedar belongs in the population even though each selected count is zero. A reader who wants only active rows can filter after establishing the population.

### 1.2 What each column earns

| Column | Meaning within the day | Why retain it |
| --- | --- | --- |
| `repository` | Qualified display label on the dated presence observation | A person can recognise the repository without a lookup. Historical labels survive a rename. |
| `repository_id` | Stable repository identifier, read as text | Joins across dates, renames and alternative extracts remain possible. |
| `commits_non_merge` | Reachable root and single-parent commits by UTC committer date | Separates ordinary development from integration. |
| `commits_merge` | Reachable commits with multiple parents in the merge channel | Retains the second disjoint part of the census. A reader can sum the two exact counts when appropriate. |
| `changes_non_merge` | File change occurrences across ordinary commits, including roots | Repeated work on a path remains visible. |
| `paths_non_merge` | Distinct primary paths touched in that same repository, day and channel | Describes breadth without counting repeated work twice. A sum over dates counts path-days. |
| `views` | GitHub views in the admitted daily bucket | Measures visits on that repository and date. |
| `unique_views` | Corresponding provider-reported daily unique count | Preserves a separate question about reach. |
| `clones` | GitHub clone count in the admitted daily bucket | Preserves distribution activity. GitHub describes full clones and excludes fetches [S8]. |
| `unique_clones` | Corresponding provider-reported daily unique count | Retains reach within the same bucket. |

The operation and path counts exclude first-parent merge changes. A deletion contributes its source path, other operations their primary destination. An edited move can appear as two operations under the current detection policy. No Git paths are exposed. A zero in these two columns alongside a merge is plausible. It says nothing about the amount of integration work.

A sum of daily uniques cannot identify distinct people over a week or across projects. An exact repository-day audience count also says little about motive or automation. Rankings, popularity scores, rates, portfolio labels and estimated costs are separate interpretations. They have no place in this record.

## 2. Lessons from bank office records

### 2.1 Preserve the smallest scope that still answers the question

The design direction in Stratbox treats records as useful statistical observations that can be read directly and can also feed a harmonised database or a particular report. A recognisable table can carry shared definitions once. An individual difference must stay attached to the observation it changes. A source location needed for audit can be resolved separately. Harmonisation at extraction is worthwhile where the meaning is known and useful. Cross-series alignment can wait for the consumer that can justify it.

Apply a removal test. Take two admissible inputs that give different correct answers. If moving or deleting a field makes their outputs indistinguishable, the reader still needs that distinction somewhere. Try the test again after copying a file, extracting one row, combining dates, changing the unit or replacing an issue. A value that happens to be constant in the sample has weaker support than a constant defined by the table.

### 2.2 What the Tabularium example actually preserves

The Bank of Russia publishes a table identifying institutions within regions [S1] and a separate territorial presence series with dated reference releases [S2]. A local census of both Tabularium series used all dated files available on 31 December. Strict CSV parsing counted records after the header. Measure cells exclude the first five columns in the institution table and the first three in the territorial table. A blank is the empty parsed string. The zero count uses the literal token `0`.

| Series | Dated files | Rows | Header variants | Measure cells | Blanks | Literal zeros |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Institution by region | 87 | 203,556 | 2 | 891,003 | 436,956 | 0 |
| Territorial release | 90 | 8,120 | 5 | 49,312 | 0 | 9,429 |

The institution labels range from 2020-03-28 to 2026-12-31. Automated observations use the UTC+03 capture day. Earlier supplied dates have weaker clock evidence. The territorial series covers monthly reference dates from 2019-07-01 through 2026-12-01. Four date labels occur in both series. Only 72 distinct byte sequences occur among the 87 institution observations. Keeping all dated occurrences preserves repeated observations even when content stays unchanged.

The institution series has **49.04% empty measure fields**. Its practical strength comes from a recognisable row and compact, meaningful headers. Filling its blanks would invent a convention. The territorial series also contains one footnote-marked amount. Coercing every field to an integer would either lose the annotation or turn a supplied value into an unexplained gap. Absence of an entire historical category has a third meaning.

Both tables retain a source row locator and a territorial section. Section context may distinguish otherwise similar rows. It cannot safely depend on a preceding row after sorting. The territorial file retains the national total and may include overlapping geographical levels. Summing every row would double count. Formula evidence and repeated issue information can live separately if the binding survives. Stratbox and Tabularium share this use case and are related evidence. The office counts establish properties of those extracts only.

### 2.3 Transfer the design principle to Observatory

A repository-day is a useful shared unit for several daily counts. An observed head, a Linguist category, a material tuple and an item in a rolling audience list have other units. Wickham's separation of observational units supports this distinction [S3]. SDMX distinguishes attributes associated with observations, groups or dimensions [S4]. Neither determines how many files to publish.

Observatory constructs its daily row from several sources. It has no single original spreadsheet row to preserve. The analogue of a useful source locator is the combination of evidence revision, day, stable ID, measure and scope. The analogue of an administrative burden is a repeated run identifier or acquisition timestamp copied into every statistical row. A previous bank office issue cannot prove that a new observation occurred today. A repository state likewise requires a valid confirmation or a declared last-known policy.

## 3. Population and evidence

### 3.1 Reproducible boundary

The experiment used Observatory revision `7afe4e55e9f3eef6f42b33562cdbefefc30c1b1d` and the reader and field definitions at that revision. The evidence ends at the closed UTC day 2026-12-30. An author check ran the read-only archive validator with its metadata and state confirmation checks and returned 896 state files. Local comparisons used Python 3.12.16 and the standard library. The experiment used the published archive without running the collector, requesting live Traffic or modifying history.

| Layout | Files | Data records | Fields | Empty physical fields | Literal repeat markers |
| --- | ---: | ---: | ---: | ---: | ---: |
| Calendar | 581 | 85,549 | 19 | 1,006,196 of 1,625,431 | 91,986 |
| Repository state | 896 | 50,097 | 11 | 260,425 of 551,067 | 11,652 |

These are CSV fields after parsing, excluding headers. In a Traffic row the material dimensions have no job. Some controls carry a status without an amount. Certain details inherit their clock. A blank source in a state block continues that block. The literal repeat marker resolves a preceding nonempty field only within its allowed scope. Sorting the physical rows before decoding them can change the answer. The calendar's 61.90% empty fields cannot estimate observation failure.

### 3.2 Which dates and repositories qualify

Calendar files extend from 2021-03-05 to 2026-12-30. Only 100 have complete discovery. Another 287 explicitly lack observation of that population and 194 have no discovery control. The portfolio experiment uses the 100 confirmed dates between 21 September and 30 December 2026. Within this interval 2 December lacks a confirmed scan. Evidence outside this cohort remains usable for other questions.

The scan at acquisition establishes the credential-visible cohort assigned to a reporting day. It makes no claim to a census at exactly midnight. Take all positive presence records and require unique IDs and equality with the declared count. Within this sample there were 23 to 39 IDs per date, 3,286 repository-days, 39 IDs and 40 qualified labels. One ID had two labels over time. Each qualifying row had a dated name.

| Selection | Observed consequence | Disposition |
| --- | --- | --- |
| Today's 39 IDs on each of 100 dates | 3,900 rows, 614 outside the contemporaneous populations | Useful only as a separately declared retrospective cohort. |
| Rows with Traffic controls | For each daily family, 103 controls outside the positive sets and 30 members without controls | Preserve the independent evidence. Do not let a successful call determine membership. |
| Positive members on a complete scan | 3,286 rows, including unobserved values | Use for the dated portfolio record. |
| Explicit IDs on 2 December | 35 complete controls in each Traffic family, with unobserved discovery | An explicit-set extract remains possible. An owner-wide total lacks a denominator. |

An unknown population warrants a visible issue-level gap. A certified empty population can support a header-only table with positive evidence of zero members. An incomplete scan cannot. A new repository discovered after the reporting day may lack applicable source data for that day. Its presence alone proves no historical activity or zero.

### 3.3 How the quantities were obtained

1. Open a single immutable read context covering the archive. Enumerate physical calendar dates and expand the daily representation before taking membership or measures.
2. For each confirmed date and ID, query one measure and channel at a time through `analytics.query`. Use the reporting date alone, no dimension filter and no later history watermark. Take a number only from the exact result. Retain the single scope's status, known amount and reason separately for comparison. The state challenges use the observed source on the requested partition with no last-known fallback.
3. For each selected coordinate, independently read the physical CSV with a strict CSV reader. For Traffic check the control, paired amounts, order bounds and admissible suppression of a complete zero pair. For Git compare disjoint commit counts, the sum of operation categories and distinct path counts. Check for an applicable complete reconstruction interval when direct history is absent.
4. Sort by numeric ID for deterministic output while preserving identifier text. Write, parse back, match identities and compare every selected cell against the scoped result. Challenge the population and missing-value handling separately.

The second calculation found 1,534 repository-days with flow range evidence in place of a direct daily census, 1,309 with an ordinary-channel empty marker and 441 with ordinary flow controls. These account for the 3,284 resolved Git rows. Two lacked verified history. Ignoring ranges would have discarded almost half the potential rows just for this reason.

The physical check corroborates the quantities at this revision. It uses the same archived observations and underlying definitions. It does not independently establish a provider response, Git graph membership or complete coverage in a later revision. A stricter history watermark is a different query.

### 3.4 Reproduce the fully measured example

This read-only Python probe produced the 30 December table byte for byte. It runs from the Observatory root at the stated revision with `scripts` on the Python import path and assertions enabled. It keeps the result in memory. It deliberately stops on any unresolved amount because it checks one fully measured day. The broader experiment in §6 accepts qualified gaps and checks each one.

```python
import csv
import io
from pathlib import Path
import analytics
import daily

root = Path("observations")
day = "2026-12-30"
ctx = analytics.ReadContext(root, day, day)
rows = daily.read_day(root, day)
scan, = [r for r in rows if r["metric"] == "coverage.discovery"]
members = [r for r in rows if r["metric"] == "repository_present" and r["value"] == "1"]
assert scan["status"] == "complete"
assert len(members) == len({r["repository_id"] for r in members}) == int(scan["value"])
fields = {
    "commits_non_merge": ("commits", "non_merge"),
    "commits_merge": ("commits", "merge_first_parent"),
    "changes_non_merge": ("file_change_occurrences", "non_merge"),
    "paths_non_merge": ("unique_changed_paths", "non_merge"),
    **{m: (m, None) for m in ("views", "unique_views", "clones", "unique_clones")},
}
stream = io.StringIO(newline="")
writer = csv.writer(stream, lineterminator="\n")
writer.writerow(["repository", "repository_id", *fields])
for member in sorted(members, key=lambda r: int(r["repository_id"])):
    rid = member["repository_id"]
    assert member["repository"] and member["status"] == "complete"
    values = []
    for metric, channel in fields.values():
        answer = analytics.query(root, metric, day, repository_ids=[rid],
                                 channel=channel, context=ctx)
        assert answer.status == "complete" and type(answer.exact) is int
        values.append(answer.exact)
    writer.writerow([member["repository"], rid, *values])
payload = stream.getvalue().encode("utf-8")
assert len(payload) == 2320
```

## 4. Eight measures under test

### 4.1 Individual fields and mixed coverage

| Daily measure | Exact | Of which zero | No exact amount | Interpretation of gaps |
| --- | ---: | ---: | ---: | --- |
| Ordinary commits | 3,284 | 2,843 | 2 | History unverified |
| Merge commits | 3,284 | 3,272 | 2 | History unverified |
| Ordinary file operations | 3,284 | 2,843 | 2 | History unverified |
| Ordinary distinct paths | 3,284 | 2,843 | 2 | History unverified |
| Views | 3,256 | 2,825 | 30 | No family control |
| Unique views | 3,256 | 2,825 | 30 | Same missing pair |
| Clones | 3,004 | 1,764 | 282 | 30 absent controls and 252 explicit omissions |
| Unique clones | 3,004 | 1,764 | 282 | Same missing pair |
| **All amounts** | **25,656** | **20,979** | **632** | **26,288 possible cells** |

There were 4,677 positive numbers. None of the 20,979 exact zeros had a literal corresponding zero scalar for that ID, field and channel in the day's physical rows. The inference depends on the relevant proof for each family. For example, 2,825 complete views pairs and 1,764 complete clones pairs had both amounts physically absent. An ordinary pivot of rows with numbers would erase these pairs.

All eight counts were exact for **3,002 of 3,286 rows** (91.36%) and for every member on **67 of 100 dates**. Of the 284 affected rows, 252 lacked only clones, 30 lacked both Traffic families, and two lacked the Git measures. On 9, 10 and 14 December the entire clones pair was absent across the day's population. In December through the 30th, just 810 of 1,063 eligible rows had an exact clones pair. This concentration matters more to a reader of a single daily file than the overall fill rate.

The archive contains 1,577 rows with all eight counts confirmed zero. Removing these would drop 47.99% of the population and make silence look like nonmembership. A filtered activity list is a valid derivative only if the population remains available. A further 204 rows distinguish operations from distinct paths. Twelve record positive merge counts. The small number of positive merges is poor grounds for losing that channel.

### 4.2 Which additions improve the table

The following comparisons change only the field selection over the same 3,286 IDs and dates. They test scope and daily usability. The largest selection deliberately crosses the boundary between flows and stocks.

| Fields | Cumulative contents | Exact amounts | Fully populated rows | Fully populated days |
| --- | --- | ---: | ---: | ---: |
| 6 | Two commit classes and two Traffic pairs | 19,088 / 19,716 | 3,002 | 67 |
| 8 | Add ordinary operations and distinct paths | 25,656 / 26,288 | 3,002 | 67 |
| 10 | Add ordinary before and after blob bytes | 32,224 / 32,860 | 3,002 | 67 |
| 14 | Add ordinary lines added and deleted, merge operations and paths | 45,249 / 46,004 | 2,914 | 28 |
| 19 | Add observed files, file bytes, stars, forks and reachable commits | 59,364 / 62,434 | 783 | 5 |

A larger denominator can improve the percentage of exact amounts while the count of usable whole days falls. With 14 measures, 98.36% of amounts were exact but only 28 days were fully populated. A target phrased solely as a percentage of nonempty values rewards irrelevant columns.

The eight-field choice serves activity, breadth and audience together. Six fields suffice for a reader concerned only with commits and Traffic. The ten-field version has a strong case for an engineering volume reader, at the same observed day coverage. Before and after bytes measure full endpoints over occurrences. They are easy to mistake for newly written bytes or net stock growth. Retain them in a dedicated engineering view unless that use becomes routine.

The wider test exposed 14 partial added-line scopes, two with known positive subtotals. Deleted lines had 85 inapplicable and 12 partial scopes. Observed file byte totals lacked exact evidence on 2,223 rows. A single generic zero or a blanket last-known rule would misstate several different conditions. This is a reason to separate populations and include proper status handling even though the eight-field sample only exhibited complete or unobserved amounts.

## 5. What arrived late

### 5.1 The initial daily issue and the revised record

GitHub describes views and clones as recent 14-day series with UTC-aligned buckets. Its popular content and referral endpoints give top lists over a window [S7]. Those definitions do not guarantee that an absent bucket means zero or that every target is final at collection time. A public report of a stale Traffic window across interfaces is a useful failure scenario [S9]. It cannot explain any particular omission in this archive.

The local test compared each of 24 consecutive target-day publications from 7 to 30 December with the corresponding calendar file at the study cut. Select the collection commit by its dated subject, read the target file at that revision, and compare the two Traffic families by stable ID on the final confirmed cohort. Use the same physical pair decoder at both ends. This covers 886 repository-days per family. It measures published outcomes, excluding uncommitted attempts.

| Pair | Initial complete | Initial explicit omissions | Initial absent controls | Became exact later | Still without an exact pair |
| --- | ---: | ---: | ---: | ---: | ---: |
| Views | 633 | 252 | 1 | 252 | 1 |
| Clones | 633 | 252 | 1 | 0 | 253 |

Fifteen target dates changed. Of the 252 recovered views pairs, 212 became zero and 40 became positive. The final acquisition date followed the bucket date by two days in 143 cases, three days in one, four days in 36, six days in 36 and seven days in 36. A policy of filling omissions with zero would have silently misstated 15.87% of the recovered views pairs. A policy of never refreshing a published file would have left all 252 unresolved.

The omitted clones keys exactly match the recovered views keys in this sample. That coincidence offers a way to prioritise investigation. It provides no clone amount or evidence that corresponding clone buckets later became available.

### 5.2 How much incompleteness can a representation remove?

Of the 632 unresolved amounts in the eight-field sample, 504 belong to the 252 explicitly omitted clones pairs. Thus **79.75% of the gaps** have one narrowly defined cause in the retained evidence. If every such pair could be recovered legitimately, the residual would be 128 cells across 32 rows. This is an upper bound on the benefit, with no prediction of actual recoverability.

The current schedule is 02:17 UTC. The collector fixes the latest fully closed UTC day at actual startup. It preserves the first admitted pair including zeros. A repeat can resolve an unresolved family while that day remains the target. For older dates, only an explicitly omitted views bucket can be completed under the current 14-closed-day rule with exact matching evidence. Historical clones remain unchanged. Successful calls without the requested bucket, missing controls and failed requests have different meanings.

The highest-value follow-up would measure whether later, already authorised responses for clones actually contain the omitted UTC keys. A separate investigation could count eligible exact returns, ages and conflicts while validating identity, bucket alignment, uniqueness, pair bounds and acquisition time. Keep that test separate from any permission to amend history. Carrying yesterday's pair, taking a rolling difference, copying the views outcome or retrying until a positive appears would all corrupt the statistical record. A change to deployment time also needs evidence of the trade-off between delay and completeness.

## 6. Competing CSV layouts

### 6.1 Equal questions, different encodings

These comparisons use the same eight amounts on the same 100 dates. For the status-preserving variants, the common logical answer contains the dated label and ID, then each field's scope status, known amount if present and reason. Clocks, graph bases, source evidence and the expected membership set remain in the archive. None of the sizes below includes that common archive, a distribution manifest, directory entries or Git history.

Use UTF-8 without a byte order mark, comma separation, minimal CSV quoting, doubled internal quotes, LF and one header per file. Use decimal integers without grouping. RFC 4180 describes the relevant quoting conventions and a CRLF convention [S15]. The experiment keeps Observatory's LF convention. Gzip denotes the sum of independently compressed files at level 9 with a zero timestamp. These figures measure representation costs on this corpus.

| Layout | Files | Data rows | Bytes | Gzip bytes | Reading consequence |
| --- | ---: | ---: | ---: | ---: | --- |
| Wide amounts only | 100 | 3,286 | 196,445 | 67,953 | One daily table. Unresolved cells require an archive lookup for their status. |
| Wide with exception rows in separate files | 133 | 3,918 | 227,995 | 74,038 | Keeps columns numeric. Detached status detail travels only for affected days. |
| Wide with codes in amount cells | 100 | 3,286 | 212,509 | 68,692 | Preserves exceptional states inline. Requires a custom parser and mixed types. |
| Separate Git and Traffic tables plus exceptions | 233 | 7,204 | 359,778 | 129,657 | Repeats identity and requires a join. Useful where access or release timing diverges. |
| Long with name and ID on every field | 100 | 26,288 | 1,714,366 | 159,445 | Flexible field selection, repeated labels and an extra pivot for a reader. |
| Roster plus all long fields | 200 | 29,574 | 1,097,553 | 166,533 | Separates identity and requires a join. |
| Roster plus sparse long fields | 200 | 8,595 | 332,773 | 94,802 | Omits only exact zeros, requires a proven closed grid and intact exception evidence. |
| Wide with date in each row plus exceptions | 133 | 3,918 | 264,541 | 75,510 | Easier concatenation and row transfer at a modest compressed cost. |

The wide comparison used the header in §1. The detached exception header was `repository_id,field,status,known,reason`. Long rows used `field,value,status,reason` after identity. The in-cell alternative wrote `status|known|reason` for nonexact cells only. The sparse long decoder started with a complete ID-by-field grid, then overlaid all positive and nonexact rows. This works only inside a verified closed package. A dropped row there can fabricate a zero. The split design used two four-measure tables with the same identities and one shared exception file when required.

The wide table plus exceptions restored the selected status, amount and reason on every one of the 26,288 coordinates. The wider 19-measure challenge also restored these triples over 62,434 coordinates including partial known amounts and inapplicable observations. Exact cells implied complete status and an empty reason in these tests. A future complete answer with a material qualification would need explicit handling. The long, sparse and coded comparisons also round-tripped the eight-measure answer. **The selected answers are insufficient to reconstruct all calendar and state evidence.** Section 9 tests that stronger claim separately.

### 6.2 What counts as a useful saving

A bare matrix retaining only the name and eight values used 159,199 bytes before exception evidence. Dropping ID saved 37,246 bytes over 100 dates, at the price of an observed break in name continuity. Adding a date to each row cost 36,546 bytes, only 1,472 bytes after compression. It is reasonable to include the date in a multi-day extract. A dated file read in its original family can avoid that repetition.

The 30 December calendar contains 989 data rows and 94,657 bytes across 41 physical metric names. Its activity table has 39 rows and 2,320 bytes, including 193 exact zeros and 119 positive amounts. The size difference describes a choice of questions. Deleting the calendar on the strength of this comparison would discard independent evidence. Tracking both outputs would add bytes.

A sparse metric representation remains useful for an evolving archive with heterogeneous grains. The wide CSV uses fewer bytes and rows for this stable eight-measure reading task because it avoids repeating the same keys and field names. Sparse historical projections and dense material simulations can therefore favour different layouts without a contradiction. Compression also narrows the gap between the long alternatives. The result does not establish a universal best CSV format.

## 7. Keeping evidence recoverable

### 7.1 Give each distinction a home

| Scope | Keep or resolve here | Failure if lost |
| --- | --- | --- |
| Table definition | Activity family, UTC semantics, population rule, field meanings, units, channels, allowed aggregation and blank policy | Same numbers answer different questions across versions. |
| Dated issue | Day, immutable evidence revision, reader definition, expected ID set, completeness and applicable exception binding | A renamed or stale file can appear valid. |
| Row | Stable ID and dated display name | A rename splits history or today's name rewrites an earlier issue. |
| Column | Metric, grain and selection, including the Git parent class | A path count can be mistaken for operations or merge work included twice. |
| Exceptional cell | Field key, scope status, known subtotal, reason and a route to population evidence | A partial count can be mistaken for an exact amount. |
| Archive | Observation times and their bases, direct and range proof, denominators, material tuples, graph identities, source and superseded issues | A reader can see a number but cannot establish it again. |
| Operations | Attempts, retries, budgets and publication diagnostics under their own retention | A failed attempt can be misread as a new statistical observation. |

W3C's tabular model distinguishes the lexical cell, interpreted value and primary key [S5]. Its metadata vocabulary permits separate reusable schemas and cross-table relationships [S6]. Such a schema can describe a relation. It cannot prove that a file is the correct revision or that all expected rows arrived.

On 30 December the eight measures across the 39 rows had 110 distinct recorded observation instants. Every row had multiple instants. Moving acquisition time into a single file-level timestamp would be false. Across all dates 1,747 rows have run-start proxy clocks for both Traffic families. A proxy cannot become a precise response time during export.

### 7.2 One ordinary CSV, with a precise route for exceptions

For a daily file beside a resolvable archive, prefer one table. Resolve exceptions from that same archive revision. A user should be able to inspect a gap by selecting day, repository ID and column. For a detached handoff that must explain gaps without archive access, send the same CSV and a small exceptional-cell table only when needed. A delivery description binds the family, day, edition, IDs and expected exceptions to the files. A complete daily file requires no empty exception attachment. If a standalone file with all reasons and no companion is mandatory, the coded representation is the honest alternative.

| Scope state | Exact numeric field | Explanation available to a reader |
| --- | --- | --- |
| Complete, including proved zero | Decimal amount | Direct or admissibly reconstructed evidence for that field |
| Partial with a known subtotal | Empty | Keep the subtotal, measured and expected coverage when known, and reason separately. A known subtotal may itself be zero. |
| Partial without a number | Empty | Preserve the incomplete population and reason without fabricating a lower bound. |
| Not observed | Empty | Distinguish an explicit bucket omission, absence of a control, pending verification and other supported reasons. |
| Unavailable | Empty | Preserve the failed applicable source state. |
| Not applicable | Empty | Exclude only where the population rule warrants it. |
| Last known state | Outside the daily activity table | A separate stock view must identify carry and its date. |

The single lexical meaning of a blank in an amount column is **no exact amount supplied for this field**. It conveys no more specific reason. The detached experiment preserved the reader's actual reason string, including an empty string. Where no control exists the archive lookup establishes that absence. A delivery promising the full distinction must also transport that fact, denominators and applicable clocks. The measured exception sizes exclude these richer guarantees.

European data quality guidance identifies ambiguous empty visit counts as a publication risk [S10]. UK spreadsheet guidance warns about accessibility and multiple reasons for blank cells [S11]. A naked, unexplained matrix is inadequate for a general audience. An accessible presentation should explain missing states in words close to the data, expose a keyed detail and qualify totals. A CSV for machine use can specify the exact null convention explicitly [S12]. Python's standard CSV writer can collapse `None` into an empty string [S13]. A default dataframe import may interpret literal strings as missing [S14]. Parse identity as text, specify null handling only for amount fields, and check integer syntax before conversion. Treat spreadsheet import of text as a separate presentation concern.

### 7.3 Turn losses into checks

The comparison accepted reversal of complete display rows after decoding. It rejected deleting or duplicating a repository and binding the 30 December table to 29 December. Using the 9 December case, it rejected removal of the exception set, substitution of the 14 December set, loss or duplication of an exception and blanket zero substitution. These tests used the expected roster and the answer at the pinned revision. Syntax checks alone cannot detect an invented zero.

A same-shaped stale file could pass all local key and type checks. Two daily issues can even have identical bytes. Link publication to the immutable evidence edition and definition, and check the intended day separately. Recompute the answer when the binding cannot be verified. For copied rows attach the day and necessary context before detaching them. If exactness cannot be established, retain the available observations and qualify the result.

## 8. Where the other observations belong

A daily activity table limits what the user has to read. It must leave the following questions answerable. The rows below describe useful reading units. They do not require a separate physical file for every possible query.

| Family | Natural unit and selection | Distinction that must survive |
| --- | --- | --- |
| Portfolio and descriptions | Dated discovery and descriptive history by stable ID | Observed membership, later labels and analytical grouping can change independently. |
| Engineering activity | Repository, event date and parent channel, optionally one joint material tuple | First-parent integration, ordinary activity, endpoint bytes, occurrence counts and eligible text have different meanings. |
| Material composition | Repository, selected stock source, family, date and joint file type, role and kind | Select a whole vector before filtering. Keep unknown classifications separate from incomplete measurement. |
| Stock and reachability | One observed or reconstructed family at a declared date | Direct vector, unchanged confirmation, reconstructed range and last-known fallback have different force. A head can already include open-day work. |
| Provider state and languages | Source-specific snapshot or language item | Provider size units, blob bytes and Linguist bytes are distinct. A language list need not match the measured tree. |
| Rolling audience | One admitted list and its items by source, acquisition and window evidence | Overlapping lists cannot be summed as daily flows. Missing items are unknown. Keep complete empty lists distinguishable from unavailable lists. |
| Earlier observations | Explicit legacy population and original clock basis | Keep counts from a prior collection separate from the current reachable census. |

For a material question, use either a valid repository scalar or one admissible disjoint detail reduction. Adding a scalar to its details would count the same work twice. An exact fallback scalar supplies no missing tuple breakdown. A confirmed zero in a complete channel cannot fill unmeasured text or prove that a particular source item existed.

These distinctions also govern reports. A chart comparing portfolio groups can join a chosen grouping at read time. A plot of total stored bytes needs the selected stock family. A chart of ordinary file changes can use compatible daily counts if its population and coverage match. A visible line through the dates cannot validate how those points were established. Public reporting must preserve suppression of private navigation, and the proposed daily table requires no navigation labels, Git paths, branches, authors, messages or content.

## 9. Lossless archive experiment

### 9.1 A stronger test than exporting selected answers

Could the archive itself become smaller while retaining every stored fact and qualification? A separate local experiment required exact recovery of the original path-associated byte stream for every one of the 581 calendar and 896 state files. It excluded descriptive metadata, historical Git revisions, protected evidence, directories and the new activity view. The experiment retained the respective canonical header definitions and path identity as decoder inputs.

| Representation | CSV streams | Raw bytes | Change in raw size | Separate gzip bytes | Change in gzip size |
| --- | ---: | ---: | ---: | ---: | ---: |
| Current calendar and state | 1,477 | 11,261,965 | Baseline | 1,679,113 | Baseline |
| Remove only columns empty throughout the file | 1,477 | 10,794,278 | −4.15% | 1,644,860 | −2.04% |
| Material matrices with fixed headers and full residual headers | 2,728 | 7,417,106 | −34.14% | 1,595,731 | −4.97% |
| Material matrices and residuals with locally occupied headers | 2,728 | 6,844,277 | −39.23% | 1,504,086 | −10.42% |

Each alternative restored **1,477 of 1,477** original files byte for byte. The experiment explains why removing a few administrative-looking columns achieves little. A larger gain comes from writing repeated material coordinates once for a set of measures.

### 9.2 Reproduction of the material experiment

1. Read the original UTF-8 CSV with strict quoting, preserving field strings, row boundaries, repeat markers and evidence order. For the empty-column baseline retain any column with at least one nonempty field. Restore the absent columns to empty strings in canonical order and compare the entire encoded file with its input.
2. In each original file, select additive or selection rows with all three material coordinates, a nonempty amount, explicit complete status and no other nonempty fields beyond the key, metric, value and status. For state, resolve the source block and leave its opening row in the residual. Keep partial rows, clocks, inherited statuses, controls, markers and every other ineligible row in the residual.
3. Group calendar details by ID, channel, file type, role and kind. Group state details by block source, file type, role and kind within the repository and date carried by the path. Require unique measure names within each key. Emit sorted metric columns. In this **physical** encoding an empty matrix slot means no row was moved for that coordinate. It has no statistical zero or missing-value interpretation.
4. For fixed matrices use the 16 material-channel and five material measures of the applicable reductions in the catalog. Keep the original residual header. For the variable alternative use only metric names present in that matrix and drop wholly empty residual columns. Emit a second stream only when there are selected rows.
5. On reversal, expand each populated slot to its exact metric row with complete status. Reinsert empty residual columns, resolve state source blocks, merge by canonical key and restore state block order by source and family. Re-encode with canonical headers and compare to the original bytes. Keep repeated cells meaningful only after reassembly.

The experiment moved 32,419 calendar amounts to 3,817 rows in 384 matrices. It also moved 40,194 state amounts to 10,618 rows in 867 matrices. With local headers, occupancy was 71.54% for calendar material and 94.64% for state material. The calendar produced 17 distinct matrix header sets. One header set sufficed for the eligible state matrices at this cut. The 1,251 additional streams and their bindings are a real cost.

The residual and matrix still depend on each other. Controls are still necessary to interpret amounts and absence. Reversal assumes the same canonical order, vocabulary and path contract. The measurements exclude naming overhead, a new decoder, manifests, file-system allocation, Git pack deltas, reader time and failure recovery. A per-stream gzip result cannot settle the cost of a long-lived Git repository. The evidence supports further work on dense material storage only if measured operational cost warrants it.

## 10. Daily operation and verification

### 10.1 The candidate publication sequence

The desired daily experience is one familiar file after each successful collection, with no second acquisition pass. The following sequence states what a future design would need to guarantee.

1. **Fix the evidence edition.** Derive eligibility from the admitted archive and the reader definition. Keep the original day pinned even when collection crosses a date boundary. Preserve the independence of Git reconciliation, state acquisition and Traffic.
2. **Find all affected days.** Include the target and any past dates whose answers can change through recovered views, corrected membership, retracted Git history, revised range evidence or a changed reading definition. A range may affect dates whose physical files were untouched.
3. **Establish each population.** Resolve the discovery denominator, exact ID set and dated labels first. Leave an explicit issue-level status if the day cannot support a portfolio file. Preserve valid evidence for independent scopes. A failed discovery leaves membership unresolved.
4. **Read and validate each field.** Require the intended channel, population, unit and basis. Keep partial and unavailable results out of exact columns. Validate both count/unique pairs together, including zero and `0 ≤ unique ≤ count`. Reject a lone member of a pair. Preserve every confirmed ID.
5. **Publish a consistent issue.** Expose the table with its matching definition and evidence binding only after checking the whole result. An unchanged byte sequence may acquire a new evidence binding. A replay of unchanged inputs should produce the same bytes. Retain the ability to reproduce an earlier issue for an as-published comparison.
6. **Contain failure.** If the record cannot be refreshed, keep accepted collection evidence, expose the record's last verified edition and mark the new issue unavailable or stale. Avoid presenting a prior file under the new date or combining a new table with old exceptions. Recovery should rebuild from admitted inputs.

The existing publication verifier accepts defined calendar, dated state and metadata paths. An extra tracked CSV is outside this contract. The Observatory also observes its own repository. Generated files stored there can change its future stock, activity and material classification. The current collected-data rule is path-specific. A new path needs an explicit accounting decision.

The preferred operational arrangement is a daily publication generated from a confirmed revision with a deterministic read route to regenerate it. A downloadable file produced outside the measured Git tree avoids additional self-measurement. It still needs durable discoverability, version binding and a visible freshness check. Tracking dated files is credible if offline Git access and inspectable diffs justify the extra history and classification effects. On-demand generation suffices for occasional use but alone would leave the daily publishing request unmet.

### 10.2 What would disprove readiness

| Check | Required evidence or refusal |
| --- | --- |
| Population | Compare IDs and label provenance, including rename, absent discovery, positive membership without a bucket, extra out-of-cohort data and a genuinely empty scan. |
| Amounts | Reproduce zeros, positive values and exceptions against the reader. Include missing pairs, invalid bounds, partial zero and positive subtotals, and historical control absence. |
| Git | Challenge a root, a merge, repeated paths, changing membership with unchanged totals, older verification, invalidated flows and range precedence. Never publish superseded flow as current. |
| Time | Test late startup, a year boundary, UTC bucket alignment, a historical views fill at the eligible edge, an expired bucket and an attempted change to a confirmed zero or an old clone pair. |
| Portability | Sort rows, detach a row, rename a file, combine dates, change an ID or a unit, remove a complete row, or supply an exception file from another edition. Verify against independent issue evidence. |
| Publication | Test an interrupted refresh, a retry, an advanced upstream revision, a correction with identical amounts and an unavailable output route. Check that the ordinary collection is recoverable throughout. |
| Reporting and disclosure | Reconcile eligible counts with direct scoped reads. Show gaps to a reader. Verify that private navigation, monitored content, operational detail and unsanctioned derived scores cannot escape. |

These are acceptance questions for future work. The measurements in §§3–7 and §9 cover selected cases. They do not constitute an independent review of a running publisher or a trial on users' spreadsheet installations.

## 11. Assessment and limits

| Question | Assessment at the research date | What could change it |
| --- | --- | --- |
| Can a readable statistical CSV be produced today? | Demonstrated locally from existing evidence for 100 portfolio dates. A fixed eight-measure table is the best supported starting point. | A different daily question, especially primary interest in engineering volume or end-state data. |
| Should the table carry all evidence? | Keep proof separately resolvable. Stable identity and the definitions of the selected quantities remain essential. | A fully detached single-file requirement favours explicit codes or a longer exchange form. |
| How can genuine gaps fall? | Investigate availability of exact later clone buckets. Keep source omissions visible and preserve all current admission constraints. | Evidence of recoverability, comparability and a separately authorised change in source policy. |
| Should the current archive be physically replaced? | Defer. Material factoring is technically promising, while its benefit under repository storage and failure conditions remains unmeasured. | Sustained cost pressure and a reversible test including new shapes, revisions, packed history, reader performance and recovery. |
| Which result belongs in later knowledge consolidation? | Carry forward population before reduction, recoverable zero evidence, dated issues, independent clocks and the distinction between statistical tables and archival encoding. | A new source or definition that breaks one of the demonstrated assumptions. |

The decisive result is that most of the apparent clutter can leave the reader's table immediately. The evidence still has work to do. It distinguishes a quiet repository from a missing scan, an omitted bucket from a zero, a later correction from the first publication and a known subtotal from an exact count.

The sample is bounded by the current portfolio, 100 qualifying days and one archive edition. The field selection was made using this corpus. There was no held-out forecast, new provider capture, external usability panel or production deployment. Fresh evidence with the greatest value would come from a different operating period, actual later clones responses, use of the table by its intended readers and measurements of a chosen publication route. Further syntax variants alone are unlikely to overturn the population and recoverability findings.

## 12. External sources

The following sources were consulted on 2026-12-31. Publisher definitions support the distinctions indicated below. Experiment counts and design judgements are local results.

| Reference | Source and specific contribution |
| --- | --- |
| S1 | [Bank of Russia, offices by institution and region](https://www.cbr.ru/banking_sector/credit/cstat/) shows the region, institution, registration identifier and office categories of the public table. |
| S2 | [Bank of Russia, quantitative banking sector characteristics](https://www.cbr.ru/statistics/bank_sector/lic/) lists territorial presence issues by official reference date, including the first of each month. |
| S3 | [Hadley Wickham, Tidy Data, Journal of Statistical Software 59(10), 2014](https://www.jstatsoft.org/article/view/v059i10) explains the observational unit, observation and variable distinction used to compare table shapes. |
| S4 | [SDMX, Data Structure Definition and Dataset](https://docs.sdmx.org/latest/information_model/information_model/4_Data_Structure_Definition_and_Dataset/) describes how observation, group and dimension relationships determine attribute scope. |
| S5 | [W3C, Model for Tabular Data and Metadata on the Web](https://www.w3.org/TR/tabular-data-model/) specifies cell string values, semantic values, nulls and primary-key validation. |
| S6 | [W3C, Metadata Vocabulary for Tabular Data](https://www.w3.org/TR/tabular-metadata/) describes reusable schemas, table groups and references between related tables. |
| S7 | [GitHub, REST API endpoints for repository traffic](https://docs.github.com/en/rest/metrics/traffic) distinguishes UTC-aligned daily views and clones from top content and referral lists over a recent window. |
| S8 | [GitHub, Viewing traffic to a repository](https://docs.github.com/en/repositories/viewing-activity-and-data-for-your-repository/viewing-traffic-to-a-repository) distinguishes full clones from fetches and describes the audience reporting window. |
| S9 | [GitHub Community, delayed Traffic window report](https://github.com/orgs/community/discussions/215552) supplies a practitioner account of different apparent freshness across repositories, without a verified causal diagnosis. |
| S10 | [Publications Office of the European Union, Data Quality Guidelines](https://op.europa.eu/webpub/op/data-quality-guidelines/en/) uses page visits to explain ambiguity when missing values lack a declared representation. |
| S11 | [UK Government Analysis Function, Releasing statistics in spreadsheets](https://gss.civilservice.gov.uk/policy-store/releasing-statistics-in-spreadsheets/) discusses accessibility, reasons for blank cells and the practical cost of additional marker columns. |
| S12 | [Frictionless Table Schema](https://specs.frictionlessdata.io/table-schema/index.html) distinguishes physical missing-value strings from logical values and constraints. |
| S13 | [Python, CSV file reading and writing](https://docs.python.org/3/library/csv.html) describes the default writer's irreversible conversion of a null object to an empty field. |
| S14 | [pandas, read_csv](https://pandas.pydata.org/docs/reference/api/pandas.read_csv.html) documents interactions between default missing-value recognition and explicit import rules. |
| S15 | [IETF, RFC 4180](https://www.rfc-editor.org/rfc/rfc4180.html) records common CSV field counts, line endings, embedded commas and quoting conventions. |
