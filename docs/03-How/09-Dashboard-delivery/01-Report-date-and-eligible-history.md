# Which dates and subjects enter a report?

The candidate dashboard describes one retrospective selection. Fix the time of the reading independently of the collection that triggered it. Apply the same domain rules to the visual and numerical readings.

1. Choose the reporting date and roster.
2. Form the three calendars.
3. Establish eligibility for each quantity.

## 1. Freeze the report selection

**1.1.** `H-REPORT-DATE` **FIXED.** Realize [W-REPORT-DATE](../../02-What/07-Dashboard-claims/01-Reporting-portfolio-and-display-periods.md#1-which-repositories). At the start of [H-READ-ROOT](../07-Archive-queries/01-Offline-inputs-and-information-cutoffs.md#1-establish-the-reading) record an authoritative UTC instant. Cap the reporting range at yesterday or an explicitly earlier through date, inclusive. Starting at the cap, search backwards to 1 January 2026 using [H-READ-ROSTER](../07-Archive-queries/02-Repository-selection-and-overlapping-groups.md#1-bind-the-subjects). Skip absence and incomplete discovery. Stop on the first valid complete discovery, including an empty one, and call its date R. Hold a new report if an unresolved defect can change that choice. Without any qualifying date return a no-report explanation for the bounded search. Do not present previous panels as current.

**Check.** At 00:01 UTC on 2 January 2027, incomplete 1 January followed in reverse by complete 31 December yields R on 31 December. A complete empty scan on 1 January instead selects that date. Latest partition alone would hide the difference.

**1.2.** `H-REPORT-ROSTER` **FIXED.** Realize [W-REPORT-ROSTER](../../02-What/07-Dashboard-claims/01-Reporting-portfolio-and-display-periods.md#1-which-repositories) for [H-REPORT-DATE](01-Report-date-and-eligible-history.md#1-freeze-the-report-selection). Take the distinct positive stable IDs on R, retain the supporting observer and clock and verify the discovery count. Bind these IDs by [H-FIXED-SET](../07-Archive-queries/02-Repository-selection-and-overlapping-groups.md#1-bind-the-subjects) throughout the portfolio panels. Use the same reading's latest admitted descriptions under [H-METADATA-FILES](../04-Evidence-reconciliation/03-Archive-files-and-logical-records.md#4-resolve-descriptive-files) and one [H-PORTFOLIO-EDITION](../07-Archive-queries/02-Repository-selection-and-overlapping-groups.md#2-intersect-the-declared-axes). State R, count and edition. Treat this as a retrospective selection. Keep the designated viewer subject independent. Require [H-RECIPIENT-TEST](../01-Run-control/02-Authority-and-workspace-isolation.md#4-exposure-after-combination) for each proposed disclosure including a label or group.

**Check.** ID 11 seen in July but absent at R is excluded. ID 12 present at R can supply July activity before joining this observer in August. A dated population could answer what was seen each month. Neither population by itself establishes what an earlier report showed.

## 2. Establish period boundaries

**2.1.** `H-REPORT-CALENDAR` **FIXED.** Realize [W-DISPLAY-PERIODS](../../02-What/07-Dashboard-claims/01-Reporting-portfolio-and-display-periods.md#2-calendar-bounds) and [W-SIX-MONTH-START](../../02-What/07-Dashboard-claims/01-Reporting-portfolio-and-display-periods.md#2-calendar-bounds). Set the exclusive end to the day after R in UTC. For the monthly row start on 1 January 2026 and advance to successive month starts. For the weekly row start on 1 January of R's year and advance to each strictly following Monday. For the daily row subtract six from the end's month index, preserving its day number capped at the destination month's last day. Advance one calendar day at a time even across the monthly origin.

Stop every interval at the earlier of the next boundary and the exclusive end. Preserve start and last included date, actual day count and any partial period. Group exactly those dates. An axis tick outside the range carries no exposure. Rebuild all affected calendars on a changed R.

**Check.** R on 30 December 2026 gives 30 June through 30 December, 184 days. Starting 1 July loses a day. R on 5 January 2027 gives daily start 6 July 2026, thirteen monthly positions and weeks 1–3 and 4–5 January. The preceding Monday adds no December data to the weekly row. Fixed-length windows would permit equal exposure by construction but change the calendar question.

## 3. Bind the domain

**3.1.** `H-REPORT-DOMAIN` **FIXED.** Realize [W-DISPLAY-DOMAIN](../../02-What/07-Dashboard-claims/01-Reporting-portfolio-and-display-periods.md#3-which-dates-count) for [H-REPORT-ROSTER](01-Report-date-and-eligible-history.md#1-freeze-the-report-selection). For each selected ID determine its UTC creation day from the admitted description when known. Compute a fallback as the earliest among the first calendar partition, all selected known creation days and applicable history and flow reconstruction starts for selected IDs through R, using R when none exists. Use the bound reading including evidence earlier than [H-REPORT-CALENDAR](01-Report-date-and-eligible-history.md#2-establish-period-boundaries).

- Full takes all selected IDs every included day.
- History starts each ID on its creation day or the fallback if unknown. Search through R for earlier numerical commits under [H-READ-GRAIN](../07-Archive-queries/05-Statistical-operations-and-item-lookups.md#2-bind-one-contribution) on either channel without an extra threshold. Move the start back to the earliest such day including a proved zero. Check applicable empty ranges as well as direct rows. A stock witness alone cannot move the start.
- Stock at a checkpoint takes IDs with creation day on or before that date and IDs of unknown creation. An earlier event changes no creation date.

Keep the reason for every exclusion or unproved selection. Recompute the dependent windows after a recovered earlier count or a descriptive correction. A simpler first-positive rule loses known inactivity. The convention supplies a display boundary only.

**Check.** For three days ending on creation, with a proved commit zero on the second and nothing earlier, Full has three dates and History two. Stock excludes that subject on the second. A zero before the displayed window can move History to include every displayed day.
