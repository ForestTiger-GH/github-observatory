# Which daily observation does the viewer line show?

The candidate tabularium-viewers series follows one designated subject. A reporting date determines the interval. Each displayed daily count needs its own observation.

1. Establish the subject and values.
2. Construct the line and summary.
3. Re-evaluate the positions after correction.

## 1. Choose a subject and a bucket

**1.1.** `H-VIEWER-SUBJECT` **FIXED.** Realize [W-VIEWER-PANEL](../../02-What/07-Dashboard-claims/06-Daily-viewers-and-corrected-dates.md#1-one-subject) and [W-VIEWER-IDENTITY](../../02-What/07-Dashboard-claims/06-Daily-viewers-and-corrected-dates.md#1-one-subject). For the reference Tabularium subject use stable ID 1375017353, independent of report roster, leader rules and name changes. Bind its current release permission under [H-RECIPIENT-TEST](../01-Run-control/02-Authority-and-workspace-isolation.md#4-exposure-after-combination). Require a new designation edition to change the subject. Hold on disputed binding. For each day of the six-month interval from [H-REPORT-CALENDAR](01-Report-date-and-eligible-history.md#2-establish-period-boundaries) ask for unique_views with this explicit singleton under [H-OPERATOR](../07-Archive-queries/05-Statistical-operations-and-item-lookups.md#1-fix-the-operation). Require its own qualified daily views pair. Preserve the actual total, unique count, common support and acquisition for verification. No list, clone, neighboring date or portfolio maximum can substitute.

**Check.** A second ID now bearing the old name cannot take over an earlier observation. A complete empty report roster can still have an independently authorized subject. Two daily threes cannot establish six distinct people.

## 2. Build the line from dates

**2.1.** `H-VIEWER-POSITIONS` **FIXED.** Realize [W-VIEWER-LINE](../../02-What/07-Dashboard-claims/06-Daily-viewers-and-corrected-dates.md#2-line-and-summary) and [W-VIEWER-SUMMARY](../../02-What/07-Dashboard-claims/06-Daily-viewers-and-corrected-dates.md#2-line-and-summary). For every [H-VIEWER-SUBJECT](06-Daily-viewers-and-late-corrections.md#1-choose-a-subject-and-a-bucket) date apply [H-DAILY-ELIGIBILITY](../07-Archive-queries/06-Coverage-counts-and-qualified-results.md#1-construct-the-support). Plot only complete amounts, including confirmed zeros. Reject a malformed pair and give no unique value to an incomplete pair. Preserve a safe status at leading, interior and trailing gaps including inapplicability, supported omission, unknown reason or withholding. Connect only adjacent complete calendar dates. Use a zero baseline and distinguish an isolated point. No intraday interpolation follows.

Count complete positions and all displayed dates independently. Report the last complete date and value, including zero, separately from R, receipt time and release. With no complete date say so and omit the last value.

**Check.** Gap, zero, three, gap, two gives three of five with one connecting segment and latest two. Three, zero, gap gives two of three and latest zero on day two. A latest-positive caption would lose a genuine reading.

## 3. Revisit a corrected day

**3.1.** `H-VIEWER-CHANGE` **FIXED.** Realize [W-VIEWER-CORRECTION](../../02-What/07-Dashboard-claims/06-Daily-viewers-and-corrected-dates.md#3-a-changed-past-point). After [H-VIEWS-CHANGE](../04-Evidence-reconciliation/02-Provider-state-and-audience-repeats.md#3-bind-a-correction-to-its-source) require the effect at the actual reading under [H-CORRECTION-WITNESS](../06-Publication-and-recovery/04-Lost-replies-and-safe-continuation.md#2-compare-then-and-now). Repeat [H-VIEWER-POSITIONS](06-Daily-viewers-and-late-corrections.md#2-build-the-line-from-dates) on the new selection. Check every ID-date, pair and support against that edition. Recompute adjacent joins, gap intervals, annotations, range, extrema and summary. Compare any reused position against the new reading, including its scope and evidence. Use [H-AS-PUBLISHED](../07-Archive-queries/01-Offline-inputs-and-information-cutoffs.md#1-establish-the-reading) for earlier claims. Require separate proof of any new release.

**Check.** For a report through 14 January assume a direct 1 January omission, a qualified reply for the 14th and all other correction conditions. Four views with three unique for the 1st received at 23:59:59 UTC on the 15th can supply three there after admission. At midnight starting the 16th the omission survives. An existing complete zero survives either receipt. Preserve earlier clones. Moving three to the 2nd can preserve the summary while corrupting the observation. Checking summary alone is insufficient even when the last measured date agrees.
