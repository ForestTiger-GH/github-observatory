# Which quantities can be combined?

The candidate reader fixes the operator before filtering repositories. It then verifies support at the grain of the requested quantity. A missing item in a ranked selection can never be recovered by subtracting other items.

1. Choose a valid operation.
2. Select the controlled amount.
3. Return a permitted selection or item.

## 1. Fix the operation

**1.1.** `H-OPERATOR` **FIXED.** Realize [W-REDUCTION](../../02-What/03-Measured-quantities/01-Measurement-keys-and-reductions.md#1-how-to-read-a-name), [W-STATISTICAL-OPERATION](../../02-What/06-Reader-results/03-Statistical-reduction-and-coverage.md#1-operation-and-type) and [W-OPERATION-ERROR](../../02-What/06-Reader-results/03-Statistical-reduction-and-coverage.md#1-operation-and-type). Start with [H-READ-RANGE](01-Offline-inputs-and-information-cutoffs.md#2-establish-the-dates) and the distinct requested IDs before group filtering. Apply [H-QUERY-PREDICATE](03-Material-predicates-and-unresolved-contributions.md#2-reject-a-question-that-cannot-be-asked) and [H-STATE-QUESTION](04-State-selection-and-history-thresholds.md#1-bind-the-available-histories) where applicable. A singleton below requires exactly one explicit distinct ID and one reporting date before filtering. Require no operator for selecting a single unreduced value. Default to the permitted sum for summable quantities. An explicit sum is valid only for those sums. Reject all unsupported options.

| Measure | Decision |
| --- | --- |
| repository_present | Read the recorded Boolean in each scope. Sum positives as ID-days. For distinct IDs use a separate set union of proved positives. |
| commits | Use non_merge or merge_first_parent, or both when omitted. Count each channel separately before adding. |
| Channel material | Require exactly one of those channels. Add like operations or corresponding directional quantities within it. |
| unique_changed_paths | Require one channel. Use the single count on a singleton. For aggregation require the explicit path_days operator, confined to this metric. |
| Other additive events | Sum disjoint amounts in the same unit and definition. Keep each legacy event metric separate. |
| Extensive stocks | Select state first. Sum comparable amounts once per ID or over disjoint selected members of one vector. |
| github_pushed_at | Select the instant on a singleton. Preserve its time basis. |
| unique_views and unique_clones | Select the one family's count on a singleton. |
| Rolling item metrics | Select a single literal on a singleton without reduction. Read the entire list separately. |

Reject channels on all measures without one. A filtered set of size one cannot cure a missing singleton binding. No use of a control or marker as an amount. Retain the requested unit when combining. Reopen for a new operation only with defined support and behavior on an empty set.

**Check.** The same path changed twice on Monday and once Tuesday gives three occurrences but two path-days in one channel. Summing daily counts cannot establish a two-day distinct set. Two requested IDs reduced by sector to one still cannot ask for unique views. Repeating the same ID twice in the input is harmless.

## 2. Bind one contribution

**2.1.** `H-READ-GRAIN` **FIXED.** Realize [W-QUERY-GRAIN](../../02-What/06-Reader-results/03-Statistical-reduction-and-coverage.md#2-scope-evidence) for each [H-OPERATOR](05-Statistical-operations-and-item-lookups.md#1-fix-the-operation) selection. For a state take [H-POINT-SELECTION](04-State-selection-and-history-thresholds.md#2-choose-before-filtering) or [H-INTERVAL-SELECTION](04-State-selection-and-history-thresholds.md#2-choose-before-filtering) before choosing fields. For canonical events and flow apply [H-READ-VERIFICATION](04-State-selection-and-history-thresholds.md#3-establish-applicable-verification). Require [H-FACT-JOIN](../04-Evidence-reconciliation/04-Control-selection-and-subtotals.md#2-locate-support-before-inheriting-anything) for the actual descriptor and acquisition. Recover admitted omissions under [H-SCALAR-RESTORE](../04-Evidence-reconciliation/05-Sparse-values-and-empty-channels.md#2-recover-a-scalar), [H-VECTOR-RESTORE](../04-Evidence-reconciliation/05-Sparse-values-and-empty-channels.md#3-resolve-a-vector-at-its-own-grain) and [H-EMPTY-FLOW](../04-Evidence-reconciliation/05-Sparse-values-and-empty-channels.md#4-expand-an-empty-channel) only at their supported grains. For provider bytes use the selected map and its literal item when restricted. A partial map cannot close its missing entries.

Apply [H-SCALAR-CHOICE](../04-Evidence-reconciliation/04-Control-selection-and-subtotals.md#3-reconcile-additive-contributions) to a material amount. On restriction require compatible detail, preserve all applicable limitations and apply [H-RESOLUTION-BOUND](03-Material-predicates-and-unresolved-contributions.md#3-establish-what-remains-possible). Use the joint exception for an exact triple with any redundant labels removed. For a wider question include the common limitation unless independent evidence rules out every additional match. Count a supported zero as a contribution only after the selected classification test. A zero inferred for the assigned query alone supplies nothing to an unresolved selection. A missing amount supplies none. Never add an unfiltered scalar to its own detail.

**Check.** Overall 100 and compatible partial detail of 60 support the scalar reading 100. Complete py, implementation, text detail of 15 stays 15 with the redundant language Python. Implementation alone may still be partial. Dropping common controls would make even a missing split appear exhaustive.

## 3. Read the rolling source

**3.1.** `H-READ-LIST` **FIXED.** Realize [W-ITEM-READ](../../02-What/06-Reader-results/03-Statistical-reduction-and-coverage.md#1-operation-and-type), [W-PYTHON-READ](../../02-What/06-Reader-results/01-Repository-profiles-and-selection.md#1-one-profile-several-observations) and [W-LIST-POSITION](../../02-What/03-Measured-quantities/04-Popular-paths-and-referrer-lists.md#3-what-an-item-lookup-can-prove) for an authorized selection. Check [H-RECIPIENT-TEST](../01-Run-control/02-Authority-and-workspace-isolation.md#4-exposure-after-combination) before exposing matches, nonmatches, labels or diagnostics. On refusal supply no probing channel. Bind the admitted ID, date, path or referrer family, clock, time basis, actual window where established and control under [H-LIST-EVIDENCE](../02-Source-acquisition/05-Rolling-lists-and-navigation-eligibility.md#4-pass-the-status-through-to-the-reader). Reject a duplicate label, invalid or repeated rank or unmatched dependent item.

For `read_items(root, metric, day, repository_id)` select the requested rolling measure. Return status and items with the original labels and measured quantities, preserving missing rank evidence separately. Order measured positions first by ascending rank, then unranked entries by original Unicode code points. For a filtered query use the exact retained label. An absent item or missing position yields no amount for it. Expose absence of a retained position separately from absence of a label. A measured item in a partial list remains qualified. Preserve an empty complete selection as such.

**Check.** One measured item at rank three followed by unranked A and B gives that display order even when B has more views. Neither gets a synthetic rank. A zero pair on A can supply zero while a missing C supplies no amount. Sorting by views would answer a separate analytical question.
