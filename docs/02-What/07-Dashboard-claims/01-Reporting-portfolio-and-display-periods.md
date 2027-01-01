# Reporting portfolio, display periods and point coverage

A chart of the current portfolio can include work from before a repository's recorded creation date. It can also omit a repository once visible to the observer. The report date chooses one population. Each panel then selects the dates and measures that apply to it.

The candidate retains the December 2026 README panel set. The selection rules and qualifications below are FIXED for the candidate. A report refers to one evidence edition.

1. Select the reporting day and its portfolio.
2. Resolve the three calendars.
3. Distinguish the full grid, applicable history and stock.
4. Qualify an amount at display resolution.

## 1. Which repositories?

**1.1.** `W-REPORT-DATE` **Proposed.** Bound the reading by yesterday in UTC at the start of the reading, and by a requested upper date if earlier. From 1 January 2026 through that inclusive bound use the latest date R with a valid [complete discovery](../02-Repository-population/01-Repository-identity-and-discovery.md#3-what-survives-another-attempt). A later incomplete scan does not advance R. A dispute that could change the choice blocks a new report until resolved. If no qualifying date exists, give only the no-report explanation in the dashboard area. Do not reference old panels as current.

**Check.** At 00:01 UTC on 2 January 2027, an incomplete 1 January scan and a complete 31 December scan give R = 31 December. Using the newest partition would appear fresher but could silently remove members. A known complete zero-ID traversal on 1 January instead selects 1 January and an empty portfolio.

**1.2.** `W-REPORT-ROSTER` **Proposed.** State R, the selected [reading edition](../06-Reader-results/01-Repository-profiles-and-selection.md#1-one-profile-several-observations) and the number of distinct positive IDs from that discovery. Use those IDs across the historical panels. The single designated audience series selects its own subject. Use the reading edition's latest admitted descriptions and [portfolio assignments](../06-Reader-results/04-Portfolio-and-material-mappings.md#1-portfolio-assignments). Label this as a retrospective selection. Never infer earlier membership from the choice. Preserve only authorized labels and breakdowns.

**Check.** ID 11 seen in July but absent at R contributes nothing to this fixed portfolio. ID 12 present at R can contribute recorded July events even if it entered the observer's scope in August. A dated-roster report would instead measure what the observer saw then. Recomputing through July on a later edition cannot establish what the July release showed.

## 2. Calendar bounds

**2.1.** `W-DISPLAY-PERIODS` **Inherited.** Show calendar months from January 2026, Monday through Sunday weeks from 1 January of R's calendar year, and daily observations over six calendar months. End with R included. Keep the actual first and last days of every period, including partial months and weeks. Resolve all boundaries in UTC. A January report keeps the preceding monthly history and restarts the weekly row.

**Check.** With R = 5 January 2027 the weekly cells include 1–3 and 4–5 January. The Monday on 28 December 2026 can be an axis position only. Thirteen months have begun since January 2026.

**2.2.** `W-SIX-MONTH-START` **Proposed.** From the day after R move back six calendar months, retaining the day of month or using the destination month's final day if shorter. Include that date. Keep the full resulting daily interval even where it crosses the monthly origin. State the actual day count. Calendar length and evidence completeness are independent.

**Check.** R = 30 December 2026 gives an exclusive end of 31 December and a first day of 30 June. Starting 1 July loses one day. R = 5 January 2027 gives a first day of 6 July 2026. A fixed 182-day period would favor equal duration over the calendar convention and requires its own label.

## 3. Which dates count?

**3.1.** `W-DISPLAY-DOMAIN` **Proposed.** Use the following three explicit date rules. Keep excluded dates separate from unmeasured ones. The history rule is a convention for this display. It cannot certify absence of earlier work.

| Domain | Expected subjects |
| --- | --- |
| Full | Every selected ID on every included date |
| History | Each selected ID from its history start, inclusive |
| Stock | Each selected ID created by the checkpoint date and each ID of unknown creation |

For History use the recorded UTC creation day. Where unknown, use the earliest among the first calendar partition, all known creation dates of selected IDs and all applicable history and flow reconstruction starts for those IDs through R. Use R for a missing minimum. Move an ID's start earlier for any admitted numerical commit count on an earlier day, including zero on either channel. Include relevant evidence before the first chart date in this test. Never use a stock confirmation alone to move an event boundary.

**Check.** Three dates end on the creation day. The second has a proven zero and the first has no evidence. Full includes all three. History includes the last two. Stock excludes that ID on the second date. A rule based on first positive activity would hide proven inactivity. A full grid remains preferable where the question explicitly includes pre-creation exposure.

## 4. Support for one mark

**4.1.** `W-DISPLAY-POINT` **Proposed.** Use [the native contribution](../06-Reader-results/03-Statistical-reduction-and-coverage.md#2-scope-evidence) for each required scope. Use no additional event verification threshold in this display. Exclude proved inapplicable scopes and keep their reason. For other scopes retain expected count, supplying count and complete count separately. Add only comparable supplied contributions. A complete mark requires at least one measured contribution and complete evidence for the entire applicable selection. A number otherwise is a qualified subtotal. Without a supplied number show no measured point. Preserve the underlying reasons, including partial evidence without an amount.

An empty population can have an [exact empty sum](../06-Reader-results/01-Repository-profiles-and-selection.md#3-filters-incomplete-discovery-and-empty-sets) in an additive query. At the display identify empty selection without a measured mark. Distinguish this from outside history, no applicable unit and missing evidence. Withhold a disputed value. Never treat a withheld contribution as a safe public subtotal without evaluating the combination.

**Check.** An exact zero and an absent amount give a zero subtotal on one of two expected scopes. A partial zero and a complete zero can supply two of two with only one complete. Neither is a confirmed zero total. A count of supplying scopes alone misses the second case.

**4.2.** `W-DISPLAY-PRECISION` **Proposed.** Retain exact integer units and support before conversion, ranking or rounding. One MiB is 1,048,576 bytes. For one-decimal volume labels use nearest tenth with ties to even. Give a positive rounded to zero an explicit subprecision indication. A rounded subtotal must carry an approximation qualification. Use exact units for a claimed numerical lower bound. Keep category qualifications independent of any complete aggregate.

**Check.** One byte must remain distinguishable from measured zero. A subtotal of 60,000 bytes rounds to 0.1 MiB, which exceeds the known amount. Claiming at least 0.1 MiB could overstate the evidence. Rounding each contributor before summing can also change the visible total.
