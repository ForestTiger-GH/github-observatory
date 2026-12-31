# Evidence across the two December representations

**Question.** Did the wide-to-typed transition preserve the indicated families, keys, clocks and exclusions in PUBLISH 235–258? Compare immutable Git trees A = `b0a1a1192dd5c9569cf8bbaafff44cd23c98d48b` and D = `2900d6ed9f8500c7e3d9a0d4eca3628419c411bd`. This is a read of committed representations. No converter, collection, archive reconstruction or payload acquisition ran. See RSL-010 J1 and RSL-008 C1 for scope.

## Census and negative control

List every file under observations in both trees and read the blobs at those commits with Git cat-file, without checkout translation. Parse checked-in CSV as UTF-8 with exact field strings, strict quoting and preserved embedded line endings. Count bytes before parsing. Require every date column to match the corresponding daily filename. The partitions cover 42 files in 2021, one in 2022, 42 in 2025 and 270 in 2026 on each side.

| Measure | A | D |
| --- | ---: | ---: |
| Daily partitions | 355 | 355 |
| Daily bytes | 10,557,409 | 7,707,327 |
| Data records | 9,547 | 31,994 |
| Nov 30 columns | 296 | 103 |
| Nov 30 data records | 104 | 449 |
| Nov 30 nonempty cells | 3,520 | 4,522 |

A also has four monthly files each for source and run records plus a registry. These are excluded from daily bytes. For every A repository control keep its ID and date if any family acquisition field ending in `_observed_at` is filled or there is a source row for that key. The resulting keys exactly match D's 3,054 repository records. The remaining 1,574 of A's 4,628 are outside both tests. D has 2,223 true presence records and 831 with no membership answer. Treating every control as positive would add 2,405 unsupported memberships. Each of the 8,892 A source records belongs to a date and ID with four source records. History status at all 2,223 keys is the former completed-walk label. Join its clock with D positive presence. Recompute the minima and maxima of positive-presence clocks by ID. Both agree with the registry for all 35 IDs. These extrema are sightings, not an ownership interval.

## Match facts before totals

Compute a multiset of tuples on each side for each row below. Test the two directional differences for emptiness. Date and stable ID are required for all but the run comparison. Where A co-locates families, take the indicated family clock instead of the mixed assembly clock. D uses the typed record's observation clock, inherited only as specified below. Use raw strings including zeros. No repository labels or list items are reproduced here.

| Comparison | Tuples matched | Additional tuple members |
| --- | ---: | --- |
| Presence | 2,223 | Source clock for former history status and D positive repository clock |
| Stock | 2,200 | Stock clock, tracked file count, canonical head count |
| Metadata | 2,200 | Metadata clock, short and full labels, description, visibility, archive and fork flags, created, updated and pushed instants, provider size, stars, forks, subscribers |
| Legacy activity | 709 | History clock and the three legacy integers, including commit count with unknown changed-file evidence |
| Dated views | 2,643 | Views clock, total, unique, including 2,308 zero totals |
| Dated clones | 2,643 | Clones clock, total, unique, including 2,099 zero totals |
| Languages | 2,110 | Language, bytes and language acquisition |
| Paths | 2,306 | Path, title, total, unique and paths acquisition |
| Referrers | 503 | Referrer, total, unique and referrers acquisition |
| Runs | 71 | Date, attempt ID, mode, start, finish, seen, succeeded and error counts |

As a negative test compare each A item clock to D's physical **child** clock. All 4,919 item comparisons fail. Every D child clock in these three groups is blank. Resolve instead to the single same-day, same-ID language control or corresponding top-list control by family. Require one such parent, compare its returned count against the child count when applicable and repeat the multiset check. Both directional differences are now empty for every row of the table. The clock belongs to one acquisition shared by the items. No compaction can discard that binding.

There are 796 complete empty language controls. For each of the two rolling families 1,345 controls are inapplicable. Among 855 remaining acquisitions, 363 referrer and 380 path lists have items. The 492 and 475 zero-size cases respectively are partial at D. The underlying shape limitation is investigated separately in EVD-003 using the same evidence lineage. Backfill skips 23 current snapshot pairs and reports 23 closed-day Traffic statuses. Successful history processing cannot supply a missing sparse event day.

## Limits

These checks establish equivalence for the projected fields and retained coverage distinctions only. They do not compare all execution statuses as individually invertible records, every material profile, rank inference, absent upstream replies or every subsequent migration. D contains 71 collection_run rows and no collection_issue rows. An exact operational audit still requires the older source tables and the process that produced them. H has a different statistical contract. Never infer from this comparison alone that a reader at H can reproduce those 71 run records. The publication study's prior 83-test report is historical testimony. It has not been rerun.
