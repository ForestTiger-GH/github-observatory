# Git evidence renewal and replacement

Equal commit counts let two different populations pass a numerical comparison. The Git evidence reconciler owns the comparison of populations, the resulting change and the narrower question of verification time.

Candidate allocation · GHO / A01 · A170 · same Git edition for all references. Scope covers normal and historical Git, stock replacement, checkpoint comparisons and offline event or flow assurance. Narrower conditions apply at each use.

1. Locate the decisions and their enforcement.
2. Check the input, outcome and limits of each port.
3. Follow the authorized dependencies and exclusions.
4. Test the boundary and the alternative.

## 1. ARC-GHO-A01-000170 Git evidence renewal and replacement

**1.1.** `#R01` **FIXED.** Decides and enforces [H-SUPPORT-ORDER](../../03-How/04-Evidence-reconciliation/08-Stock-coverage-and-method-replacement.md#1-compare-evidence-on-a-fixed-basis), [H-STOCK-ADMISSION](../../03-How/04-Evidence-reconciliation/08-Stock-coverage-and-method-replacement.md#2-compare-the-selected-source), [H-METHOD-CHANGE](../../03-How/04-Evidence-reconciliation/08-Stock-coverage-and-method-replacement.md#3-bound-a-change-of-interpretation). Judge stock comparability by the actual tree, measurement interpretation, inspected units and applicable limits. Accept only the supported replacement. A changed method requires demonstrated correspondence or an authorized new measurement within its loss conditions. Do not mix earlier contributions on a different basis.

**1.2.** `#R02` **FIXED.** Decides and enforces [H-MEMBER-RELATION](../../03-How/04-Evidence-reconciliation/09-Channel-membership-and-census-replacement.md#1-compare-two-channels-separately), [H-DAY-DECISION](../../03-How/04-Evidence-reconciliation/09-Channel-membership-and-census-replacement.md#2-choose-one-supported-generation), [H-FLOW-DECISION](../../03-How/04-Evidence-reconciliation/09-Channel-membership-and-census-replacement.md#3-replace-file-evidence), [H-UNKEYED-FLOW](../../03-How/04-Evidence-reconciliation/09-Channel-membership-and-census-replacement.md#4-read-earlier-file-evidence). Own the common day verdict, both channel relations, attribution and required withdrawals. Demand complete new membership for a renewal. A proved change in one channel can require withdrawing unsupported work in the other. Without a proved change an insufficient replacement on an unresolved positive population can hold both. Keep the special historical unkeyed reading confined to its own evidence.

**1.3.** `#R03` **FIXED.** Decides and enforces [H-REFRESH-SUFFIX](../../03-How/04-Evidence-reconciliation/10-Membership-verification-and-freshness.md#1-find-a-verified-suffix), [H-VERIFICATION-TIME](../../03-How/04-Evidence-reconciliation/10-Membership-verification-and-freshness.md#2-establish-the-best-supported-membership-time), [H-HISTORY-FILTER](../../03-How/04-Evidence-reconciliation/10-Membership-verification-and-freshness.md#3-decide-eligibility). Own the qualifying verification suffix and the event or flow threshold test. Distinguish the original event, membership check, acquisition of file work and any later assurance in this edition. Supply the actual support time or a reason for failure even without a filter. Do not renew a census from file work alone.

## 2. Interfaces and authority

**2.1.** `#P01` **Stock comparison.** Accept the old and proposed population, method identity, tree support, limits and desired use. Return compatible retention, replacement with full changed scope or a hold. No automatic remeasurement on insufficient proof. Apply #R01.

**2.2.** `#P02` **Day comparison.** Accept ID, day, both old and new channel proofs, trusted comparison context, scope, method and measurements or limitations. Return the coherent census and flow disposition, withdrawal list and remaining obligations or a reason to hold the day. A comparison for reuse returns only the proved relation. Raw member evidence stays protected. Apply #R01, #R02.

**2.3.** `#P03` **Verification support.** Accept the complete applicable evidence, quantity, event date, any later checks and requested exact threshold. Return the qualified time, basis and eligibility or absence of that assurance. An offline question has no authority to make a new check against live objects. Apply #R03.

**2.4.** `#P04` **Normal history refresh.** Accept the released ID, D, actual graph verification instant, direct basis, old slot and the ordered comparison evidence for both channels on the applicable dates. From D walk back only across dates with proved memberships and every required withdrawal or retention settled. A pending file measurement alone need not break the walk. Compare the proposed suffix with the old slot. Return the exact eligible coverage change with inclusive bounds and no amount, preservation of a stronger check, no new check or a conflict with its reason. Report a narrower improvement separately. For independent validation rederive this decision on supplied evidence. No network, installation or authority to extend a check to a displaced date. Apply #R02, #R03.

## 3. Direct dependencies

| From | To | Relation | When |
| --- | --- | --- | --- |
| #R01, #R02 | [A110#P03](../02-Observation-and-measurement/05-ARC-GHO-A01-000110-Material-measurement-and-classification.md#2-interfaces-and-authority) | requires interpretation comparison | measurement reuse or change |
| #R01, #R02 | [A150#P01](02-ARC-GHO-A01-000150-Evidence-support-and-dated-state.md#2-interfaces-and-authority) | requires coverage test | proposed stock or flow change |
| #R01, #R02, #R03 | [A150#P03](02-ARC-GHO-A01-000150-Evidence-support-and-dated-state.md#2-interfaces-and-authority) | requires interval resolution | reconstruction, compressed flow or later range proof |
| #R02 | [A40#P01](../01-Authority-and-execution/04-ARC-GHO-A01-000040-Workspace-isolation-and-disposal.md#2-interfaces-and-authority) | requires protected access | when using retained private comparison proof |
| #R02 | [A20#P01](../01-Authority-and-execution/02-ARC-GHO-A01-000020-Operation-grants-and-recipient-disclosure.md#2-interfaces-and-authority) | requires change authority | withdrawal or remeasurement |
| #R03 | [A70#P01](../02-Observation-and-measurement/01-ARC-GHO-A01-000070-Source-service-and-evidence-of-origin.md#2-interfaces-and-authority), [A70#P02](../02-Observation-and-measurement/01-ARC-GHO-A01-000070-Source-service-and-evidence-of-origin.md#2-interfaces-and-authority) | prohibits source refresh | offline assurance |
| #R01 | [A100#R02](../02-Observation-and-measurement/04-ARC-GHO-A01-000100-Git-object-access-and-historical-populations.md#1-arc-gho-a01-000100-git-object-access-and-historical-populations) | requires selected tree | admitting stock |
| #R01 | [A150#R02](02-ARC-GHO-A01-000150-Evidence-support-and-dated-state.md#1-arc-gho-a01-000150-evidence-support-and-dated-state) | requires vector and dependent confirmation closure | changing stock support |
| #R02 | [A100#R02](../02-Observation-and-measurement/04-ARC-GHO-A01-000100-Git-object-access-and-historical-populations.md#1-arc-gho-a01-000100-git-object-access-and-historical-populations) | requires actual compared populations | judging event replacement |
| #R02 | [A110#R02](../02-Observation-and-measurement/05-ARC-GHO-A01-000110-Material-measurement-and-classification.md#1-arc-gho-a01-000110-material-measurement-and-classification) | requires channel coverage | accepting measured flow |
| #R02 | [A110#R03](../02-Observation-and-measurement/05-ARC-GHO-A01-000110-Material-measurement-and-classification.md#1-arc-gho-a01-000110-material-measurement-and-classification) | requires edit eligibility | accepting supported file changes |
| #R02 | [A140#R02](01-ARC-GHO-A01-000140-Archive-representation-and-exact-expansion.md#1-arc-gho-a01-000140-archive-representation-and-exact-expansion) | requires empty-channel meaning | accepting inferred flow |
| #R02 | [A200#R01](../04-Commit-and-recovery/01-ARC-GHO-A01-000200-Local-quality-and-prepared-evidence.md#1-arc-gho-a01-000200-local-quality-and-prepared-evidence) | requires opportunity definition | identifying pending measurements |
| #R03 | [A30#R02](../01-Authority-and-execution/03-ARC-GHO-A01-000030-Attempt-clocks-and-time-limits.md#1-arc-gho-a01-000030-attempt-clocks-and-time-limits) | requires original order evidence | renewing a verification |
| #P01 | [A150#P02](02-ARC-GHO-A01-000150-Evidence-support-and-dated-state.md#2-interfaces-and-authority) | requires preserved state and successor choices | replacing observed stock with dependent confirmations |
| #P04 | [A30#P02](../01-Authority-and-execution/03-ARC-GHO-A01-000030-Attempt-clocks-and-time-limits.md#2-interfaces-and-authority) | requires the original direct graph instant | building or checking a normal suffix |
| #P04 | [A140#P01](01-ARC-GHO-A01-000140-Archive-representation-and-exact-expansion.md#2-interfaces-and-authority) | requires actual slot and calendar support | comparing stored refresh evidence |
| #P04 | [A70#P01](../02-Observation-and-measurement/01-ARC-GHO-A01-000070-Source-service-and-evidence-of-origin.md#2-interfaces-and-authority), [A70#P02](../02-Observation-and-measurement/01-ARC-GHO-A01-000070-Source-service-and-evidence-of-origin.md#2-interfaces-and-authority) | prohibits another source access | deriving verification from supplied proof |

## 4. Invariants and challenges

**4.1.** `#I01` The key used to compare private membership, any public proof and the proof of tree compatibility serve distinct purposes. Losing the first cannot create a change or an equality. Reject contradictory evidence.

**4.2.** `#V01` Exercise #R01 with a smaller supported set on the same tree and a genuinely different tree. Only the latter can justify the weaker replacement on that ground. Test #R02 with a,b becoming b,c. Withdraw displaced work despite count two. Under #R03 compare a verified count at midnight with a threshold one nanosecond later. Withhold the count even if file work arrived later. With D equal to day five and day three disputed, propose only days four and five on a fresh slot. Keep an existing valid five-day check against that narrower update. With day five disputed propose none.

**Boundary choice.** Per-channel updates ease parallelism but allow the shared total to describe two generations. Allow separate execution only if the resulting day and every withdrawal are validated and exposed together.
