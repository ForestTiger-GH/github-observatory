# Accepting and reusing a checkpoint for one repository

An accepted checkpoint can save work on a later run. It cannot supply an observation missing from the archive. This candidate checks the originating publication, the continuing authority and the kind of credit independently.

1. Separate pending work from accepted evidence.
2. Establish the originating publication.
3. Accept each record and recover partial success.
4. Test the requested kind of reuse.

## 1. Stage the minimum record

**1.1.** `H-PENDING-RECORD` **FIXED.** Realize [W-CHECKPOINT-ROLE](../../02-What/05-Collection-outcomes/06-Checkpoint-admission-and-reuse.md#1-publication-before-acceptance) for normal collection. Without configured reuse start cold and determine work from actual source and admitted evidence. When enabled require [H-WORK-ROOTS](../01-Run-control/02-Authority-and-workspace-isolation.md#2-source-work-and-admissible-outputs) and a protected publication identity under [H-EFFECT-IDENTITY](01-Collection-quality-and-prepared-effects.md#2-freeze-the-proposed-effect). Keep the candidate, pending records and accepted checkpoints in their assigned stores. Historical job progress stays in its own protected workspace. A pending record cannot enter a reader's evidence selection or claim a published commit.

Stage at most one coherent pending record per positive stable ID and publication. Bind observer and owner scope, authority context, interpretation, compatible private comparison identity where used, working pin and the exact supported scope. Retain only necessary protected references, fingerprints, aggregate contributions, coverage, completed positions, reasons and pending units. Keep no credential, payload or source path list. Require a supported record version and strict types, unique keys, valid dates, exact object format, in-range counts, known classes and consistent identifier inside and outside the record. Check domain and attribution before retaining the claimed units. Use [H-WORK-LIFETIME](../01-Run-control/02-Authority-and-workspace-isolation.md#3-interruption-and-retirement) on completion, rejection and expiry.

**Check.** The collector saves a candidate, private record and a local commit. A cold reader obtains no new amount and a restarted collector earns no accepted credit from those three facts. A larger permanent source cache would conserve more work but would require an independent retention decision. Loss of a usable checkpoint can increase work or leave comparison unsupported.

## 2. Establish the origin

**2.1.** `H-CREDIT-ORIGIN` **FIXED.** Realize [W-CHECKPOINT-ACCEPTANCE](../../02-What/05-Collection-outcomes/06-Checkpoint-admission-and-reuse.md#1-publication-before-acceptance) for [H-PENDING-RECORD](05-Checkpoint-acceptance-and-class-specific-reuse.md#1-stage-the-minimum-record). Resolve [H-PUBLICATION-RESULT](03-Expected-parent-and-publication-outcomes.md#4-record-the-outcome) and the exact protected association to this invocation and ID. Require remote confirmation, actual commit and the tree object of the ordinary observations directory at that commit. Validate object type and path. This is the Observatory evidence tree. Keep it distinct from the inspected repository's own source tree. Account for metadata and other external dependencies separately.

- On a changed result require the exact verified package at the admitted commit and proof of current compatible evidence under [H-REMOTE-FACTS](04-Lost-replies-and-safe-continuation.md#1-separate-the-witnesses). A trusted path to the admitted commit plus a matching current result can suffice without attributing the write. A matching sibling alone cannot.
- On a genuine unchanged publication use the actual checked remote revision that satisfied this invocation, binding the unchanged proof to the whole requested effect and record. An independently supplied matching value cannot turn a proposed change into such an unchanged publication.
- If the branch advanced, require continued presence of the origin in that history, the same observation tree, verified compatibility of all other premises and continuing permission. Otherwise withhold promotion. No knowledge of a later release supplies the missing origin.

Recheck these conditions immediately before acceptance. A later branch movement can make a previously accepted record unusable. Recovery requires checking again, even after a favorable summary.

**Check.** C is the verified published change, D its documentation-only child, E a descendant with a withdrawn correction and S an unrelated sibling with equal totals. C and D can qualify. E and S cannot. A receipt for an unchanged result at B can qualify independently of C. Requiring C to remain the exact tip would discard D needlessly. A comparison of totals would instead let S authenticate the wrong work.

## 3. Replace one accepted record

**3.1.** `H-CREDIT-COMMIT` **FIXED.** Realize [W-CHECKPOINT-PARTIAL](../../02-What/05-Collection-outcomes/06-Checkpoint-admission-and-reuse.md#1-publication-before-acceptance) after [H-CREDIT-ORIGIN](05-Checkpoint-acceptance-and-class-specific-reuse.md#2-establish-the-origin). Serialize replacement per ID under controlled storage. Validate the existing record and proposed successor including their publication lineage. Require the exact expected old record or supported absence. A proved identical accepted record settles the duplicate without advancement. A different concurrent record needs fresh reconciliation. Never overwrite an unknown generation or lose a valid independent class by treating a failed attempt as its successor.

Construct the complete new accepted record with publication commit and observation tree. Stage, validate and durably replace it under exclusion. Require indivisible visibility to participating readers and read back the actual record. Require either complete old, complete new or rejection on recovery. Retire a pending item only with proof of that item's acceptance and cleanup authority. A lost local result calls for comparison before repeating. An undelivered record leaves other proven acceptances intact. Report advanced, unchanged, failed, unresolved and outstanding IDs separately in protected state.

**Check.** Pending 11 and 12 remain after the first replacement and a write failure on the second. Resolve 11 from the accepted store and its actual publication. On equality grant no second advancement. Resolve 12 against its own current record. A single transaction could simplify rollback but would hold both for one fault. Require a common boundary only when the credited states become indivisible.

## 4. Authorize the requested use

**4.1.** `H-CREDIT-CONTEXT` **FIXED.** Realize [W-CHECKPOINT-CONTEXT](../../02-What/05-Collection-outcomes/06-Checkpoint-admission-and-reuse.md#2-eligibility-for-reuse) on every proposed use. Establish a complete valid record from [H-CREDIT-COMMIT](05-Checkpoint-acceptance-and-class-specific-reuse.md#3-replace-one-accepted-record) or an equivalent verified restored generation. Require the proved origin, same observations tree, permitted remaining lifetime, current subject eligibility under [H-ACT-GRANT](../01-Run-control/02-Authority-and-workspace-isolation.md#1-rights-at-the-point-of-use), exact observer ID and owner scope, relevant source identity, compatible measurement edition and current supporting controls. Reconfirm any originally relied-on visibility boundary. An authorization fingerprint can locate a candidate but cannot replace the current grant. Reject unknown, duplicate, inconsistent or out-of-range evidence.

On failure use independent authorized work or leave the question open. A different observation tree precludes direct reuse even if only one remote file appears unrelated. A new measurement cannot retrospectively authenticate older progress. Keep obligations on the old basis identifiable until reconciled.

**Check.** A visible ID becomes inaccessible with the same observer and unchanged data tree. No further credit follows. A newly admitted unrelated observation changes the tree even with unchanged access. Both require a new determination. Narrower comparison would be attractive with an independently verified closure of all shared controls, dates and permissions.

**4.2.** `H-CREDIT-CLASS` **FIXED.** Realize [W-CHECKPOINT-CLASS](../../02-What/05-Collection-outcomes/06-Checkpoint-admission-and-reuse.md#2-eligibility-for-reuse) after [H-CREDIT-CONTEXT](05-Checkpoint-acceptance-and-class-specific-reuse.md#4-authorize-the-requested-use). Establish each additional predicate before skipping any work. A private key identity can be stable across token rotation only with a continuing supported context. Never infer a rewrite from loss of the key.

| Proposed use | Further test | Permitted credit |
| --- | --- | --- |
| Graph and closed census | Verified full head and tree or matching proved empty source, complete graph and requested bounds, compatible private membership proof and matching public basis and member counts for each claimed channel under [H-MEMBER-RELATION](../04-Evidence-reconciliation/09-Channel-membership-and-census-replacement.md#1-compare-two-channels-separately) | Only the verified covered population. Reassess newly eligible dates and withdrawals. |
| Stock snapshot or partial stock | Applicable pin, tree, date, method, classifier, content and pointer settings, order and contributions under [H-PROGRESS-LOAD](../05-Repair-and-verification/02-Progress-credit-and-interval-splitting.md#1-recover-local-progress) | Reuse the matching snapshot or eligible prefix under [H-CREDIT-UNITS](../05-Repair-and-verification/02-Progress-credit-and-interval-splitting.md#1-recover-local-progress). A separate event key is unnecessary unless the stock proof uses it. |
| Partial flow | Exact closed membership with compatible comparison identity and public basis, unchanged input settings, operation order and attributed contributions | Only the proved closed text-enabled units. Re-establish distinct paths from authorized evidence before counting. |
| Pending flow | Same ID, day and channel. For age require compatible membership and the opportunity history under [H-PENDING-TARGETS](../01-Run-control/05-Execution-bounds-and-replay-order.md#4-aging-an-unfinished-obligation) | A reminder alone grants no age or measurement. Preserve unknown age where required. |

Verify each claimed scope and class separately. A broken shared premise bars all its uses. When the evidence can be separated retain permissible siblings. Recheck measured support independently of cached completion. Fresh work must still respect current limits.

**Check.** Rotate an event comparison key and lose proof of equivalent membership. Do not skip earlier operations on equal count. A stock prefix with a fully independent proof can survive. An old pending record without its opportunity history cannot start again at age zero. Invalidating every class together is appropriate only where their premises cannot be separated.
