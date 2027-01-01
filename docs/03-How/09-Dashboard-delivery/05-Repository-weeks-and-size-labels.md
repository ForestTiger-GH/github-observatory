# Why did an unchanged week become lighter?

The candidate repository-volume grid shows change relative to each repository's own peak. The right column gives the size observed at the report date. It does not determine the peak.

1. Establish row membership and order.
2. Qualify weekly amounts.
3. Scale complete activity within a row.

## 1. Identify the row

**1.1.** `H-GRID-MEMBERS` **FIXED.** Realize [W-REPOSITORY-GRID](../../02-What/07-Dashboard-claims/05-Repository-volume-and-row-intensity.md#1-row-membership). Take each ID under [H-REPORT-ROSTER](01-Report-date-and-eligible-history.md#1-freeze-the-report-selection) once, including all excluded from leader naming. Use [H-PALETTE](04-Leader-selection-and-residual-layers.md#3-reconcile-the-stacks) and show all applicable project symbols in configured legend order, separately from the primary sector. The reference symbols are $ for Capital Management, 🛡 for Cybersecurity and 🔒 for Private. Use one shared symbol color. Analytical cohorts supply no symbol. Reject indistinguishable symbols. Preserve an unambiguous readable alternative for every row and association.

**Check.** An ID in two projects has one amount and two symbols. A lock establishes only membership in that project. Adding a third membership can change the label width, so recheck clipping even with identical amounts. Grouping by project instead would duplicate the row.

**1.2.** `H-GRID-ORDER` **FIXED.** Realize [W-ROW-ORDER](../../02-What/07-Dashboard-claims/05-Repository-volume-and-row-intensity.md#1-row-membership) and [W-ROW-STOCK](../../02-What/07-Dashboard-claims/05-Repository-volume-and-row-intensity.md#3-scale-and-stock). For every [H-GRID-MEMBERS](05-Repository-weeks-and-size-labels.md#1-identify-the-row) subject on R use file_bytes_present from [H-POINT-SELECTION](../07-Archive-queries/04-State-selection-and-history-thresholds.md#2-choose-before-filtering) on the confirmed observed tree alone. Keep absence, partial amount, zero and complete amount distinct. Show MiB to one decimal under [H-DISPLAY-NUMBER](02-Point-support-and-sector-stacks.md#3-encode-the-amount) on the right, with support. Do not borrow the reconstructed checkpoint or carry earlier evidence.

Order by configured sector position and then numeric amounts before absent amounts, descending unrounded bytes including partial values. Break ties by the full display label in Unicode 15.0 default case-folded code point order then ascending numeric ID. Use the configured label, else short name, else a permitted stable identifier. Resolve collisions before relying on abbreviations. Reorder after a changed size, mapping or label. This compares presented amounts. Alphabetical ordering would preserve more row positions but lose the size comparison.

**Check.** A subtotal of 120 bytes precedes complete 100 then a missing observed value even with a reconstructed 200. All three statuses must remain recoverable. A missing size may be the largest in reality.

## 2. Establish the weekly values

**2.1.** `H-GRID-WEEK` **FIXED.** Realize [W-ROW-COVERAGE](../../02-What/07-Dashboard-claims/05-Repository-volume-and-row-intensity.md#2-weekly-evidence). For each row and each clipped week under [H-REPORT-CALENDAR](01-Report-date-and-eligible-history.md#2-establish-period-boundaries) use the identical History subset and two ordinary endpoint byte quantities as weekly volume in [H-SECTOR-MATRIX](02-Point-support-and-sector-stacks.md#2-use-the-right-grain). Apply [H-PANEL-POINT](02-Point-support-and-sector-stacks.md#1-count-the-contributing-units). Distinguish a week before applicable history, no applicable endpoint, unmeasured, subtotal including zero, complete zero and complete positive. Preserve eligible dates, before and after counts and amounts. Reconcile all row totals and support by sector with the corresponding weekly point before rounding. Recheck a changed domain on both outputs.

**Check.** An eligible Wednesday start cannot owe Monday volume. A 100-byte before value with an unknown applicable after value yields partial 100. It cannot set a peak above a complete 10. Showing it as complete would also corrupt the sector point.

## 3. Recompute the color scale

**3.1.** `H-GRID-PEAK` **FIXED.** Realize [W-ROW-INTENSITY](../../02-What/07-Dashboard-claims/05-Repository-volume-and-row-intensity.md#3-scale-and-stock) for [H-GRID-WEEK](05-Repository-weeks-and-size-labels.md#2-establish-the-weekly-values). Find the largest complete positive weekly amount M in the displayed row. Without one show no peak. For each complete positive v use the fraction ln(1 + 100v/M) / ln(101). Reserve separate indications for all other statuses. Use [H-PALETTE](04-Leader-selection-and-residual-layers.md#3-reconcile-the-stacks)'s shade fraction to mix sector color toward peak slate `#4b5f77` for the peak and lighter `#879bb3` for the label. For the weak color mix 30% sector into the background. Interpolate from weak to peak by the fraction in encoded RGB with nearest-even channel rounding. State the scale, M and underlying values.

Recompute the entire row when the domain or any amount or status changes. Keep absolute comparisons in bytes. Use a common scale only for a separately declared cross-row question. Preserving positions by ID during a comparison avoids interpreting row movement as new activity.

**Check.** At v = M the fraction is one. At v = M/10 it is approximately 0.52. Scaling every complete amount by ten preserves the pattern. Adding a higher peak can dim all earlier positive cells. A row of complete zeros has no peak even with a large partial amount.
