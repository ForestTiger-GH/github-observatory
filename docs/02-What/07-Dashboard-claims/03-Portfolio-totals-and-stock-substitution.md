# Portfolio totals and the source of a stock checkpoint

Cumulative commits follow dated events. Tracked file and byte totals describe selected states at a checkpoint. Only the first series accumulates. A change of source can move both stock values without a comparable change in the history of edits.

The three totals and the observed substitution indicator are inherited. These checkpoint selection and continuity rules are FIXED for the candidate.

1. Identify the three monthly checkpoints.
2. Accumulate amounts and evidence together.
3. Keep the two stock claims on one source.
4. Read a break or a change of source.

## 1. Three portfolio panels

**1.1.** `W-PORTFOLIO-PANELS` **Inherited.** Use the last included date of each [calendar month](01-Reporting-portfolio-and-display-periods.md#2-calendar-bounds) from January 2026, ending on R. One date can serve as both month end and R. Each view retains [its own leader selection](04-Leaders-and-residual-membership.md).

| View | Quantity at the checkpoint |
| --- | --- |
| portfolio-total-commits | Cumulative dated commits from 1 January 2026 through the checkpoint |
| portfolio-total-files | Tracked blob paths in the selected trees |
| portfolio-total-volume | Full blob bytes per tracked path in those trees, in MiB |

**Check.** A report through 5 January 2027 uses the preceding December end and the January 5 cutoff for the two latest checkpoints. Two paths referencing the same 100-byte blob contribute two files and 200 bytes on the stock date. Summing that stock over both dates does not give a new stock.

## 2. Event prefix

**2.1.** `W-CUMULATIVE-SUPPORT` **Proposed.** Use both commit channels in the [History domain](01-Reporting-portfolio-and-display-periods.md#3-which-dates-count). Preserve the prefix of known amounts by ID, expected, measured and complete counts. A month without any supplied contribution gives no plotted checkpoint. Retain prior amounts and every unmet eligible scope when a later month resumes. A month wholly outside applicability adds no obligation. A complete prefix describes the selected history under this convention. It makes no claim to a lifetime reachable stock.

**Check.** Three months with one expected contribution each give 4 complete, a gap and 2 complete locally. The cumulative points are 4, a gap and 6 on 2/3 support. A complete middle zero instead gives 4, 4 and 6 with full support. Carrying 4 across an unmeasured month could suggest inactivity. A sum of known contributions remains available separately with its scope.

## 3. Paired stock

**3.1.** `W-STOCK-PANEL-DOMAIN` **Proposed.** Use the Stock domain for both quantities. Require files_present and file_bytes_present on the checkpoint date under [confirmed state selection](../06-Reader-results/02-State-selection-and-freshness.md#2-one-date). Evaluate each across the whole eligible portfolio. Use one scope per ID per quantity. A current tree, last-known value, postdated state or unproved continuity cannot replace date-specific evidence. If the selection is empty, state that fact without a measured checkpoint.

**Check.** Imported events before creation can contribute to cumulative activity. They do not make a pre-creation checkpoint eligible under the stock rule. A separate study of reconstructed trees before that date would describe a different population.

**3.2.** `W-STOCK-PAIR` **Proposed.** Use reconstruction when both reconstructed quantities are complete. Otherwise substitute the observed pair only when both observed quantities are complete over the same selection. If neither pair is complete, keep the reconstructed quantities with their individual support. Do not mix sources between IDs or between files and bytes. Preserve the reason for choosing or declining substitution and the dates and clocks of the actual evidence. Distinguish invalid inputs from a legitimate incomplete measurement.

**Check.** Five reconstructed files with unknown bytes and three observed files with 35 observed bytes give the observed pair of three and 35. With observed bytes also missing, retain five and no reconstructed byte amount. A selection of the most complete individual quantities might show five and 35. No measured pair need have those values. Reconsider independent sourcing only for expressly separate questions.

**3.3.** `W-STOCK-DIAMOND` **Inherited.** Mark a complete observed substitution with a diamond on both affected stock panels. Associate it with that date. The mark concerns the evidence used for the whole checkpoint.

**Check.** A fully reconstructed pair with a different complete observed pair uses the reconstructed amounts with no diamond. A neighboring diamond is a reason to check comparability before attributing a change to edits.

## 4. Continuity

**4.1.** `W-CHECKPOINT-LINE` **Proposed.** Join only adjacent complete checkpoints. State the source in words. Identify a source transition wherever connected values have different bases. Show an isolated complete checkpoint and a partial subtotal separately, including zero. Give a gap no quantitative height. Do not read an intervening daily state from a line. Preserve actual counts independently of rounded labels.

**Check.** Complete January, partial February and complete March admit no January-to-March segment. A continuous interpolation would improve visual continuity at the cost of implying unobserved evidence. The two complete totals remain comparable only under their stated eligibility and source conditions.
