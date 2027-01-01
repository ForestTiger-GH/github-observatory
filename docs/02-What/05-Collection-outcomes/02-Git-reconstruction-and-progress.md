# Git reconstruction scope and reusable progress

A plan answers which source and dates are in scope. A progress count answers how much work succeeded under some conditions. Neither establishes which observations were restored.

The candidate retains the historical request and verification roles. The decisions about repeat attempts and reusable evidence are FIXED for the candidate.

1. Bind the selected population, pins and dates.
2. Distinguish planning, resumption and new measurement.
3. Identify the work that can be credited.
4. Determine the outstanding intervals.

## 1. Selection and requested outcome

**1.1.** `W-HISTORY-SELECTION` **Inherited.** Support automatic owner-scoped selection of all accessible repositories or explicit selection by repeated [ID, name or qualified name](../02-Repository-population/01-Repository-identity-and-discovery.md#1-stable-identity-and-mutable-lookup). Support an explicitly public-only local scope with public discovery and access. Apply [the history bounds](../02-Repository-population/03-Reporting-days-and-evidence-time.md#2-closed-date-selection). Report the chosen scope and selected IDs under protection. With authority to compare a prior catalog, distinguish previously catalogued IDs unavailable in that scope. Respect the new visibility boundary even when a wider selection was previously authorized.

**Check.** A selection of IDs 11 and 12 with only 11 accessible cannot give a complete result for both. An all-accessible plan after a complete traversal can cover 11 alone. It cannot characterize the activity of 12.

**1.2.** `W-HISTORY-FAMILIES` **Inherited.** Local Git work defaults to all three families and permits any nonempty subset. Use one [verified pin or proved empty population](../03-Measured-quantities/05-Git-graph-and-dated-populations.md#1-pinning-one-source) per repository in the plan. Include earlier affected evidence for reconciliation under the full-history selection. Preserve normal observed states and independent provider, descriptive and audience evidence.

| Family | Required subject and effect |
| --- | --- |
| history | Closed census by day and channel, with [necessary invalidation](../04-Evidence-preservation/06-Git-census-replacement-and-verification.md#2-a-verified-population) of displaced measurements |
| flow | The same census and attributed operations, paths, bytes, edits and coverage for both channels |
| stock | Reconstructed reachability and tree evidence on eligible first-parent states, including withdrawal where no such state survives |

**Check.** A flow request with no proved census cannot complete. A verified history-only change can leave pending flow. A tree with no eligible earlier first-parent state cannot establish an empty snapshot for the earlier day.

**1.3.** `W-PLAN-DOMAIN` **Proposed.** Require the complete discovery scope for a new all-accessible plan. Resolve every explicit selector and compare resulting IDs at selection, verification and admission. Fix their set for a plan. Record a pin, evidenced emptiness or unresolved source separately for each. New arrivals require a new selection. Require continued authority for further reads, reuse and effects. A proved rename of the same selected ID alone may change its lookup while retaining its pin. An old name assigned to another ID must never redirect pending work.

**Check.** Yesterday's owner and name now select 13 instead of pinned 11. Stop the name-based continuation. A new authorized ID selection can establish whether an equivalent pin for 11 is available. Redoing discovery and adopting every new match would cover recent arrivals sooner but make completeness refer to a changing population.

## 2. What the operator requested

**2.1.** `W-HISTORY-INTENT` **Inherited.** Provide a protected planning result with scope, pins and estimates without measuring material. Provide status from saved local state without source access. Distinguish both from a measurement producing an isolated candidate based on admitted evidence and from a deliberate remeasurement. Use separate authorized working and output locations outside the checkout. The operator must be able to identify the resulting candidate, unfinished scope and any limits before seeking verification.

**Check.** A probe reporting a thousand paths on the pinned tree can inform cost. It supplies no measurements on earlier days. A completed flag and a surviving directory alone prove neither the output contents nor the authority to publish.

**2.2.** `W-PLAN-MATCH` **Proposed.** A resume refers to one unfinished job. Require the same mode, owner, authorization scope, public restriction, selector meanings and resolved IDs, family set, date request and pinned limits, seed edition, protected locations, measurement and classification editions, comparison identity and effective settings that affect reuse. Require coherent saved state. Permit new time and worker grants without changing measured meaning or double credit. A missing pin may be acquired for an unresolved ID on the frozen dates. A previously acquired pin cannot float to the current head.

**Check.** A request through the latest closed day can resume an unfinished 30 December plan on 2 January with the original upper date. A new request after completion selects its own cutoff. An explicit completed interval with matching conditions can reuse its revalidated result. Relying on the directory name alone would miss a changed blob ceiling or a replaced archive.

**2.3.** `W-FRESH-MEASUREMENT` **Proposed.** Distinguish a request to repeat measurement from a retry of that request. A fresh request establishes its own job and measurement scope. It cannot count a prior job's measured outputs as newly measured. A retry of its named unfinished job can reuse compatible work within that job. Require [specific authority for changed definitions](../04-Evidence-preservation/05-Reconstruction-ranges-and-tree-evidence.md#5-stock-replacement). A change in the secret underlying a comparison requires reconciliation of the affected evidence before reuse. Independently proved unchanged membership remains comparable even after a credential change.

**Check.** Repeating a finished job with remeasurement selected and a larger ceiling must allow a previously omitted object to be examined. Losing a token-derived comparison identity cannot establish a history rewrite. A separately maintained stable comparison context can survive token rotation if the authorized subject is unchanged.

## 3. Reusable progress

**3.1.** `W-PROGRESS-SUBJECT` **Proposed.** Credit only identifiable completed units with exact associated contributions and controls under an unchanged source, interpretation and unit order or a proved equivalent mapping. Require valid bounds, coherent totals, no overlap or duplicate credit, and compatible effective inputs, including object limit, text, pointer and classification settings. Inconsistent private progress never repairs a public amount. Start again from a valid seed and pin where available. If unusable, identify the unavailable scope. Rebuilding the candidate invalidates claims about its prior completion.

**Check.** Crediting positions 0 and 1 after exchanging 1 and 2 can count the wrong path even if the total size stays unchanged. A count of two cannot establish equivalence. Recomputing everything is acceptable when compatible progress is absent or checking the mapping would cost more than repeating the work.

**3.2.** `W-PROGRESS-UNITS` **Proposed.** The following limited forms can justify skipping work on a compatible resume. A successful unit after a hole can still support a qualified partial observation even where it cannot extend a saved prefix.

| Work | Maximum safe credit in this profile |
| --- | --- |
| Stock | Initial consecutive accounted positions of a complete identified tree listing before the first unknown size or retryable gap |
| Closed flow with text enabled | Exact set of completed operations and grouped contributions in the same ordered membership and comparison, including disjoint subsets |
| Verification | Actually saved consecutive successful dates from the start of the same scope with the same candidate, verifier, classifier, pin and level |

**Check.** Successes 0, 1, 3 and 5 out of six permit at most a two-position stock prefix, four identified flow operations and two consecutive verified dates. Four successful dates cannot certify the date at position 2. A prefix for every task would waste expensive sparse flow work. Arbitrary subsets elsewhere would need independently attributable evidence beyond the supported prefix.

## 4. Hosted intervals

**4.1.** `W-INTERVAL-CAP` **Inherited.** Hosted Git work covers identified closed intervals of at most 30 inclusive UTC days each. Resume from admitted coverage. Permit a resource-limited interval to be divided down to single days. Each changed interval needs independent verification. Preserve remaining gaps as pending. An intrinsic [encoding limit](../04-Evidence-preservation/05-Reconstruction-ranges-and-tree-evidence.md#3-identity-and-intrinsic-limits) may be admitted with its actual scope.

**Check.** Thirty-one days of missing flow require at least two intervals. Verification of one cannot cover the remaining day. Processing a different repository next cannot erase the earlier outstanding interval.

**4.2.** `W-INTERVAL-ACCOUNT` **Proposed.** For a split preserve exactly the original ID, pin, dates, family and definitions in disjoint subintervals. Respect the [outstanding budget](01-Collection-limits-and-deferral.md#3-execution-envelopes). At one day stop subdividing. A difficult flow day may yield a separately verified history result while flow remains due. Never subdivide to bypass a publication conflict, unsupported evidence or lost acknowledgment. Carry forward each independently admitted interval. Treat an unchanged file set as unresolved until coverage for the requested pin and definition is established.

**Check.** A five-day request split into three and two has five dates. If the third date has a census only, coverage is five census dates and at most four full flow dates. A blind retry of all five would obscure which parts already reached shared history. Whole-window replacement is preferable only when correctness cannot be evaluated per part.
