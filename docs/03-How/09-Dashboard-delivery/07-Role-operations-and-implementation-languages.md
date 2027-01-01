# Which files and operations do these categories describe?

One candidate view counts ordinary changes during a month. The other counts tracked paths on a single date. Each breakdown must preserve its own missing amounts even when an independent total is complete.

1. Group operations by measured role.
2. Check joint coverage.
3. Rank implementation languages and retain the tail.

## 1. Assign each operation once

**1.1.** `H-ROLE-STACK` **FIXED.** Realize [W-MATERIAL-PANEL](../../02-What/07-Dashboard-claims/07-Material-operations-and-implementation-languages.md#1-monthly-operations) and [W-MATERIAL-STACK](../../02-What/07-Dashboard-claims/07-Material-operations-and-implementation-languages.md#1-monthly-operations) for material-roles. Use monthly periods under [H-REPORT-CALENDAR](01-Report-date-and-eligible-history.md#2-establish-period-boundaries) and Full under [H-REPORT-DOMAIN](01-Report-date-and-eligible-history.md#3-bind-the-domain). For each ID-day request non_merge file_change_occurrences by assigned primary role under [H-READ-GRAIN](../07-Archive-queries/05-Statistical-operations-and-item-lookups.md#2-bind-one-contribution). Use the actual measured role including unknown. Exclude first-parent merge work. Require a disjoint and complete assignment of the bound vocabulary in this order.

| Group | Included assigned roles |
| --- | --- |
| Implementation | implementation |
| Docs & research | documentation, research, knowledge, specification |
| Data | data, collected_data |
| Engineering support | automation, build, configuration, tests |
| Assets | assets |
| Other | other and any remaining admitted role in the bound vocabulary |
| Unknown | unknown |

Apply Other after reserving every explicitly assigned role, including unknown. With a new vocabulary verify or revise this grouping before use. A missing measurement belongs to no group. Use [H-STACK-MARKS](02-Point-support-and-sector-stacks.md#3-encode-the-amount) in the order above. Retain the evidence by individual role. A general query grouping data roles alone would lose the required grouping of documentation and engineering support.

**Check.** Two ordinary modifications of one path give two operations even on one day. A test and a collected export belong to different stacks. An independently counted operation with no role evidence cannot increase Unknown.

## 2. Verify the unit behind the stack

**2.1.** `H-ROLE-SUPPORT` **FIXED.** Realize [W-ROLE-SUPPORT](../../02-What/07-Dashboard-claims/07-Material-operations-and-implementation-languages.md#2-coverage-of-the-breakdown) for [H-ROLE-STACK](07-Role-operations-and-implementation-languages.md#1-assign-each-operation-once). Within each ID-day inspect every role separately. Exclude only proved inapplicable slices. Count one expected unit if any remain. Count a supplier when at least one applicable amount is known including zero. Count a complete unit only if every applicable role supplies a complete amount. Repeat for each group on its own slices. Sum supplied operations once and keep group and joint support independently under [H-PANEL-POINT](02-Point-support-and-sector-stacks.md#1-count-the-contributing-units).

Compare with the unfiltered operation total for that unit where available. Reject disagreement of complete claims or a known subset larger than its complete total. Preserve a valid independent total even with incomplete detail. Do not infer the role of any difference.

**Check.** Eight known and two measured as unknown can give a complete ten. Eight known with two unlocated cannot. Thirteen complete slices and one missing required amount still make the joint unit incomplete. Adding fourteen status counts would obscure that distinction.

## 3. Count observed implementation paths

**3.1.** `H-LANGUAGE-BASE` **FIXED.** Realize [W-LANGUAGE-PANEL](../../02-What/07-Dashboard-claims/07-Material-operations-and-implementation-languages.md#3-implementation-languages) and [W-LANGUAGE-SUPPORT](../../02-What/07-Dashboard-claims/07-Material-operations-and-implementation-languages.md#4-independent-total) for implementation-languages on [H-REPORT-ROSTER](01-Report-date-and-eligible-history.md#1-freeze-the-report-selection). Select the confirmed observed tree at R under [H-POINT-SELECTION](../07-Archive-queries/04-State-selection-and-history-thresholds.md#2-choose-before-filtering) for each reporting ID. Read files_present for assigned implementation directly. Then request the intersection with each distinct language under [H-READ-LABELS](../07-Archive-queries/03-Material-predicates-and-unresolved-contributions.md#1-translate-recorded-coordinates), including unknown for missing assignments and none for explicit absence. Use assigned coverage under [H-QUERY-PREDICATE](../07-Archive-queries/03-Material-predicates-and-unresolved-contributions.md#2-reject-a-question-that-cannot-be-asked). Keep every class's evidence through [H-PANEL-POINT](02-Point-support-and-sector-stacks.md#1-count-the-contributing-units), including a partial zero or a gap. Do not substitute a reconstructed tree, provider map, latest prior state or another role.

Reconcile each complete language partition with its supported total before combining. Reject a conflicting exhaustive claim. An independent total can exceed the known components of an incomplete partition. Report its own status. Withheld or absent evidence cannot turn the sum of bars into an exact grand total.

**Check.** Four Python implementation paths and two Python test paths supply four for this view. A complete zero for another language and an unknown count can look alike when neither gives a positive bar. Retain both statuses. Measuring bytes would answer a different question about volume.

**3.2.** `H-LANGUAGE-TAIL` **FIXED.** Realize [W-LANGUAGE-ORDER](../../02-What/07-Dashboard-claims/07-Material-operations-and-implementation-languages.md#3-implementation-languages) using [H-LANGUAGE-BASE](07-Role-operations-and-implementation-languages.md#3-count-observed-implementation-paths). Sort positive named contributions including qualified subtotals by decreasing file count and then ascending original label in Unicode code point order. Show at most ten named entries. Preserve ties at the cutoff. Pool further positive named contributions once in Other languages if any, complete only when all included entries are complete. Then show positive Unknown and No language mapping separately, in that order. Neither occupies a named slot.

Identify each partial bar as a subtotal. Keep the underlying tail membership and every absent, excluded or zero position in the permitted numerical reading. Mark ranking as limited to supplied amounts on incomplete evidence, even if all displayed bars are complete. Recompute the entire order and tail after an affected assignment or coverage change.

**Check.** Eleven equally positive names give ten names and one in the tail. Two none and three unknown appear separately. A gap on a twelfth name can change that order even though it currently adds no bar. Using a generic Other for all three special entries would hide which limitation is resolvable.
