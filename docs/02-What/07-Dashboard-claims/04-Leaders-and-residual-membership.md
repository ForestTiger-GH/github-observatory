# Fixed portfolio leaders and residual membership

An earlier month's largest contributor can appear entirely in Other repositories. The names answer which eligible repositories lead at the ranking date and how those same IDs contributed earlier. The residual amount still belongs to the total.

This candidate inherits the naming limit, exclusions and shade convention. The tie, zero and incomplete cases are FIXED for the candidate.

1. Establish eligibility for a named layer.
2. Select one ranking date per measure.
3. Reconcile every checkpoint.
4. Distinguish identity from presentation.

## 1. Eligible names

**1.1.** `W-LEADER-EXCLUSIONS` **Inherited.** For the [three portfolio totals](03-Portfolio-totals-and-stock-substitution.md) exclude a repository from naming when its repository name or display label begins with any configured remainder prefix, without regard to case. Prefixes are literal. The reference profile uses `mandat` and `madaraii-pilot`. These exclusions leave totals, sector amounts and repository rows intact.

**Check.** A display alias beginning with MANDAT excludes an ID even if its repository name does not match. Adding a letter before the prefix can change its eligibility. An interior substring alone does not match. No exclusion here can narrow discovery.

**1.2.** `W-RANK-LABEL` **Proposed.** Take the current short repository name from the bound description and the owner's display label if assigned, otherwise the short name. Use Unicode 15.0 default case folding for prefix comparison, without pattern expansion. Where the required name is unknown, withhold that ID from naming and state the eligibility limitation. An unresolved identity or unauthorized breakdown requires a [separate release decision](../01-Observatory-boundary/03-Release-authority-and-disclosure.md). A shortened or duplicate label must still resolve unambiguously to its subject within the permitted edition.

**Check.** An alias without a prefix cannot prove eligibility if the repository name is missing. Keeping the amount in the residual avoids a false named assignment. Reassess the selection on recovered names. If a number can reveal restricted membership even in the residual, omit the unsafe disclosure.

## 2. Latest complete checkpoint

**2.1.** `W-LEADER-DATE` **Inherited.** Select the last complete checkpoint independently for each metric. Keep up to eight eligible leaders at that checkpoint and fix them across complete dates for that metric. Identify the ranking date and its source. In the absence of a complete checkpoint show no ranking.

**Check.** A complete November followed by a December subtotal still uses November for that measure. The other panels can have December rankings. Substituting December's largest known amounts would rank a different population with incomplete evidence.

**2.2.** `W-LEADER-ORDER` **Proposed.** After exclusions retain strictly positive contributions in decreasing order of the exact integer quantity and then increasing numeric ID. Identify positive ties spanning the cutoff and the deterministic selection among equals. Name no leader at a complete all-zero checkpoint. Use the same order wherever the named series are identified. A rank does not confer any privilege on its subject.

**Check.** With nine eligible equal positive contributions from IDs 2 through 10, select 2 through 9. An alphabetical ordering of decimal spellings could wrongly promote 10. Admitting every tied contribution would change the eight-place limit. A tie note can preserve equality within that limit.

## 3. Residual and structural zeros

**3.1.** `W-REMAINDER` **Proposed.** On each complete checkpoint attribute every contribution outside the fixed named set to Other repositories exactly once. Include forced exclusions and positive contributors below the cutoff. Show the residual series if positive on any complete checkpoint. The full sum of named and residual amounts must equal each exact total before rounding. On a partial checkpoint or gap publish no complete decomposition.

**Check.** The ninth ID can supply 100 alone at an earlier date. Its 100 belongs to the residual there. Excluding one selected leader by a prefix can move the ninth ID into all named stacks without changing any total. Selecting anew each month would answer who led then and would lose stable historical membership.

**3.2.** `W-STRUCTURAL-ZERO` **Proposed.** A named ID outside an earlier complete checkpoint's applicable population contributes zero to stacking geometry. Expose outside-domain status for that position. A missing required amount instead prevents a complete checkpoint. Distinguish both from a measured zero or a [supported omitted zero](../04-Evidence-preservation/03-Sparse-amounts-and-empty-channels.md).

**Check.** An ID created in February can lead a February stock and contribute a structural zero to a complete January stock. An ID already eligible in January with unknown bytes cannot be treated the same way. An explicit outside-domain position permits a fixed-width series without inventing evidence.

## 4. Stable appearance

**4.1.** `W-REPOSITORY-SHADE` **Inherited.** Bind the owner-assigned integer shade percentage to stable ID in the reading edition. The palette convention starts with the largest by tracked bytes in a sector at zero, with higher percentages for smaller repositories at assignment. In portfolio layers mix that proportion of white into the primary sector's base color. Use the configured residual color for Other repositories. Keep the assigned shade across dates. The legend associates each named series with its repository.

**Check.** A repository with shade zero uses its sector base. A later change of size alone must not alter its shade. The intended size ordering when the palette is assigned cannot establish the latest size rank.

**4.2.** `W-PALETTE-INPUT` **Proposed.** Enforce [the sector order](../06-Reader-results/04-Portfolio-and-material-mappings.md#1-portfolio-assignments), colors written as `#` and six hexadecimal RGB digits, unique sector and project keys, and integer shades from zero through 100. Validate [the project legend](05-Repository-volume-and-row-intensity.md#1-row-membership) in each edition. Count one symbol as one printable, non-whitespace Unicode scalar that is visible in the selected rendering. Reject missing or indistinguishable glyphs. A variation selector combined with a base counts as two scalars. A full grapheme policy would allow more scripts at the cost of a new segmentation and rendering contract. Revisit for a required symbol outside this repertoire. Use the base shade zero for a repository absent from the mapping. Preserve its unassigned status. Keep the whole display on one mapping edition. Reject invalid or ambiguous assignments. Require explicit labels or an equivalent non-color identification even with a valid palette.

**Check.** Two IDs can have identical shades. A fractional shade of 0.5 or two different scalars both drawn as the same placeholder prevent the affected display. Recomputing a shade from current bytes would make a quieter earlier month look different solely because later activity changed. Permit such a change only through an identified palette revision.
