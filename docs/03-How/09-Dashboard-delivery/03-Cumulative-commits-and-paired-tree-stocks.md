# Which quantity survives at a monthly checkpoint?

The candidate uses one calendar for three views. A cumulative event point depends on its history. A stock uses evidence for the checkpoint itself.

1. Choose checkpoint dates and accumulate events.
2. Select a whole stock pair.
3. Draw only supported connections.

## 1. Determine the checkpoint

**1.1.** `H-CHECKPOINT-DATES` **FIXED.** Realize [W-PORTFOLIO-PANELS](../../02-What/07-Dashboard-claims/03-Portfolio-totals-and-stock-substitution.md#1-three-portfolio-panels). For each monthly period in [H-REPORT-CALENDAR](01-Report-date-and-eligible-history.md#2-establish-period-boundaries) take its final included date once. Use that sequence for portfolio-total-commits, portfolio-total-files and portfolio-total-volume. Keep each series' own status, quantities by ID, reporting source and ranking eligibility. Label the partial last month. Do not equate adding stocks with counting changes.

**Check.** At 5 January 2027 the two latest positions are 31 December and 5 January. At 31 January use a single January position. Two tracked paths to one 100-byte blob give two files and 200 bytes on the date.

**1.2.** `H-CUMULATIVE-POINT` **FIXED.** Realize [W-CUMULATIVE-SUPPORT](../../02-What/07-Dashboard-claims/03-Portfolio-totals-and-stock-substitution.md#2-event-prefix) from 1 January 2026 through each [H-CHECKPOINT-DATES](03-Cumulative-commits-and-paired-tree-stocks.md#1-determine-the-checkpoint) position. Take both commit channels for History under [H-REPORT-DOMAIN](01-Report-date-and-eligible-history.md#3-bind-the-domain) and apply [H-PANEL-POINT](02-Point-support-and-sector-stacks.md#1-count-the-contributing-units). Starting with no contributions, maintain a running sum of supplied amounts per ID, with expected, supplying and complete counts for all eligible dates. Add each month's contributions and deficits once. An entirely inapplicable month adds no obligation. An applicable gap adds the expected units.

Plot a point only when **that month** supplies at least one amount, including zero. Otherwise keep the prefix for future use and show the reason for the absent position. On resumption use the whole prefix support. For a contributing month require every applicable prefix unit complete before marking the cumulative value complete. Retain prior ID contributions even without new events for that ID. A changed month requires rechecking every dependent prefix. Do not interpret this as reachable stock.

**Check.** Four complete, missing, two complete with one required unit per month give four, gap, six with two of three supplied at the end. Substitute measured zero for the missing amount and obtain complete four, four, six. Carrying a visible four through a gap would suggest measured inactivity.

## 2. Choose both stocks together

**2.1.** `H-CHECKPOINT-STOCK` **FIXED.** Realize [W-STOCK-PANEL-DOMAIN](../../02-What/07-Dashboard-claims/03-Portfolio-totals-and-stock-substitution.md#3-paired-stock) and [W-STOCK-PAIR](../../02-What/07-Dashboard-claims/03-Portfolio-totals-and-stock-substitution.md#3-paired-stock). For each date use the same Stock selection under [H-REPORT-DOMAIN](01-Report-date-and-eligible-history.md#3-bind-the-domain) for files_present and file_bytes_present. Take one unit per eligible ID per metric. With no eligible ID show the empty domain and no measured stock. For each source tested resolve confirmed partition evidence under [H-POINT-SELECTION](../07-Archive-queries/04-State-selection-and-history-thresholds.md#2-choose-before-filtering). Never use as_of, a neighboring date or an unconfirmed earlier body. Apply [H-PANEL-POINT](02-Point-support-and-sector-stacks.md#1-count-the-contributing-units) independently by quantity. Require a consistent family and valid coverage for each ID. Treat a defect affecting the decision as a hold, never as grounds for substitution.

1. Choose reconstruction if both portfolio quantities are complete over the same eligible IDs.
2. Otherwise test the whole observed pair. Choose it only if both quantities are complete for those IDs.
3. Otherwise keep reconstruction with the individual status of each quantity, including missing. Record the reason for declining substitution. Preserve source, effective evidence, body, date and coverage at every selection.

**Check.** Five reconstructed files without bytes and three observed files with 35 observed bytes give three and 35. Remove the observed bytes and retain five and a gap. Two IDs with complementary complete pairs in different sources cannot form one complete stock. Picking a source per cell could improve coverage for separately defined questions but would invent a common checkpoint.

## 3. Make the source visible

**3.1.** `H-CHECKPOINT-MARKS` **FIXED.** Realize [W-STOCK-DIAMOND](../../02-What/07-Dashboard-claims/03-Portfolio-totals-and-stock-substitution.md#3-paired-stock) and [W-CHECKPOINT-LINE](../../02-What/07-Dashboard-claims/03-Portfolio-totals-and-stock-substitution.md#4-continuity). Mark a complete observed substitution from [H-CHECKPOINT-STOCK](03-Cumulative-commits-and-paired-tree-stocks.md#2-choose-both-stocks-together) on both stock panels with a diamond at that date. Describe the source in words. Use no substitution marker on reconstructed stocks or [H-CUMULATIVE-POINT](03-Cumulative-commits-and-paired-tree-stocks.md#1-determine-the-checkpoint). Keep unrounded support and apply [H-DISPLAY-NUMBER](02-Point-support-and-sector-stacks.md#3-encode-the-amount) only for presentation. Show isolated complete marks, distinct partial totals even at zero and no quantitative height for gaps. Join only neighboring complete positions. Identify any connected change of source. Use zero as the magnitude baseline. Do not infer daily movement from a segment.

**Check.** Complete January, partial February and complete March have no connecting segment. A complete observed February instead allows both connections, with source changes identified against reconstructed neighbors. Interpolation across a missing date would imply evidence the reader cannot recover.
