# Sector activity, exposure and stacked amounts

A merge can raise the commit bar while leaving ordinary path and volume activity at zero. An unobservable bar can also hide a positive measurement. A reader needs the event definition and its support before comparing any two heights.

This candidate inherits three measures on three calendars. The domains, coverage and interpretation of the marks are FIXED for the candidate.

1. Locate a sector panel and its units.
2. Identify the expected contributors.
3. Recover the amount behind a stack.

## 1. Nine sector panels

**1.1.** `W-SECTOR-PANELS` **Inherited.** Provide all nine named views below for a [dated report](01-Reporting-portfolio-and-display-periods.md#2-calendar-bounds). Use each contributing ID's one primary sector, including Others. The row supplies the calendar. The column supplies the measurement.

| Calendar | Commit count | Path count or path-days | File endpoint volume in MiB |
| --- | --- | --- | --- |
| Monthly | monthly-commits | monthly-files | monthly-volume |
| Weekly | weekly-commits | weekly-files | weekly-volume |
| Daily | daily-commits | daily-files | daily-volume |

**Check.** The daily view of a Monday can contribute to one weekly stack and one monthly stack in the same column. Adding those two stacks counts that Monday twice. A project symbol contributes no additional quantity.

**1.2.** `W-SECTOR-MEASURES` **Inherited.** Count dated commits, including ordinary roots and merges. For paths and file volumes use ordinary changes only. Count each distinct primary changed path once within its repository-day. Add those counts as path-days over time. Add the full admitted before and after blob byte sizes of each [file operation](../03-Measured-quantities/07-File-operations-and-endpoint-counts.md). Use one common volume conversion after summation.

**Check.** A path modified twice on Monday and once on Tuesday contributes three operations and two path-days. If each change has a one-MiB old and new blob it adds six MiB of volume even at constant file size. A later merge contributes to the commit panel alone.

## 2. Scope counts by measure

**2.1.** `W-SECTOR-DOMAINS` **Proposed.** Apply [Full and History](01-Reporting-portfolio-and-display-periods.md#3-which-dates-count) consistently on all three calendars. The requested scopes are the following, before exclusions for proved inapplicability.

| Column | Domain | Scopes per ID-day |
| --- | --- | --- |
| Commits | Full | One commits count for each of non_merge and merge_first_parent |
| Files | History | One non_merge unique_changed_paths |
| Volume | History | One non_merge file_bytes_before and one non_merge file_bytes_after |

Preserve coverage for each sector and for the combined point. Record whether Others includes an unassigned contribution. Do not equate an omitted segment with known zero.

**Check.** An ID starts on Wednesday in a seven-day week with no earlier evidence. Four complete days can yield 8/14 channel counts, 4/4 path counts and 8/8 endpoint amounts. A known before quantity cannot supply its missing after quantity. Restricting every panel to History would make the denominators easier to align but would erase uncertainty in the full-roster activity question.

## 3. Reading a stack

**3.1.** `W-STACK-STATUS` **Proposed.** Use a common zero baseline within a panel. Stack supplied nonnegative amounts in the configured sector order. State the vertical unit and scale. Give a subtotal a hollow marker at its known height, including zero, and distinguish confirmed zero at the baseline. Give gaps and out-of-domain positions an explicit status. Make an otherwise invisible positive identifiable without increasing its quantitative height. Provide the same statuses and amounts in a non-color reading. Preserve the actual covered interval independently of graphical padding.

**Check.** A day with one small positive sector on a scale set by an outlier may occupy less than half a pixel. An empty-looking cell could represent that day, a gap or an empty domain. Its companion value must discriminate the three. A mandatory minimum bar height would exaggerate a measured ratio. A separate presence indication or accessible value can preserve both facts.
