# Evidence for daily series length, ranked items and empty lists

At S and H as resolved in coverage/SRC-001, the oldest surviving date, the number of dates refreshed and the number of days promised by the source are different measurements. This checks CS06's amendment and the audience and disclosure portions of CS12. All archive reads below are local. Only aggregate comparisons survive here.

## The first nine publications

For each revision below read that tree's registry and latest run. For each member and daily family select just the rows bearing that run's start in last_observed_at. Measure age as UTC run date minus bucket date. Check for duplicate dates and interior gaps within each selected set. The results match separately for views and clones. A row is a repository-day for **one** family. A group is one repository in that commit for that family. The 13 and 14 columns count groups of that length.

| Commit | UTC start date in September 2026 | Rows | 13 | 14 | Groups with age above 14 | Oldest age |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| db6e96d7 | 22 | 318 | 4 | 19 | 1 | 22 |
| 27041b66 | 23 | 344 | 6 | 19 | 8 | 15 |
| 32cdb7d0 | 24 | 363 | 1 | 25 | 14 | 15 |
| bcc847a6 | 25 | 363 | 1 | 25 | 25 | 15 |
| 8066361e | 26 | 363 | 1 | 25 | 25 | 16 |
| bebbed21 | 27 | 363 | 1 | 25 | 25 | 17 |
| 9edcaa67 | 28 | 389 | 3 | 25 | 25 | 18 |
| 28bb75ff | 29 | 389 | 3 | 25 | 25 | 19 |
| d0119ec7 | 30 | 392 | 0 | 28 | 10 | 15 |

All selected groups were contiguous. At db6e96d7 the group beginning Aug 31 ends Sep 13, ages 22 through 9. There were 18 groups spanning ages 14 through 1 and four spanning 13 through 1. This is stronger evidence than observing the oldest row only at S. The first commit follows 238727c6, which lacks those daily files. The implementation stamps the submitted buckets together. Overwrites, admission filtering and lack of raw responses limit inference about the original arrays. At S, 27 of 28 accumulated series in **each** family already exceed 14 rows. The number of surviving rows at S bearing an old stamp is a different statistic again, as shown in EVD-002.

The first backfill has 23 daily file pairs with 256 zero pairs for views and 254 for clones. S has 591 rows per family with 460 and 471 zero pairs respectively. Join the S registry to all Traffic files by its then-current name and verify the total file count against the recursive tree. The 12 public members each have both daily files and both rolling files. The 16 private members each have both daily files only. Latest status counts match those two successful scope types. This does not certify every previous visibility, query or attempt.

## Rolling coverage at H

For all 581 calendar partitions group each rolling family by stable ID, count distinct admitted items and check its one control. Compare the control with the last descriptive change on or before that reporting date and cross-check list cardinality, pair inequality, ranks, limits and window columns. No nonempty list differed from recorded public status or from the historical qualified label in this projection. No inapplicable list had details. There was no observed visibility change in the descriptive change series. These checks cannot identify passage through an unobserved private state.

| Family and clock | Nonempty complete | Complete empty | Partial with zero items | Inapplicable | Items | Nonempty lists with ranks | Lists of ten |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Paths, proxy | 380 | 0 | 475 | 1,345 | 2,306 | 0 | 158 |
| Paths, source | 131 | 246 | 0 | 686 | 865 | 131 | 78 |
| Referrers, proxy | 363 | 0 | 492 | 1,345 | 503 | 0 | 0 |
| Referrers, source | 131 | 246 | 0 | 686 | 191 | 131 | 0 |

The two clock groups cover 70 reporting dates Sep 22–Nov 30 and 29 dates Dec 1–30. For all ranked groups the recorded positions form 1 through item count. No exact start/end window was recorded. Among 3,263 matched repository-dates there were 740 complete pairs of lists, 475 partial pairs, 2,031 inapplicable pairs and 17 complete path lists beside partial referrers. In 205 cases their clock strings differed. Neither status nor timestamp can be copied to the other family.

For each family count adjacent calendar dates for the same ID with two nonempty lists. At least one exact item label recurs in 487 of 488 path comparisons and all 471 referral comparisons. This demonstrates repeated labels. It does not identify shared visits, deduplicate visitors or measure the exact overlap of source windows.

Compare the parsed 2900d6ed groups to H by day, ID, family and sorted tuples of metric, item, value, status, clock, time basis, label and both window bounds. All 855 applicable groups per family match. The remaining 1,345 per family differ only in the control's qualified label, blank in the parsed suppressed record and populated in H. Every such record stays inapplicable and itemless. All 967 partial controls in the sealed source have limitation_code legacy_empty_list_unverified. At H these partial rows have neither reason nor expected count. Recover the reason from lineage only. The label comparison does not imply a newly recovered navigation item.

## Validation

Local isolated checks at H, Python 3.12.16. Standard unittest discovery restricted to test_analytics.py and test_github_api.py ran 22 and 12 tests successfully. They use local fixtures, temporary calendars and simulated transport. The collection-oriented test_collection_sources.py was read only. The following 42 additional author comparisons used neutral data.

- Thirteen source checks admitted empty, singleton and ten-entry lists and a qualified path stripped of its title. They rejected null, object, duplicate label, invalid count inequality, Boolean count, whitespace-only or malformed referral label, eleven entries and a path outside the named repository.
- Ten checks compared read_items and an absent-item query for complete zero, partial zero, inapplicable, unavailable and unobserved controls. The empty tuple occurs in all five. The control differentiates them. No absent item has an exact number or subtotal.
- Twelve reader checks used a ranked pair in reverse lexical order, then the same pair without ranks. The latter sorts by label and supplies no rank number. Tested unique value, rank, absent item, refusals for sum, date range, missing item selector and multiple IDs. A measured zero within a partial list inherited partial coverage and returned subtotal zero.
- Seven admission refusals covered a size mismatch, rank collision, reversed pair inequality, missing unique amount, rank eleven, detail under an inapplicable control and a single window endpoint.

No source requests, collection, archive recovery or publication were performed. The tests do not establish credential coverage, privacy under all interleavings, actual backend identity, or provider freshness.

## Source scope as checked on 2026-12-31

The [2026-03-10 Traffic REST reference](https://docs.github.com/en/rest/metrics/traffic?apiVersion=2026-03-10) describes 14-day breakdowns and top ten paths and sources. It lists Administration read for fine-grained tokens at these endpoints. In the two illustrative 200 responses each daily array contains 15 dated entries from October 10–24 2016. Summing count gives 14,850 and 173, equal to the respective window counts. Summing uniques gives 4,630 and 136, unlike the provided 3,782 and 128. These examples illustrate non-additivity. Their shape supplies no promise about closed buckets, and their dates cannot establish what GitHub returned in 2026.

The [Traffic graph guide](https://docs.github.com/en/repositories/viewing-activity-and-data-for-your-repository/viewing-traffic-to-a-repository) describes full clones separately from fetches, chart access with push permission, UTC reporting and differing update rhythms for audience and lists. The interface description cannot establish a REST freshness guarantee or authorize publication.
