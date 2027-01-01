# Material operations and implementation language stock

The material chart counts repeated changes over a month. The language chart counts tracked implementation files on one date. A large contribution to one can be absent from the other. The classifications answer different questions even when their labels coincide.

The candidate inherits the material-roles and implementation-languages views. Their grouping, coverage and ordering below are FIXED for the candidate.

1. Place an operation in a monthly stack.
2. Count the support of a role vector.
3. Rank language labels and account for the remainder.
4. Check the independent total and limits of the ranking.

## 1. Monthly operations

**1.1.** `W-MATERIAL-PANEL` **Inherited.** For material-roles use calendar months from January 2026 through R. Count [ordinary file change occurrences](../03-Measured-quantities/07-File-operations-and-endpoint-counts.md#2-occurrence-and-attribution) by the primary measured role. Never add first-parent merge operations here. Apply the same nominal calendar and clipping as the monthly sector panels.

**Check.** Two ordinary modifications of one path on one date contribute two operations. The path-day count can remain one. A corresponding later merge changes neither ordinary quantity.

**1.2.** `W-MATERIAL-STACK` **Proposed.** Use the following disjoint groups in display order. Preserve the underlying assigned roles and keep unresolved measurement separate from assigned unknown. Apply the [stack status conventions](02-Sector-activity-and-stack-coverage.md#3-reading-a-stack) in this group order. An unsupported new role vocabulary requires review before grouping.

| Group | Included assigned roles |
| --- | --- |
| Implementation | implementation |
| Docs & research | documentation, research, knowledge, specification |
| Data | data, collected_data |
| Engineering support | automation, build, configuration, tests |
| Assets | assets |
| Other | other and any remaining admitted role in the bound vocabulary |
| Unknown | unknown |

**Check.** One documentation change, one test, one collected export and one operation with measured unknown role give one in each of four stacks. A fifth operation lacking a supported role breakdown cannot be assigned to Unknown by subtraction. A general query by role_group would preserve more labels but would not produce this grouping.

## 2. Coverage of the breakdown

**2.1.** `W-ROLE-SUPPORT` **Proposed.** Use the [Full domain](01-Reporting-portfolio-and-display-periods.md#3-which-dates-count). Count one expected unit for each ID-day with at least one applicable role slice. Require complete evidence and an amount for every applicable slice for that unit to be complete. Count it as supplying if any such amount exists. Preserve the support of each group as well as that of the joint vector. Sum each known contribution once. Compare to the unfiltered operation total where available. A complete independent total cannot assign a missing contribution.

**Check.** An exact ten operations with eight assigned to known roles and two measured as unknown can yield complete support. Eight known and two unlocated instead give an incomplete breakdown even if total ten is exact. One incomplete slice among fourteen can prevent the entire ID-day from being complete. Summing slice counts would obscure that fact.

## 3. Implementation languages

**3.1.** `W-LANGUAGE-PANEL` **Inherited.** For implementation-languages use confirmed observed files_present at R across the reporting IDs. Select the assigned implementation role, then the [reading edition's language map](../06-Reader-results/04-Portfolio-and-material-mappings.md#3-material-reading-profile). Count tracked paths. Require the observed source even where another panel can use reconstructed trees.

**Check.** Four Python implementation files and two Python test files supply four here, six for a file count across both roles. Neither count measures the provider's language bytes, hours or engineering proficiency.

**3.2.** `W-LANGUAGE-ORDER` **Proposed.** Rank positive named amounts including qualified subtotals by decreasing file count and then ascending label in Unicode code point order. Keep the first ten. Pool any further positive named amounts as Other languages with complete status only when all included entries are complete. Show positive Unknown and No language mapping separately afterward, in that order. Unknown includes an unknown assignment or missing map key. No language mapping corresponds to the explicit none. Neither competes for named positions. Preserve tied amounts, omitted statuses and the scope of any ranking limitation.

**Check.** Eleven named languages at one file each give ten names and one in Other languages. Two files assigned none and three unknown appear separately. A gap on a twelfth named language could change the ordering. An enlarged list could reduce truncation but would still need an explicit distinction between missing support and a measured zero.

## 4. Independent total

**4.1.** `W-LANGUAGE-SUPPORT` **Proposed.** Compute the all-implementation result directly under its own coverage. Retain every mapped class's qualification even if no bar is drawn. Mark positive partial amounts as subtotals. Preserve a partial zero or no amount in the accessible reading. A ranking based on incomplete evidence describes supplied amounts only. Reconcile a complete partition against its total, withholding an inconsistent claim. An independently supported total can exceed the sum of an incomplete breakdown.

**Check.** Ten complete positive categories and a single missing category can show the same bars as ten positives and one confirmed zero. Only the second example establishes that the last category contributes nothing. Even agreement of the visible sum with a partial subtotal cannot certify the full selection.
