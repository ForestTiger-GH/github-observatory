# Comparing periods, work volume and matched rates

Clones divided by views can describe two volumes on a common population. It cannot say which visitor cloned a repository. Even a descriptive rate can change when the operator adds dates with a measured numerator but no known denominator.

These FIXED candidate rules govern offline comparisons where requested. They define support and interpretation. They create no new collected fields or scheduled reports.

1. Align observations and qualify change.
2. Count participation and continuity.
3. Match both sides of a comparison.
4. Describe shares and concentration.

## 1. Comparable observations

**1.1.** `W-COMPARISON-BASIS` **Proposed.** State the [population rule](01-Repository-profiles-and-selection.md#4-comparing-populations), evidence editions, dates, units, measurement and grouping policies, channel, threshold and eligibility on each side. For an adjacent comparison of length L closed UTC days use the L immediately preceding days as the baseline. Admit 7, 14 and 28 as lengths, or supply explicit intervals. Retain the requested span and observed exposure. Identify overlap, coverage loss, rule changes and changes of population. Do not treat an unmeasured day as an inactive one.

**Check.** Two successive trailing weeks ending one day apart share six dates. Their difference in complete event totals measures the incoming day less the outgoing day under fixed conventions. Their sum counts six dates twice. A prior comparable weekday is useful for a forecast, outside this observation.

**1.2.** `W-CHANGE` **Proposed.** For comparable complete values x followed by y, absolute change is y − x. Relative change is (y − x)/x only for a meaningful positive baseline. A difference of stocks requires compatible [state choices](02-State-selection-and-freshness.md). It measures net movement. Present changes in known portions as such. Withhold a direction for the full selection unless all feasible completions agree.

**Check.** Zero to five has a gain of five with undefined percentage growth. Unknown to five need not be growth. Equal stock counts can conceal replacement. A revision of the same day's history measures a correction, even when it has the same numerical size as a day-to-day change.

## 2. Participation

**2.1.** `W-ACTIVE-SET` **Proposed.** Name the nonnegative activity criterion, with eligible commits across both channels as the default. Count a positive ID once for breadth and each positive ID-date once for active ID-days. A proved positive contribution settles activity even if more can follow. Require proved absence of qualifying activity for inactivity. Report unresolved participation separately, including the effect of an unknown roster. Restrict exact breadth to a settled set of participating IDs.

**Check.** One ID positive in both channels today and ordinary only tomorrow gives one positive ID and two active ID-days. An unresolved third day for that same fixed ID can change the second count without changing the first. Requiring every count to be complete before reporting any activity would lose a proven lower bound.

**2.2.** `W-ACTIVITY-STREAK` **Proposed.** For one fixed eligible subject report the longest consecutive run of positive days. A proven negative breaks the run. Keep an unresolved day open. Give the shortest and longest possible maximum under the declared assumptions. State when the bounds allow independent choices for the gaps. A date outside the subject's eligible interval cannot join two runs.

**Check.** For positive, positive, unknown, positive, inactive, positive, positive, the longest run spans two to four days if the missing day is unconstrained. Treating every gap as a break answers only the confirmed-run question.

## 3. Shared support

**3.1.** `W-MATCHED-VOLUME` **Proposed.** For addition and removal on the same measurement basis, expose the intersection of complete, applicable ID-date-channel scopes before combining amounts. Preserve counts and reasons for exclusions from both sides. On that set gross change is added plus removed and net change is added less removed, in the same unit. Use the same set for associated operations or commits. A proved empty channel can supply zeros. An inapplicable side does not become a measured zero.

**Check.** One scope has 10 lines added, 4 removed and 2 commits. A second has 90 added, unknown removals and 8 commits. Strict gross lines per commit are 14/2 on one scope. The larger addition subtotal of 100 cannot justify 104/10. An operation-specific creation study can track known additions separately without asserting a measured removal.

**3.2.** `W-POOLED-RATE` **Proposed.** Use a ratio of sums on a declared set of matched observations, with positive summed denominator. Preserve the unit, any scale factor, the matched set and all losses. Require exact operands on that set. For daily clones per view use the same IDs and dates for both families. For views per thousand edited lines multiply matched views by 1,000 and divide by matched gross lines in the chosen channel. A measured zero exposure on one member is not a missing denominator. Keep its known numerator in the pooled total. A mean of individual rates requires a separate question, positive individual denominators and explicit weights.

**Check.** Two complete pairs 1/1 and 0/99 give a pooled 0.01 and an equal-ID mean of 0.5. Adding a third pair 2/0 gives a pooled 0.03. There is no third individual rate. A third pair 2/unknown instead leaves the initial pooled result valid only for the first two. Neither operation identifies conversion or causal impact.

## 4. Shares on a known mass

**4.1.** `W-COMPOSITION` **Proposed.** Compute shares from nonnegative disjoint contributions in one unit with a positive total. Reconcile assigned, residual and unresolved mass. Identify any excluded mass. For a distribution over measured contributions only, label that denominator explicitly. Require a consistent population, including the same state selections for language bytes. A share of the amounts in a returned list describes only that selection. No division by an empty or zero total.

**Check.** Two projects each include the same six views. Two shares of 100% in overlapping membership reports can both be true. They cannot partition a sector's six views. For a pooled distribution select the [ID union](04-Portfolio-and-material-mappings.md#1-portfolio-assignments) first.

**4.2.** `W-CONCENTRATION` **Proposed.** For positive ID shares p and positive count k on that basis, report squared-share concentration as the sum of p². Normalized entropy is −Σ p ln(p) / ln(k) for k greater than one. Identify whether the leaders are fixed or selected anew on each interval. For the share of the largest n use the n largest positive amounts or all positives if fewer. State the cutoff ties and retain the residual. With incomplete coverage these describe the known distribution only.

**Check.** Two equal positive contributors and one zero give concentration 0.5 and entropy 1. One positive gives concentration 1 and no normalized entropy. Counting the zero in k changes the normalization. Pooling two concentrations instead of recomputing from the amounts loses the relative size of the populations.
