# Evidence for the closed-day and audience comparison

Use H and the historical cut S (`d0119ec7`) from coverage/SRC-001. Tests ask whether a late change can survive the dated checks, remain distinguishable in a read and explain a change to the audience series. The temporal comparison uses visible creation dates. This record supports RSL-002 for the stated inputs.

## Scheduled observations

Read public run metadata for this Observatory only on 2026-12-31. Select the list endpoint `actions/runs`, ten per page, pages 1–15, through run 52938753230 created at 09:21:19Z that day. There were 149 distinct run IDs including 99 scheduled collection runs. The other 50 comprise one successful manual former backfill, 41 skipped scheduled reconstructions and eight manually requested reconstructions, four successful and four failed. One of the 149 records exposes attempt number two. Counting IDs is not counting attempts. No workflow invocation or log access.

For each scheduled collection read the workflow at its recorded head SHA. Subtract the nominal UTC cron on the **creation date** from created_at. Compare run_started_at separately. Do not equate head with the later checkout or allocate an unobserved scheduler slot. The mean is rounded to the nearest second.

| Declared UTC | Creation dates, 2026 | Runs | Minimum | Median | Mean | Maximum | Recorded success |
| --- | --- | ---: | --- | --- | --- | --- | ---: |
| 02:00 | Sep 23 to Dec 5 | 73 | 00:40:27 | 06:09:13 | 06:30:40 | 21:33:04 | 70 |
| 02:17 | Dec 6 to Dec 31 | 26 | 05:33:50 | 07:07:48 | 09:19:17 | 19:20:16 | 26 |

The first eight reproduce CS08's range of 04:50:05 to 05:56:18 and mean of 316.21 minutes. Join S's collection ledger by UTC start date and mode. Collector starts followed recorded starts by 5–7 seconds. For 98 of 99 scheduled runs creation and recorded start coincide to a second. One later-group difference was 692 seconds. These fields cannot measure individual queue stages. The two samples also differ in period and implementation. They cannot establish a causal effect of moving off the hour or predict timeliness.

There is no creation on Dec 3 in the selected results. The three failures were created Dec 2, 4 and 5. The corresponding previous-date partitions have real normal collection commits `6a697b79`, `09d0af6a` and `5f35e6d7`. Dec 1 also had an earlier collector commit at `624e0cad`. Neither the absence of a run for a calendar date nor the failure label identifies a scheduler drop, source failure, specific author of a commit or absence of durable data. Check attempts, target and actual tree separately. Availability of the public run list can change.

## Isolated boundary checks

Author checks used Python 3.12.16 on H, separate temporary storage and invented ID 1 with label neutral/sample. Each comparison below passed its expected result. The 66 checks are predicate and outcome comparisons, including expected rejections. They are separate from the product test suite. No acquisition, publication or rendering entry point ran.

Let the old partition be 2027-01-01. Use a source-clock views omission stamped 2027-01-02 00:31:00Z, target Jan 14, response A at Jan 15 23:59:59Z, response B one second later. The complete pair is 4 total and 3 unique unless varied.

| Check | Count | Construction and oracle |
| --- | ---: | --- |
| Eligibility | 14 | Call daily.recoverable_views. Admit old with A. Reject a clones control, no control, a different reason, a proxy, prior clock equal to A, prior B, complete zero, complete positive and unavailable. Reject old with B, old equal to target, and target on the acquisition date. Moving the bucket to Jan 2 restores date eligibility at B in the predicate alone. |
| Bucket | 14 | For sources.traffic_bucket reject duplicate matching dates, uniques above total, Boolean, negative, off-midnight, naive time, unparseable other date and string count. Return absent on an empty list. Accept the pair, a zero pair and equivalent UTC midnight at +01:00. An invalid pair or duplicate pair on another parseable day does not poison the selected date. |
| Calendar | 9 | Pass Jan 1 00:01 at +03:00, Jan 1 00:00Z and Jan 14 23:59:59 at −01:00 to latest_closed_utc_date. Expect Dec 30, Dec 31 and Jan 14. For reporting_periods through Jan 1 2027 require three exclusive ends on Jan 2. Monthly starts Jan 1 2026, weekly Jan 1 2027 and daily July 2 2026. |
| Physical and query | 13 | Reject a one-sided pair, a reversed count inequality and mismatched clocks on expansion. Write zero, positive and omission to a temporary calendar successively. Require 1, 3 and 1 physical rows, query results (0,0), (4,3) and (unknown,unknown), and no exact amount for an unobserved second ID each time. Reject multi-ID unique views. |
| Transition | 16 | Invoke only publish._verify_dated_scope. Supply encoded in-memory blobs for old and target with a substituted blob index and a reader accepting only cat-file blob. Include the target among changed paths only when it changes. Check the three admissions and thirteen refusals below. |

The admitted transitions fill a positive pair while the target remains explicitly omitted with A, fill sparse zeros while the target supplies (1,1) at A, or fill a positive pair alongside an untouched historical clones omission. All begin with an eligible old omission. The first example has a new target control. Its counts may be missing.

Eleven historical refusals change one premise at a time. Remove the target, keep it unchanged, use a mismatched target clock, change target ID, use B for both, change the historical label, also fill historical clones, replace a complete historical zero, invent an old scope, use an old proxy, or give the target the wrong reason. Each raised historical_dated_evidence_changed. Two target refusals replace a completed target zero with an omission or with (1,0). Both raised candidate_complete_traffic_changed.

These are checks of specific layers. They deliberately separate parser input, admissible logical rows and candidate differences. The verifier shares the production expansion and eligibility test. It cannot prove the remote payload or exclude two distinct responses within one second. The synthetic time checks establish calculation and selection behavior. They do not measure runner clock accuracy.

## Reachable changes and independent parsing

Use all observation-changing commits in `b1b11942..H`. Read the full prior and resulting blobs identified by Git log with raw, no-renames, no-abbrev output. Restrict the comparison to calendar files. Read CSV directly without the production codec. Resolve each of the three allowed repeats per date, ID and column using the preceding nonblank value. Group controls and facts by ID and family. Compare sorted complete nonblank field maps including amounts, labels, reasons, ranks, clocks and keys. Include additions and removals. For views and clones use only daily control and amount names. For lists include both controls and every path_ or referrer_ metric. No item labels are reproduced.

| Commit selection | Commits | Calendar edits including additions | Changed Traffic groups |
| --- | ---: | ---: | --- |
| Normal collection with ISO target suffix, Dec 5–30 inclusive | 26 | 560 | 957 target additions per daily family, 958 per list family, 252 older views replacements |
| Publish verified repository history | 511 | 1,848 | None |
| Initial reconstruction at de4b3f36 | 1 | 228 | None |
| Dated state compaction at 7ea6039f | 1 | 0 | None |

For normal collection identify D from the subject and confirm that the resulting date has Traffic. Compare each changed older calendar to its parent a second way with daily.decode_day, metric descriptors and row keys. Require a newly changed views control at D and a strictly later shared source timestamp for that ID, an unchanged older label and movement from explicit omission to complete. Both methods agree. This checks persisted differences, not uncommitted attempts or reasons for failures.

The 252 distinct recovered ID-days occur in 12 commits. At acquisition the ages in days were 2 for 143, 3 for one, 4 for 36, 6 for 36 and 7 for 36. Of the 225 with complete target views, 187 became zero and 38 positive. Another 27 shared the clock of an explicit target omission, including 25 zeros and two positives. The set of 252 equals the remaining omitted clones keys at H in both directions. The largest change, `cd634feb`, covers 145 ID-days from Dec 9, 10, 12 and 14 (36, 36, 36 and 37). There is no live edge case at age 14 or 15 in that change population.

The historical clock distribution tests a different inference. At S, parse all 1,182 rows across daily views and clones files. Each family has 165 rows with a last-stamp date more than 14 days after the bucket. The maximum difference is 22 days. At H, each family has 2,202 run-start proxies aged 13–29 days, of which 743 exceed 14. Source-clock complete controls number 1,544 views and 1,292 clones with ages 1–14. All 252 omitted clones have age one. Count calendar dates, never elapsed 24-hour intervals. A migration or last stamp alone cannot prove a particular API response horizon. See EVD-001 for the sealed representation comparison.

## Reader reconstruction

The last archive change at H is `728932dd`. The chart update at `6ed6f6df` follows it. Resolve the specific public viewer series from readme_data.TABULARIUM_ID. For all 184 daily periods through Dec 30 2026 compare analytics.query of unique_views for that one ID with the complete decoded control plus its distinct amount, restoring zero only for the compact pair. Use one immutable ReadContext and no rolling sum. All 184 agreed. There were 114 complete days including 37 zeros, 70 gaps before Sep 8, and eight days in the recovery set. The latest value 3 and observed-day count agree with the README. This checks the data and summary, without regenerating or asserting pixel equality.

At both the parent of `b471bf76` and that change, Dec 9 and Dec 14 held omissions acquired the following day. At `cd634feb` they held respectively (6,1) and (23,4) acquired Dec 16. Both survive at H. The series uses 1 and 4. A single returning viewer can belong to both days. The two days alone do not identify five distinct people, and the line alone cannot identify the later acquisition.

## External applicability

Checked on 2026-12-31. GitHub's [scheduled event documentation](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule) identifies default-branch execution and possible load-related delay or dropping of scheduled work. It does not expose a scheduler cause here. GitHub's [Traffic API reference](https://docs.github.com/en/rest/metrics/traffic) describes Get page views and Get repository clones as recent 14-day series with UTC day buckets. Its popular path and referral endpoints describe top lists. The client default at H is 2026-03-10. These are endpoint semantics at review, without proof of a historical payload, exact finality, user identity or live permission.
