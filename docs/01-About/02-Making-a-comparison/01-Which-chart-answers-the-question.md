# Which chart answers the question?

In the target dashboard, “files” can mean paths present on one date, paths touched per day or individual changes. Choose the unit before comparing heights. The examples below use invented cases. Each panel needs the same authorized reading edition and its own coverage check.

1. Choose one of sixteen panels by unit and period.
2. Check the source, leaders and remainder at a checkpoint.
3. Compare weekly amounts when rows have different scales.
4. Understand how roles and languages group the work.

## 1. Find the unit beside the panel name

**1.1.** The nine [sector charts](../../02-What/07-Dashboard-claims/02-Sector-activity-and-stack-coverage.md#1-nine-sector-panels) divide contributions by primary sector. Each cell below names one panel. Commits include merges. Paths and volume use ordinary changes, including roots and excluding merges. Volume adds the full sizes before and after each operation. One MiB is 1,048,576 bytes.

| Period | Commits | Paths within a day, summed as path-days across days | Changed volume in MiB |
| --- | --- | --- | --- |
| Month | monthly-commits | monthly-files | monthly-volume |
| Week | weekly-commits | weekly-files | weekly-volume |
| Day | daily-commits | daily-files | daily-volume |

**1.2.** Check [who owes each amount](../../03-How/09-Dashboard-delivery/01-Report-date-and-eligible-history.md#3-bind-the-domain). Sector commits cover the full report roster each day. Path and volume histories start separately per repository, normally at creation. Unknown creation uses the documented fallback. An earlier proved commit count, even zero, can move that start back. Look for both byte amounts and their coverage in the [sector calculation](../../03-How/09-Dashboard-delivery/02-Point-support-and-sector-stacks.md#2-use-the-right-grain). An applicable missing side can leave only a subtotal.

**1.3.** For a report through **5 January 2027**, monthly periods start in January 2026 and number 13, with the last month clipped. Weeks reset in the reporting year, giving 1–3 and 4–5 January. Daily positions start on 6 July 2026. A December tick on the weekly axis adds no work. The [calendars](../../03-How/09-Dashboard-delivery/01-Report-date-and-eligible-history.md#2-establish-period-boundaries) overlap. Adding a week and a month can count a day twice.

**1.4.** Use the [numerical reading](../../03-How/09-Dashboard-delivery/08-Preview-and-numerical-reading.md#2-supply-a-keyboard-route) for exact amounts, support and missing positions. One byte can round to 0.0 MiB and must still be identified as positive. The other seven panels answer the following questions.

| Panel | Quantity in this design | Limit to check |
| --- | --- | --- |
| portfolio-total-commits | Cumulative dated commits from January 2026 at monthly checkpoints | Both channels across eligible history, gaps in the prefix |
| portfolio-total-files | Tracked file paths at a checkpoint | Tree selection on that date |
| portfolio-total-volume | Full bytes of those paths, displayed in MiB | Same tree source as files |
| repository-volume | Weekly ordinary change volume by repository | Scale within each row |
| tabularium-viewers | Daily unique views for the designated repository | Six calendar months, no union of people |
| material-roles | Monthly ordinary change occurrences by measured role | Repeated edits count again |
| implementation-languages | Implementation file paths by language | Confirmed observed trees on the report date |

## 2. Which history supports a checkpoint?

**2.1.** The [portfolio checkpoints](../../02-What/07-Dashboard-claims/03-Portfolio-totals-and-stock-substitution.md#1-three-portfolio-panels) use the last included date in each month. For cumulative commits, four in the first month, an entirely missing required month and two in the third give four, a gap and a [subtotal of six](../../03-How/09-Dashboard-delivery/03-Cumulative-commits-and-paired-tree-stocks.md#1-determine-the-checkpoint). A measured zero in the middle instead gives four, four and six with complete support if the other months are complete. A cumulative event count need not equal the number of commits reachable from a particular version.

**2.2.** For files and bytes use the [same source for the whole selection](../../03-How/09-Dashboard-delivery/03-Cumulative-commits-and-paired-tree-stocks.md#2-choose-both-stocks-together). Exclude repositories known to have been created later. Prefer a complete reconstructed pair. If it is incomplete, a complete observed pair can replace it together, marked by a diamond on both charts. Otherwise keep reconstruction and each measure's own limitation. A disputed source that could change the choice requires investigation. Five reconstructed files with missing bytes and a complete observed pair of three files and 35 bytes give **three and 35**. Remove the observed bytes and the answer becomes five and a gap. Never sum successive snapshots to find today's stock. Even the same total can hide a change. Suppose two eligible repositories have three and five files in a complete reconstructed pair. In another edition missing reconstructed bytes force a complete observed pair with six and two files. Both totals are eight, yet a ranking at this checkpoint reverses their order.

**2.3.** Each portfolio chart fixes [up to eight named leaders](../../03-How/09-Dashboard-delivery/04-Leader-selection-and-residual-layers.md#2-select-once-per-view) at that measure's latest complete checkpoint. A later subtotal cannot reset them. Eligible positive amounts compete by decreasing amount, then increasing ID. No complete point means no ranking. At complete points, remaining contributions enter [Other repositories](../../03-How/09-Dashboard-delivery/04-Leader-selection-and-residual-layers.md#3-reconcile-the-stacks) once, including those excluded from naming. A February leader created in February can occupy zero height in January stock because it was outside the population. That [structural zero](../../02-What/07-Dashboard-claims/04-Leaders-and-residual-membership.md#3-residual-and-structural-zeros) proves no observation. A missing required insider prevents a complete breakdown.

## 3. Two equally intense cells can mean one and a hundred

**3.1.** Each repository has [one sector for display](../../03-How/07-Archive-queries/02-Repository-selection-and-overlapping-groups.md#2-intersect-the-declared-axes), with Others last as the fallback. Projects can overlap. Two symbols on one row still give one contribution. A symbol indicates membership, never access. A defective [legend](../../03-How/09-Dashboard-delivery/04-Leader-selection-and-residual-layers.md#3-reconcile-the-stacks) can block the image while independently proved membership remains usable. A portfolio layer's assigned shade does not update automatically when sizes change.

**3.2.** In `repository-volume` use the [weekly bytes](../../03-How/09-Dashboard-delivery/05-Repository-weeks-and-size-labels.md#2-establish-the-weekly-values) for absolute comparisons. The strongest intensity is relative to each row's largest complete positive week. Rows peaking at 1 MiB and 100 MiB both reach full intensity. A new complete peak can dim earlier cells. A partial amount cannot set the [peak](../../03-How/09-Dashboard-delivery/05-Repository-weeks-and-size-labels.md#3-recompute-the-color-scale). The size beside the row uses observed file bytes on the report date. Match IDs after a reorder.

## 4. A changed label or a changed measurement?

**4.1.** Two ordinary changes to one path on the same day give two operations in [material roles](../../03-How/09-Dashboard-delivery/07-Role-operations-and-implementation-languages.md#1-assign-each-operation-once) and one daily path. A measured unknown role belongs to Unknown. Missing evidence cannot supply that group. A total can be complete even if the split remains partial.

**4.2.** Four implementation paths and two test paths mapped to Python give four in the [language chart](../../03-How/09-Dashboard-delivery/07-Role-operations-and-implementation-languages.md#3-count-observed-implementation-paths). It names up to ten positive languages, pools further positive names and keeps Unknown and No language mapping separate. Missing data can change the [order and tail](../../03-How/09-Dashboard-delivery/07-Role-operations-and-implementation-languages.md#3-count-observed-implementation-paths) even when the visible bars are complete.

**4.3.** A new [reading map](../../03-How/07-Archive-queries/03-Material-predicates-and-unresolved-contributions.md#1-translate-recorded-coordinates) can regroup recorded file types without changing the observations. Recompute the dependent dates together. A [new measurement rule](../../02-What/04-Evidence-preservation/05-Reconstruction-ranges-and-tree-evidence.md#5-stock-replacement) that splits an old unknown category can require information no longer available. Without an authorized new measurement or sufficient translation evidence, keep the old interpretation and withhold that comparison.
