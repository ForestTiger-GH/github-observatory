# When does a subtotal become exact?

A complete count of contributing repositories can hide an incomplete measurement within each one. The candidate reader preserves both levels through the Python result.

1. Establish the contribution and its eligibility.
2. Count applicable and measured scopes.
3. Return a result or limit the claim.

## 1. Construct the support

**1.1.** `H-SCOPE-ANSWER` **FIXED.** Realize [W-SCOPE-RESULT](../../02-What/06-Reader-results/03-Statistical-reduction-and-coverage.md#2-scope-evidence) for [H-PORTFOLIO-FILTER](02-Repository-selection-and-overlapping-groups.md#2-intersect-the-declared-axes). Create one record per expected ID, reporting date and applicable channel, or one per ID for interval state. Bind the measurement, unit, source, applicable selection, value if supplied by [H-READ-GRAIN](05-Statistical-operations-and-item-lookups.md#2-bind-one-contribution) or [H-READ-LIST](05-Statistical-operations-and-item-lookups.md#3-read-the-rolling-source), status and reason. Retain the acquisition, its basis, applicable verification, measured and expected control counts in their own units, state support and carry, assignment and unresolved restrictions. Retain limitations even on a record without a value. Include excluded subjects and unresolved population indications separately. A compact representation must expand to the same obligations and answers.

**Check.** Two scopes each measure one of two endpoints. Their contributions are zero and 900 lines. Keep two measured scopes, two measured endpoints of four and a subtotal of 900. Neither the scope count nor the endpoint fraction establishes a measured fraction of lines. Storing only total and status would defeat that check.

**1.2.** `H-DAILY-ELIGIBILITY` **FIXED.** Realize [W-TRAFFIC-DOMAIN](../../02-What/06-Reader-results/03-Statistical-reduction-and-coverage.md#3-outer-and-inner-coverage) before counting a selected daily views, clones or corresponding unique scope. Require its own admitted ID-day and family not_applicable control for exclusion. Otherwise retain it as owed. Recover its supported daily pair under [H-SCALAR-RESTORE](../04-Evidence-reconciliation/05-Sparse-values-and-empty-channels.md#2-recover-a-scalar). A missing control and no observation leave the scope unmeasured. An amount contradicting its control is a defect. Do not infer exclusion from creation, latest visibility, an omitted acquisition or another family's control.

**Check.** ID 11 supplies a complete zero, ID 12 created tomorrow has no views control. Return a partial zero over one of two. Give 12 a valid explicit exclusion and obtain exact zero over one of one. A creation-based filter could support a different question but would change this answer after a catalog edit.

## 2. Count without substituting units

**2.1.** `H-QUERY-COUNTS` **FIXED.** Realize [W-QUERY-COUNTS](../../02-What/06-Reader-results/03-Statistical-reduction-and-coverage.md#3-outer-and-inner-coverage) using [H-SCOPE-ANSWER](06-Coverage-counts-and-qualified-results.md#1-construct-the-support) and [H-DAILY-ELIGIBILITY](06-Coverage-counts-and-qualified-results.md#1-construct-the-support). Count applicable scopes once in expected_scopes, including missing measurements. Use an unknown denominator for unestablished population and preserve the known members. Count in measured_scopes every applicable scope with a usable contribution, including zero, a partial amount and a permitted carry. Exclude provisional choices, rejected checks, withheld amounts and absences. A known limitation with no number can still determine status. Keep all inner counts out of this arithmetic.

**Check.** In two channels for two subjects over three dates there are twelve expected commit scopes on fixed IDs. One rejected zero leaves eleven measured if all others qualify. Counting just positive rows would lose other confirmed zero scopes. Counting every row would include the rejected one.

## 3. Return the decision

**3.1.** `H-ANSWER-BOUNDARY` **FIXED.** Guard [W-RESULT-REFUSAL](../../02-What/06-Reader-results/03-Statistical-reduction-and-coverage.md#4-outcome-of-a-valid-request) on input and again before return. Separate an invalid request from disputed evidence and from a valid missing value. Reject the first before interpreting selection. Hold the affected use on an inconsistent control, unresolvable identity, incompatible unit or missing authorization. Apply [H-RECIPIENT-TEST](../01-Run-control/02-Authority-and-workspace-isolation.md#4-exposure-after-combination) to any new delivery. Report the reason only as allowed. Localize the defect by shared evidence. Preserve independent answers. A subtotal over a narrower coherent selection requires an explicit scope. To retry, correct the request or establish an authorized coherent edition and recompute from the affected input.

**Check.** A flow basis conflicting with the census blocks that flow, including a proposed zero. A views answer may survive. A shared ID conflict can defeat both. Dropping every disputed subject would silently change the denominator.

**3.2.** `H-QUERY-RESULT` **FIXED.** Realize [W-RESULT-FIELDS](../../02-What/06-Reader-results/03-Statistical-reduction-and-coverage.md#3-outer-and-inner-coverage), [W-AGGREGATE-STATUS](../../02-What/06-Reader-results/03-Statistical-reduction-and-coverage.md#4-outcome-of-a-valid-request) and [W-PYTHON-READ](../../02-What/06-Reader-results/01-Repository-profiles-and-selection.md#1-one-profile-several-observations) after [H-ANSWER-BOUNDARY](06-Coverage-counts-and-qualified-results.md#3-return-the-decision). Return status, exact, subtotal, measured_scopes, expected_scopes and scopes with the [H-QUERY-COUNTS](06-Coverage-counts-and-qualified-results.md#2-count-without-substituting-units) evidence. Apply the first matching row. For a summable quantity add compatible supplied amounts once. For a single selection preserve its native type, even an instant or rank.

| Evidence | Status | Value field |
| --- | --- | --- |
| Known empty selection | Apply [H-EMPTY-SET](02-Repository-selection-and-overlapping-groups.md#3-decide-what-selection-proves) | Only its permitted empty sums can be exact |
| Known nonempty, every scope proved inapplicable | not_applicable | Neither |
| Known applicable population, every scope supplies a complete current value for the requested selection | complete | exact |
| Known applicable population, all supply carried complete values | last_known | subtotal |
| Any remaining case with a usable contribution | partial | subtotal |
| Known applicable population, no contributions and one common partial, unavailable or not_observed status | That common status | Neither |
| Other cases, including unknown population without a contribution | not_observed | Neither |

Leave the unused field absent in meaning, represented by None in Python. Never substitute subtotal under an exact-only request. Retain independent qualifications including scope selection failures and provisional observations outside both fields. The split costs an additional value field but prevents interpreting a qualified zero as a complete observation.

**Check.** Eight current and two carried give partial ten. Both carried complete give last_known ten. A partial scope with no number next to an unavailable scope yields not_observed with both reasons. A partial zero and an exact zero give a partial zero even at two measured of two.
