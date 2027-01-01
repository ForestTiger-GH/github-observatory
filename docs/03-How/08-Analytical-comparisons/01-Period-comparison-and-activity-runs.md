# Which movement can the evidence establish?

The candidate analyst compares qualified observations. A shifted interval, a changed roster and a revision of the same event can all change the number. Preserve which of them moved.

1. Establish comparable observations.
2. Bound a change.
3. Count participation and consecutive activity.

## 1. Bind both selections

**1.1.** `H-COMPARISON-INPUT` **FIXED.** Realize [W-COMPARISON-BASIS](../../02-What/06-Reader-results/05-Comparable-periods-and-matched-rates.md#1-comparable-observations). The offline analyst issues two [H-READ-ROOT](../07-Archive-queries/01-Offline-inputs-and-information-cutoffs.md#1-establish-the-reading) readings. For adjacent periods choose 7, 14 or 28 closed UTC days. With last day D and length L use D−L+1 through D and D−2L+1 through D−L, inclusive. Otherwise bind both intervals explicitly. Keep requested dates and actual exposure, including incomplete leading and trailing periods. Identify shared dates. Take the [H-QUERY-RESULT](../07-Archive-queries/06-Coverage-counts-and-qualified-results.md#3-return-the-decision) scopes with their units, eligibility, sources, selection mode, channels, measurement editions, group assignments and thresholds. Retain the dates selected for stocks.

Distinguish a dated portfolio, a fixed list and a comparable continuing set under [H-FIXED-SET](../07-Archive-queries/02-Repository-selection-and-overlapping-groups.md#1-bind-the-subjects). Show losses and additions on both sides. For a named material view require [H-MATERIAL-VIEW](../07-Archive-queries/02-Repository-selection-and-overlapping-groups.md#3-decide-what-selection-proves) on each side before counting a candidate as measured work. Test material comparability with [H-CLASS-COMPARISON](../03-Git-measurement/06-Path-classification-and-edition-changes.md#4-decide-comparability-before-reuse). Require the same definition or a demonstrated translation for the requested property. A changed assignment alone can be tested by recomputing both periods under one map. If proof fails, present separate qualified readings. Recompute the dependent comparison after a correction. Give no new collector effect to an analytical result.

**Check.** Two trailing weeks ending one day apart overlap by six days. With a fixed set and common complete event counts, subtracting their totals cancels exactly those six days. Adding the totals duplicates them. Comparing the same ID under a renamed label is possible. Comparing names alone can silently replace the member.

## 2. Establish the sign

**2.1.** `H-CHANGE` **FIXED.** Realize [W-CHANGE](../../02-What/06-Reader-results/05-Comparable-periods-and-matched-rates.md#1-comparable-observations) for [H-COMPARISON-INPUT](01-Period-comparison-and-activity-runs.md#1-bind-both-selections). For comparable complete x then y give y − x in the original unit, and divide by x only for a meaningful positive baseline. For stock changes report net movement under compatible state choices. Label movement of the same historical scope across editions a revision. Report differences of known portions separately with their support.

For incomplete populations retain nonnegative lower bounds where justified. Derive upper limits only from established constraints. Test whether a negative, zero or positive difference is possible while satisfying both selections including any common observations and shared limits. Assert a direction only if every feasible completion agrees. A contradiction requires rechecking inputs. If the test cannot establish uniqueness withhold the direction. Comparing two partial sums alone is sufficient only for those sums.

**Check.** Zero to five gives a gain of five with no growth percentage. A prior subtotal of two with three or more additional events possible cannot establish growth to five. A proved maximum of four changes that decision. Equal event counts after a graph rewrite still require fresh support for the changed membership.

## 3. Count activity at its own grain

**3.1.** `H-ACTIVE-UNION` **FIXED.** Realize [W-ACTIVE-SET](../../02-What/06-Reader-results/05-Comparable-periods-and-matched-rates.md#2-participation). Choose a nonnegative measure and positive threshold condition, by default at least one eligible commit across the two channels. For that default use [H-READ-VERIFICATION](../07-Archive-queries/04-State-selection-and-history-thresholds.md#3-establish-applicable-verification) on each channel. Establish active when the supported contribution already suffices. Require proof the criterion cannot hold for inactivity. Keep other applicable cases unresolved and exclusions separate. Collapse positives by stable ID and day for active ID-days, then by ID for breadth. Keep unknown participation and roster coverage visible after each collapse. An unresolved date on an already active ID cannot add it a second time.

**Check.** With both channels positive today, only one positive tomorrow and the third date unresolved on a fixed single ID, breadth is one and there are two or three active ID-days. Requiring all channels complete loses proved activity. Treating every unmeasured day as inactive loses its possible extension.

**3.2.** `H-STREAK` **FIXED.** Realize [W-ACTIVITY-STREAK](../../02-What/06-Reader-results/05-Comparable-periods-and-matched-rates.md#2-participation) for one fixed subject. Order all [H-ACTIVE-UNION](01-Period-comparison-and-activity-runs.md#3-count-activity-at-its-own-grain) dates. Start the current run and maximum at zero. Increase the run on a positive day, keep the larger maximum and restart at zero after a proved negative or an ineligible boundary. For independently open days run once assigning all to inactive and once to active. More positives cannot shorten the maximum, so these two results give the attainable extremes. With coupled evidence instead minimize and maximize the longest run over assignments respecting the joint constraints. Report looser outer limits as such when exact extrema are unproved. With no established eligible domain withhold an observed streak.

**Check.** Positive, positive, unknown, positive, inactive, positive, positive gives two through four. For positive, unknown, unknown, positive with exactly one unknown positive the longest run is two. Assuming independence would instead allow one through four. A known ineligible day cannot bridge two runs.
