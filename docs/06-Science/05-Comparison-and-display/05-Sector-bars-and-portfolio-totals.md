# Why 18,393 commits can be complete on only one chart

The report through 30 December 2026 shows 18,393 commits when the twelve monthly bars are added. Its cumulative curve ends at the same value. The bars ask about every repository on every day. The curve starts each repository at its applicable history. The difference is 16,790 expected channel measurements.

This reading covers the nine sector panels and three portfolio totals in the December dashboard. Use the [four detail panels](06-Repository-activity-audience-and-material.md) for individual rows, viewers, roles and languages.

1. Resolve the population and expected scopes.
2. Reproduce the sector panels and their marks.
3. Reconcile the three portfolio totals.
4. Recover the leader set and the residual.

## 1. One report date and several starts

**1.1.** Resolve the [reporting cutoff and calendar](../01-Observation/03-Closed-days-and-evidence-clocks.md#4-a-figure-has-a-separate-cutoff). The last complete discovery within the allowed dates fixes 39 IDs in this edition. The retrospective panels keep these IDs through history and apply the reading edition's names, sector assignments and aliases. The audience panel has its own ID. Without any qualifying discovery, only an introductory message replaces the dashboard. Old images on disk do not supply a date.

**1.2.** For the history-sensitive panels start an ID at its recorded creation date. If unknown, use the earliest among the first daily partition, the earliest known creation in the set and applicable history or flow reconstruction starts, using the report date where a minimum is unavailable. Search back far enough to include these dates and the earliest chart date. Move the start earlier on **any integer commit contribution**, including a measured zero. Imported activity can predate creation. In this example one ID-day on December 11 has a supported zero before recorded creation. A blanket rule removing all such dates would lose evidence.

**1.3.** A plotted point collects a dictionary of known category amounts, a complete count and an expected count. Skip inapplicable scopes. Otherwise increment expected, add each integer including zero, and count an integer as complete only with complete status. No contribution yields no number, even with zero expected. With at least one contribution the point is complete if the counts agree. Otherwise its number is a subtotal. Scope counts depend on the measurement. An exact whole does not tell how a particular color was assigned.

## 2. Three measures on three calendars

**2.1.** Monthly, weekly and daily sector panels apply the same three calculations over different periods. Assign each ID to its [one primary sector](01-Profiles-and-comparable-populations.md#3-sector-project-and-cohort-are-different-relations) before summing. The two unassigned IDs enter Others. The default query here sets no extra minimum verification time.

| Panel in each row | One contribution | Expected domain |
| --- | --- | --- |
| Commits | One count for each of non-merge and merge, including roots in non-merge | Both channels across the full ID-day rectangle |
| Changed paths or path-days | Ordinary distinct primary paths within each ID-day, summed over the interval | One scope per applicable ID-day |
| Changed file endpoint volume | Ordinary full bytes before plus full bytes after, divided by 1,048,576 to show MiB | Two independently supported sides per applicable ID-day |

Three touches of one path on one date can add three [operations](../02-Git-measurement/03-File-stocks-and-change-operations.md) and just one path-day. On three different dates they can add three path-days. A tiny edit of a large file can produce a large volume. On August 9 one known merge explains a commit subtotal of one with zero ordinary paths and bytes. Those zeros do not describe the content of the merge.

**2.2.** The following table keeps bytes unrounded. Each fraction after an amount gives complete over expected scopes. Roll-ups within one column combine disjoint cells only. The rows overlap.

| Included days of 2026 | Commits | Path-days | Endpoint bytes |
| --- | ---: | ---: | ---: |
| Jan 1–Dec 30, twelve monthly or 53 weekly cells | 18,393 · 11,602/28,392 | 142,770 · 5,801/5,801 | 21,561,562,602 · 11,602/11,602 |
| Jun 30–Dec 30, 184 daily cells | 17,187 · 8,690/14,352 | 122,247 · 4,345/4,345 | 20,982,300,472 · 8,690/8,690 |
| Dec 1–30 | 4,057 · 2,196/2,340 | 57,085 · 1,098/1,098 | 14,827,224,651 · 2,196/2,196 |
| Dec 28–30 | 1,020 · 226/234 | 5,385 · 113/113 | 1,073,868,419 · 226/226 |
| Dec 30 | 169 · 78/78 | 743 · 39/39 | 326,450,531 · 78/78 |

For example, the December 30 commit stack adds 133, 18, 11, 5 and 2, plus two sectors with zero. All 39 IDs have both counts. In the annual rectangle 364 × 39 = 14,196 ID-days. The 8,395 without counts all precede creation. The other 5,801 supply 18,299 non-merge and 94 merge commits. A different edition could also have missing days after creation. Inspect the missing keys before drawing the same conclusion.

**2.3.** Bar width occupies three quarters of its graphical cell. The monthly and Monday-week cells extend to whole boundaries even where the data are clipped. At a January 5, 2027 cutoff the first weekly cell starts graphically on December 28 but covers January 1–3 only. A second cell covers January 4–5. Neither the width nor the outer padding measures exposure. Comparing heights across separate vertical scales is equally unsafe.

**2.4.** A hollow marker gives a known subtotal, possibly zero. A filled zero sits at the baseline. A missing stack has no dedicated mark drawn by the bar routine despite the sample in the legend. A complete positive bar can disappear too. On June 30, 3,731,587 bytes against the daily maximum of 4,494,340,897 produce a height of just 408 × 3,731,587 / (1.12 × 4,494,340,897) ≈ 0.30 native pixels. The same day contributes 14 commits and 281 path-days.

Across the six path and byte panels, a check of the bright interior pixels found 86 positive cells without a visible bar. Monthly, weekly and daily counts were 0, 4 and 8 for paths and 2, 21 and 51 for bytes. These overlap in time. Recover the amount and status from numerical evidence before interpreting a blank.

## 3. Cumulative flows and two stocks

**3.1.** Accumulate both applicable commit channels from January 1, 2026, carrying amounts **and coverage counts** forward. January's 169 has 318/318 channel scopes here versus 318/2,418 on its sector bar. December ends at 18,393 with 11,602/11,602. This is a prefix of dated activity on the chosen history, with no claim to a lifetime total of reachable objects.

A month without any numeric amount leaves a gap at that checkpoint. Suppose three consecutive months each have one expected count, with contributions 4, missing and 2. The points are 4 complete, gap and 6 with 2/3 support. A measured middle zero gives 4, 4 and 6 with full support. A month entirely outside applicability adds no expected count. A subsequent complete point is then possible.

**3.2.** At each month's last included date select IDs created by that date and those with unknown creation. Count tracked blob paths and sum their byte lengths. The [state evidence](../03-Evidence/04-Confirmations-ranges-and-corrections.md) must cover the selected date. Neither the history-sensitive start nor an unsupported prior amount selects this stock.

First evaluate the whole reconstructed pair of files and bytes. Use it when both totals are complete. Otherwise substitute both observed totals only if **both** are complete over the whole selected population. If neither pair qualifies, retain each reconstructed result with its own status. A reconstruction of five files and unknown bytes can thus give way to three observed files and 35 bytes. If observed bytes are also missing, retain five and unknown. Picking the best metric separately could display a pair that never described the same set of trees.

**3.3.** A diamond indicates observed substitution. On December 30 all 39 IDs use this basis for 38,238 files and 5,548,740,631 bytes, shown as 5,291.7 MiB. Earlier checkpoints in this edition use reconstruction. A change across the diamond may include the change of source. Only adjacent complete totals are joined. An isolated complete month can have a narrow stack. Subtotal marks can survive outside the line. No interpolation between points certifies the intervening states.

## 4. Who gets a named layer?

**4.1.** For each portfolio metric separately find its last complete checkpoint. A later subtotal cannot replace it for ranking. With none there is no leader table. A current name **or** display label beginning with a configured remainder prefix, compared without regard to case, excludes an ID from naming. In the December mapping the prefixes are `mandat` and `madaraii-pilot`. Rank the remaining positive amounts descending, then numeric ID ascending. Keep up to eight, with none for an all-zero point.

**4.2.** Keep those same IDs for every complete checkpoint. A zero inserted for a missing leader in an earlier complete stack can mean it was outside that earlier population. Give all other contributions, including prefix exclusions, to Other repositories. Show this layer if positive anywhere on a complete checkpoint. At a gap or partial point none of the segments gives a complete breakdown. Compute totals before rounding. One-decimal labels need not sum to the printed total.

**4.3.** Suppose nine eligible IDs all contribute one at the latest complete date. ID 9 loses to IDs 1–8 even if it alone supplied 100 at the preceding checkpoint. That 100 appears in the residual. With ID 1 excluded from naming, ID 9 appears across the history and its old 100 moves into a named layer. Neither old total changes. At December 30 only six IDs are shared by the byte and commit leader sets. The eighth and ninth eligible commit amounts are 639 and 541. The fixed series answers how today's leaders contributed earlier. To ask who led then, rank each period separately and allow the names to change.
