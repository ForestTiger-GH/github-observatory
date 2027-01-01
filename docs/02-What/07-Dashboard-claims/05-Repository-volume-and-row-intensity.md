# Repository volume, row intensity and observed size

A dark row can represent a very large repository in a quiet week. The colored cells show activity relative to that repository's own peak. The right edge shows a separate stock. No common byte scale runs down the grid.

The candidate inherits the repository-volume view, its weekly unit, individual scales and observed size. The row selection, interpretation and safeguards below are FIXED for the candidate.

1. Locate a repository, its sector and project symbols.
2. Distinguish an outside date, a gap and a partial amount.
3. Interpret a peak, a flat row and the right edge.

## 1. Row membership

**1.1.** `W-REPOSITORY-GRID` **Inherited.** Give each ID in the [report portfolio](01-Reporting-portfolio-and-display-periods.md#1-which-repositories) one row in repository-volume. Include IDs excluded from leader naming. Columns are the reporting year's clipped weeks. Show ordinary changed endpoint volume as on the [weekly sector panel](02-Sector-activity-and-stack-coverage.md#2-scope-counts-by-measure). Require one distinct visible single-character symbol per project and one shared project symbol color throughout each edition. Show each applicable project symbol in configured legend order, separately from the primary sector. A cohort alone gets no symbol.

**Check.** One row with two symbols has one weekly amount. A new project with symbol `AB`, reuse of another project's symbol or a separate color for one project violates the legend contract. The reference profile uses $ for Capital Management, 🛡 for Cybersecurity and 🔒 for Private, in that order. The lock indicates a project assignment and proves nothing about source visibility.

**1.2.** `W-ROW-ORDER` **Proposed.** Order first by sector position. Within sector put numeric observed sizes before absent ones, then use descending known byte amount, full display label in Unicode 15.0 default case-folded code point order and ascending numeric ID. Use a configured label, otherwise the available short name, otherwise an authorized stable identifier. A partial numeric size participates in ordering with its status exposed. Require an unambiguous alternative for shortened, identical or unreadable labels and symbols.

**Check.** A subtotal of 120 bytes can precede a complete 100. A missing size might be larger than either. This orders the presented amounts. It cannot certify the true size ranking. A fixed alphabetical layout would favor positional continuity over the size comparison.

## 2. Weekly evidence

**2.1.** `W-ROW-COVERAGE` **Proposed.** Distinguish a week wholly before applicable history, no applicable endpoint, an unmeasured week, a partial subtotal including zero, a complete zero and a complete positive. For a week crossing the start, consider only eligible dates. Keep the actual day bounds and support of both sides. A partial subtotal never sets the scale. Apply [the point rule](01-Reporting-portfolio-and-display-periods.md#4-support-for-one-mark) to both the row and its corresponding sector. Reconcile amounts using unrounded bytes.

**Check.** A measured 100 before, no known after and a second complete week of 10 give a subtotal of 100 then a complete 10. Only 10 can establish the peak. Treating the first amount as complete would dim the second and misrepresent confidence.

## 3. Scale and stock

**3.1.** `W-ROW-INTENSITY` **Proposed.** Preserve the logarithmic scale per ID. For complete positive v and maximum complete positive M in the displayed row, the fraction from weak to peak color is ln(1 + 100v/M) / ln(101). Show the scale, the peak and the underlying values in an accessible form. Without a positive complete value the row has no peak. Keep separate zero and coverage indications. The reference appearance mixes the [ID shade](04-Leaders-and-residual-membership.md#4-stable-appearance) into distinct slate tones for the peak and label, with a lighter slate for the label.

**Check.** Equal positive complete weeks all reach the peak. One tenth of the maximum gives about 52% of the range. Multiplying every amount by ten preserves the fractions. Adding a higher peak can dim old values. Use the exact quantities for absolute comparisons across IDs. A common color scale would make that comparison easier but obscure small local peaks.

**3.2.** `W-ROW-STOCK` **Inherited.** Show file_bytes_present from the [confirmed observed tree](../06-Reader-results/02-State-selection-and-freshness.md#2-one-date) for R on the right, in MiB to one decimal place with its qualification. No reconstruction or last-known substitution applies here. Retain the distinction between absent size and rounded size.

**Check.** A repository with one MiB of unchanged observed files and a complete inactive week has a size of 1.0 MiB and zero weekly activity. If today's observation is missing, a reconstructed 1.0 MiB cannot supply this column.
