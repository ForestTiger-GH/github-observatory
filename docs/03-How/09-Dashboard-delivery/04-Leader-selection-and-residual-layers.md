# Who is named in the portfolio history?

For the candidate report, decide which IDs can be named before sorting positive amounts. Exclusions affect naming. They leave the eligible portfolio and totals intact.

1. Resolve names and exclusions.
2. Fix the series membership.
3. Reconcile residuals and colors.

## 1. Determine naming eligibility

**1.1.** `H-RANK-CANDIDATE` **FIXED.** Realize [W-LEADER-EXCLUSIONS](../../02-What/07-Dashboard-claims/04-Leaders-and-residual-membership.md#1-eligible-names) and [W-RANK-LABEL](../../02-What/07-Dashboard-claims/04-Leaders-and-residual-membership.md#1-eligible-names) on [H-REPORT-ROSTER](01-Report-date-and-eligible-history.md#1-freeze-the-report-selection). Resolve the current short repository name and configured display label or that short name as fallback. Test both against each configured literal prefix after Unicode 15.0 default case folding of both operands. The reference prefixes are mandat and madaraii-pilot. Compare at the beginning only. Exclude a match from naming across the three portfolio views. Keep an ID with no proved repository name out of naming and record the limitation. Recheck on recovered evidence. An alias cannot cure missing identity or permission.

**Check.** An alias beginning MANDAT excludes even a repository named alpha. An interior occurrence inside xmandat alone does not. Excluding the ID from the total as well would change the roster. A denied breakdown instead needs a new exposure test.

## 2. Select once per view

**2.1.** `H-FIXED-LEADERS` **FIXED.** Realize [W-LEADER-DATE](../../02-What/07-Dashboard-claims/04-Leaders-and-residual-membership.md#2-latest-complete-checkpoint) and [W-LEADER-ORDER](../../02-What/07-Dashboard-claims/04-Leaders-and-residual-membership.md#2-latest-complete-checkpoint) independently for each measure under [H-CHECKPOINT-DATES](03-Cumulative-commits-and-paired-tree-stocks.md#1-determine-the-checkpoint). Search back for the latest complete value of that measure, using [H-CUMULATIVE-POINT](03-Cumulative-commits-and-paired-tree-stocks.md#1-determine-the-checkpoint) or the applicable member of [H-CHECKPOINT-STOCK](03-Cumulative-commits-and-paired-tree-stocks.md#2-choose-both-stocks-together). Retain the date and source. Without a complete value issue no ranking. At a complete value take [H-RANK-CANDIDATE](04-Leader-selection-and-residual-layers.md#1-determine-naming-eligibility) contributors with positive exact amounts. Sort descending by integer amount, then ascending by numeric ID. Take up to eight, show a cutoff tie and explain which equals were selected. Retain that set and order across complete dates. At a complete all-zero anchor name none.

**Check.** With nine equal positives numbered 2 to 10 choose 2 through 9. A later subtotal cannot replace that anchor. If only bytes have a later complete date, only that view can move its anchor. Always ranking current amounts would confuse changes in membership with changes of quantity.

## 3. Reconcile the stacks

**3.1.** `H-RESIDUAL` **FIXED.** Realize [W-REMAINDER](../../02-What/07-Dashboard-claims/04-Leaders-and-residual-membership.md#3-residual-and-structural-zeros) and [W-STRUCTURAL-ZERO](../../02-What/07-Dashboard-claims/04-Leaders-and-residual-membership.md#3-residual-and-structural-zeros). For each complete date allocate exact contributions to [H-FIXED-LEADERS](04-Leader-selection-and-residual-layers.md#2-select-once-per-view) in order. Use zero geometry for a named ID outside that checkpoint's applicable population, retaining its outside-domain reason. For cumulative quantities evaluate applicability across the prefix. A required missing contribution prevents complete decomposition. A measured or legitimately inferred zero retains its own evidence.

Accumulate every remaining contribution, including excluded IDs, once under Other repositories. Check that the exact named sum plus residual equals the total. Show this residual series when positive anywhere on complete dates. On incomplete dates give no complete stack. Recheck every complete date on a changed anchor or exclusion. A per-date top eight can be a separate comparison but cannot fill these layers.

**Check.** A new leader created in February can have structural zero in January stock while a ninth ID then contributes 100 to the residual. Withdrawing January evidence for an eligible ID instead prevents that complete stack. After a prefix edit the 100 may change layer with the same total.

**3.2.** `H-PALETTE` **FIXED.** Realize [W-REPOSITORY-SHADE](../../02-What/07-Dashboard-claims/04-Leaders-and-residual-membership.md#4-stable-appearance) and [W-PALETTE-INPUT](../../02-What/07-Dashboard-claims/04-Leaders-and-residual-membership.md#4-stable-appearance). Validate [H-PORTFOLIO-EDITION](../07-Archive-queries/02-Repository-selection-and-overlapping-groups.md#2-intersect-the-declared-axes) including order, unique sector and project keys and each color as a hash followed by six hexadecimal RGB digits. Bind each configured ID's assigned integer percentage from zero through 100 excluding Booleans. Use shade zero for absent entries and retain unassigned status. The reference assignment starts the largest by tracked bytes within a sector at zero, increasing white for smaller repositories **at assignment**. Do not recalculate with later sizes.

For portfolio layers linearly interpolate each encoded RGB channel between the sector base and white by that percentage, rounding to nearest integer with ties to even. Use the configured residual color separately. Bind the legend to unambiguous series labels and permitted identities. Check each project symbol is one printable non-whitespace Unicode scalar, unique and visibly distinct in the chosen rendering. Require a common project symbol color. Hold the affected display on failure. Never depend on color alone.

**Check.** A zero shade preserves the base and 100 yields white. Two equal shades need distinct labels. Reject fractional 0.5, a base plus variation selector, and two different symbols rendered as the same placeholder. Full grapheme handling could expand symbol choices only with a new segmentation and rendering rule.
