# Statistical reductions and the support for an answer

Two of three repositories can supply zero views. The observed subtotal is zero and the total is unknown. A different question about measured lines can have amounts from every repository while still lacking an exact total.

The candidate inherits the measure-specific operations. The qualification of mixed populations, returned values and refusals is FIXED for the candidate.

1. Choose an admissible operation.
2. Establish the contribution of one scope.
3. Read the amount with both coverage counts.
4. Distinguish a subtotal, last-known value and refusal.

## 1. Operation and type

**1.1.** `W-STATISTICAL-OPERATION` **Inherited.** Use the [measure definitions](../03-Measured-quantities/01-Measurement-keys-and-reductions.md) and their exact units. A scope is one selected ID and reporting date, with a channel when applicable. [Interval state selection](02-State-selection-and-freshness.md#3-one-selection-per-repository) yields one reporting choice per ID for the requested family. Combine homogeneous additive amounts across disjoint scopes only. Support the following operations.

| Measure | Operation |
| --- | --- |
| repository_present | Select the recorded Boolean per ID-day. Count positives as ID-days. A distinct member count instead requires set union. |
| commits | Select one channel or combine the two disjoint channels. Keep a separate support record for each. |
| Other event quantities with no channel | Add like amounts across disjoint scopes under the same definition. Retain the distinct meanings of older event measures. |
| Channel material quantities | Require one of non_merge and merge_first_parent. Add occurrences or corresponding side amounts only within that channel. |
| unique_changed_paths | Require one channel. Use the single count on one explicit ID-day. Require the path_days operator to combine scopes. |
| Numeric stocks | Select state first. Add comparable quantities across disjoint IDs or disjoint members of one vector. |
| github_pushed_at | Select the instant only. Preserve its type. |
| unique_views and unique_clones | One explicit ID and day for the named family. No arithmetic reduction. |
| Rolling counts, unique counts and ranks | Select one item on one explicit ID and day or read the list. No arithmetic reduction. |

**Check.** The same path on two dates contributes two path-days and can refer to one path. Adding integration operations to ordinary operations cannot answer a request for original edits. A sum of two daily unique counts cannot establish a two-day distinct audience.

**1.2.** `W-OPERATION-ERROR` **Proposed.** Require the intended operator to be valid before examining matches. Without an explicit reducer take the permitted single value or the compatible sum for additive counts, identity counts and selected extensive amounts. An explicit `sum` is confined to those sums. An explicit `path_days` is confined to the distinct path measure. Reject an unknown operation, invalid or extraneous channel, required explicit ID missing or more than one distinct explicit ID for a single-subject operation. Validate a selection before [interpreting an empty set](01-Repository-profiles-and-selection.md#3-filters-incomplete-discovery-and-empty-sets).

**Check.** Two requested IDs reduced by sector to one still cannot request a daily unique count as a single-ID observation. Two occurrences of the same stable ID identify one subject. Choosing an implicit channel or inferring the operation after filtering would let a changed membership silently change the question.

**1.3.** `W-ITEM-READ` **Proposed.** Preserve the admitted selection, family, exact label, list status, window bounds where known, acquisition, rank availability and quantities under [list coverage](../03-Measured-quantities/04-Popular-paths-and-referrer-lists.md#3-what-an-item-lookup-can-prove). Present ranked items in ascending rank and unranked items afterward in Unicode code point order of the retained label. Supply no substitute rank. Require permission for the actual delivery. Distinguish missing item, missing rank, held disclosure and measured item zero. No arbitrary path or referrer may be used to probe withheld content.

**Check.** Two unranked labels A and B appear in that presentation order even if B has more views. Neither gets rank one. Ordering by amount might help a separate derived ranking but would suggest a source order absent from the evidence.

## 2. Scope evidence

**2.1.** `W-QUERY-GRAIN` **Inherited.** Choose the measurement, eligibility, required [Git verification](02-State-selection-and-freshness.md#4-freshness-of-git-events) and [coverage at the requested grain](../04-Evidence-preservation/02-Coverage-and-partial-amounts.md#2-scope-ownership) before combining amounts. Use a valid independent scalar for its unfiltered question and detail for a restricted one. Resolve a complete joint tuple by its specific support where present. Retain relevant limitations on a wider selection. Read omitted zeros only under their [defined conditions](../04-Evidence-preservation/03-Sparse-amounts-and-empty-channels.md).

**Check.** A complete total of 100 and partial detail of 60 support the unfiltered 100. A complete tuple inside the 60 can support its own 15. A role containing that tuple cannot derive an exact 15 merely because no other matching detail survived. The remaining 40 cannot be allocated by assumption.

**2.2.** `W-SCOPE-RESULT` **Proposed.** Carry one interpretable record per expected scope or a compact equivalent with exact expansion. Include ID, date, channel, value if supplied, unit, status, applicable reason, measured and expected control counts in their own units when available, source and acquisition basis. Include any verification, state selection, carry and classification qualification. Distinguish unsupported evidence from a valid unmeasured scope. Keep independent disputes visible. Do not silently drop a scope without a number.

**Check.** Two applicable scopes each have 1 of 2 endpoints measured. The first has a measured zero lines and the second 900 lines. Keep two contributions and subtotal 900, with two of four endpoints measured. The share of measured lines remains unknown. A combined amount without support would suffice only for a separately established complete population.

## 3. Outer and inner coverage

**3.1.** `W-QUERY-COUNTS` **Inherited.** Report measured_scopes as the number of applicable scopes supplying a usable value, including an evidenced zero, partial amount or permitted carry. Report expected_scopes as the number of applicable selected scopes, with an unknown count for an unestablished population. Preserve exclusions as such. Keep inner coverage in its own units. A quality test on an amount cannot be replaced by equality of the two outer counts.

**Check.** Two repositories with one complete zero and one unmeasured eligible pair give 1 of 2. If the second supplies a genuine partial amount for a different additive metric and both supply that metric, its measured count can be 2 of 2 while the sum remains partial. An inapplicable scope contributes neither an amount nor a required unit.

**3.2.** `W-RESULT-FIELDS` **Proposed.** Return status with either the exact value, the known subtotal or neither. Preserve a permitted nonadditive single reading in its native type in place of a sum. Use exact only for the complete result of the requested operation. For a qualified value use subtotal, with explicit qualification even when it carries a single prior instant or list position. No arithmetic meaning attaches to those types. Keep scope evidence and the grounds for exclusions alongside the result.

**Check.** A carried push instant belongs to a qualified reading. It is not the time of a new push. No accepted record on the date and no eligible earlier reading leave both fields absent. A single amount field with a separate status could be equivalent if a caller could never mistake qualified results for exact ones.

**3.3.** `W-TRAFFIC-DOMAIN` **Proposed.** For a selected ID and day, exclude a daily views or clones scope only on admitted evidence of inapplicability for that ID, date and family. Require its explicit not_applicable control. A later creation date can [excuse the request](../03-Measured-quantities/03-Daily-traffic-and-late-views.md#1-one-daily-observation). It does not remove a selected ID when reading this series. Without the family control retain an unmeasured scope. Keep a request exemption, a measured zero and an exclusion distinct. Apply the same rule to the two unique measures.

**Check.** A complete 1 January scan includes 11 with zero views and 12 created on 2 January without a views control. The total is a partial zero with one of two supplying. An explicit valid exclusion for 12 would give an exact zero with one of one. Reconstructing exclusions from the latest catalog could make the same observations look complete after a descriptive edit. Use that approach only for a separately defined population with a fixed creation record.

## 4. Outcome of a valid request

**4.1.** `W-AGGREGATE-STATUS` **Proposed.** Resolve selection errors and evidence conflicts separately. For valid inputs apply the following conditions in order. A value here is one that can contribute to the chosen operation.

| Condition | Status and amount |
| --- | --- |
| Known empty selection | Apply W-EMPTY-SELECTION |
| Known nonempty selection with all scopes proved inapplicable | not_applicable, no amount |
| Known applicable population with a complete value for every member | complete with exact result |
| Known applicable population with every member supplying a carried complete value | last_known with the qualified result |
| At least one value otherwise | partial with the known result, including zero where evidenced |
| No value, known applicable population with a single common status among partial, unavailable or not_observed | That status, no amount |
| Remaining cases without values, including unknown population | not_observed, no amount |

An incomplete denominator cannot produce an exact result for the whole population. A prior value mixed with current values leaves a partial reading with date-specific support. A withheld or stale value contributes nothing. A missing measurement contributes no implicit zero.

**Check.** One current 8 and one carried 2 give a qualified 10 and partial status. Two carried complete readings give last_known. One applicable partial scope with no number and one unavailable scope give no subtotal. Always returning zero for an empty list of supplied values would conflate these cases with an empty population. The latter requires an independent proof of membership.

**4.2.** `W-RESULT-REFUSAL` **Proposed.** Refuse invalid requests and withhold affected results on inconsistent evidence, unresolved identity, incompatible units or missing release authority. State the affected boundary to the extent permitted. Preserve unrelated answers. Provide a limited subtotal only for an explicitly coherent question over admitted evidence. A caller requesting an exact result receives no exact value on any qualification failure. Never convert a refusal into not_applicable merely to reduce a denominator.

**Check.** A channel basis conflicting with the census blocks use of that flow. A daily view on the same row date can remain valid. Withholding the entire profile would be justified if the failure instead concerned its repository identity or release permission.
