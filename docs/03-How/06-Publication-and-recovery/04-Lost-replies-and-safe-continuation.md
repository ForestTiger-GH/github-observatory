# Lost replies and safe continuation

An operator needs to decide whether to send again. A reader needs to know which measurement can be used now. In this candidate the two questions use different evidence even when the desired value is identical.

1. Establish what the remote observation proves.
2. Recover the proof of a historical correction.
3. Choose between suppression, reconciliation and a new effect.

## 1. Separate the witnesses

**1.1.** `H-REMOTE-FACTS` **FIXED.** Realize [W-REMOTE-WITNESS](../../02-What/05-Collection-outcomes/05-Remote-publication-and-lost-replies.md#4-lost-replies) after possible submission under [H-TIP-GUARD](03-Expected-parent-and-publication-outcomes.md#2-require-the-exact-transition) or recovery under [H-PREPARED-RESUME](01-Collection-quality-and-prepared-effects.md#3-recognize-local-recovery-points). Freeze the original attempt, destination, checked parent, actual child C, associated proof and last known external operation. Suspend competing work on the unresolved effect. Preserve its identity independently of later attempts. Obtain a fresh authoritative remote observation R with the actual time and reference identity. Keep absence, error, denial, incomplete observation and a proved different result distinct.

| Question | Positive evidence | What remains to check |
| --- | --- | --- |
| Is C the observed tip? | R equals C | Earlier tips and who acted |
| Is C included? | Equality or an actual parent path from R to C | Whether C ever was a tip, who sent it and whether its result survived |
| Is the result effective at R? | Whole semantic comparison of the required facts, permissions, support and protected neighbors at R | Inclusion, origin and later displacement |
| Did this attempt advance the branch? | Trusted record or acknowledgment binding the actual reference transition to the operation, from the checked parent to the intended child | Continued effect at a later time |
| Is there no prior or outstanding effect? | Conclusive exclusion of both a past transition and future execution of the original request | Current eligibility of any repeat |

Verify parent paths from the actual objects for the correct destination. A positive path can survive unrelated missing edges. A negative requires complete relevant parent coverage or an equivalent trustworthy proof. A failed traversal, shallow boundary or timeout leaves absence unresolved. A negative with assured continuous forward movement can exclude past inclusion through that reading. It cannot exclude a delayed request. Retain the best established value for each question, including unknown. Never project an observation into a later instant without continuity evidence.

**Check.** The server can advance directly from B to a descendant of C without ever exposing C as tip. A merge can include C but select a different tree. A sibling can deliver the correct value without C. A later fresh B alone leaves a possible delayed transition. A single server receipt would simplify attribution only if it binds the exact attempt and effect. It cannot describe arbitrary later edits.

## 2. Compare then and now

**2.1.** `H-CORRECTION-WITNESS` **FIXED.** Realize [W-RECONCILED-CORRECTION](../../02-What/05-Collection-outcomes/05-Remote-publication-and-lost-replies.md#4-lost-replies) under [H-REMOTE-FACTS](04-Lost-replies-and-safe-continuation.md#1-separate-the-witnesses). Inspect the original proposed and any established admitted transition under [H-VIEWS-CHANGE](../04-Evidence-reconciliation/02-Provider-state-and-audience-repeats.md#3-bind-a-correction-to-its-source). Require the exact ID, earlier views omission and label, then-eligible date, qualifying target control, receipt and time, correlated pair, complete list of affected dates and preserved siblings under [H-CORRESPONDENCE](../05-Repair-and-verification/05-Candidate-validation-and-source-correspondence.md#2-establish-what-should-be-present). To credit another writer's equivalent acquisition require that writer's corresponding proof. Do not recover a lost source relationship by comparing totals.

Separately decode R under the governing interpretation. Require the supported current ID-day pair and its admissible evidence, including basis and clock. Check protected neighbors and trace intervening changes. A later valid replacement of the unresolved target control can coexist with the earlier correction. Distinguish a valid changed subsequent observation from an unexplained loss of a required premise. An authorized equivalent result can satisfy the present need without attributing the original operation. A historical reading at an earlier cutoff still uses its own edition. Chart delivery also needs its own witness.

**Check.** On 15 January an authorized transition replaces the 1 January omission with 4 and 3, retains the clone pair 7 and 2, and leaves 14 January omitted. A later admissible pair on the 14th does not invalidate the earlier fill. A current 4 and 3 on 2 January alone fails the requested result. If the original 1 January was a confirmed zero, the alleged transition already fails. Checking only the current target would reject a legitimate later update and miss the protected zero.

## 3. Decide whether to send again

**3.1.** `H-REPEAT-AFTER-LOSS` **FIXED.** Guard [W-POST-UNCERTAINTY](../../02-What/05-Collection-outcomes/05-Remote-publication-and-lost-replies.md#5-safe-continuation) using [H-REMOTE-FACTS](04-Lost-replies-and-safe-continuation.md#1-separate-the-witnesses) and the applicable effect test, including [H-CORRECTION-WITNESS](04-Lost-replies-and-safe-continuation.md#2-compare-then-and-now) for late views. Update [H-PUBLICATION-RESULT](03-Expected-parent-and-publication-outcomes.md#4-record-the-outcome) from verified evidence. A subsequent finding can settle a fact without retroactively converting a failed or uncertain run step into a success. Apply the following decisions in order.

1. If all desired effects hold, suppress duplicate work. Leave any unproved attribution open. Continue to track a possible late operation that could independently alter a protected outcome. Current satisfaction cannot authorize overlapping adverse effects.
2. If a valid later change displaced the effect, respect it. Determine the remaining need against that edition. Do not replay an old payload to defeat a newer decision.
3. For any proposed retry require proof of no prior **and** no still-possible effect, or a separately established guarantee that all feasible late and repeated executions converge on one intended effect and preserve all conditions. Include identity and continuity of the resource, intervening work, grant lifetime, downstream triggers, protected advancement and any separate charge. A matching request body, a generic idempotent method or a later conflict is insufficient.
4. Require the original operation's remaining allowance and deadline, a new authoritative current reading, renewed authority, eligible inputs and the full applicable update guard. For a changed Git parent enforce [H-REAPPLICATION](03-Expected-parent-and-publication-outcomes.md#3-count-a-reapplication). A guarantee about late arrival does not waive the single reapplication limit or permit rewriting the proposal on an uncertain base. A changed store representation needs its own conditions.

Otherwise retain unresolved work under protected control, stop conflicting effects and identify the missing witness to the operator. Permit independent work only with proven noninterference. A trusted terminal operation record can permit a narrower recovery. Require evidence for the actual service and operation before using that route.

**Check.** A lost reply followed by the old tip and a still-outstanding request permits no blind repeat. A later terminal refusal with no outstanding operation can clear the uncertainty gate. It cannot restore elapsed time, the earlier acquisition opportunity or a consumed reapplication. A newly proved equivalent sibling effect suppresses a duplicate without authenticating the pending private progress.
