# Restoring and saving the hosted checkpoint object

Local acceptance is per repository. Transfer uses one protected representation for all admitted records. The candidate design keeps that difference visible when either side fails.

1. Establish the resource and the current condition.
2. Validate one complete bundle.
3. Save only an eligible advancement.
4. Resolve the outcome of that object operation.

## 1. Bind the object

**1.1.** `H-STORE-BINDING` **FIXED.** Realize [W-CHECKPOINT-STORE](../../02-What/05-Collection-outcomes/06-Checkpoint-admission-and-reuse.md#3-optional-hosted-object) for an opted-in hosted job. Require a dedicated private HTTPS object encrypted at rest with a separately authorized bearer credential, a stable protected membership key and an origin enforcing the specified entity-tag preconditions. Bind `OBSERVATORY_CHECKPOINT_URL`, `OBSERVATORY_CHECKPOINT_TOKEN` and `OBSERVATORY_MEMBERSHIP_KEY` to their roles. Verify endpoint identity, permitted representation, configuration and grant under [H-ACT-GRANT](../01-Run-control/02-Authority-and-workspace-isolation.md#1-rights-at-the-point-of-use). Use a fixed host and object path with no embedded credentials, query, fragment or redirects. Keep the address, access, working copies and diagnostics within [H-OUTPUT-FILTER](../01-Run-control/02-Authority-and-workspace-isolation.md#2-source-work-and-admissible-outputs). Do not send the membership key to the store.

Before collection, restore into a fresh isolated generation under [H-WORK-ROOTS](../01-Run-control/02-Authority-and-workspace-isolation.md#2-source-work-and-admissible-outputs). Bind the exact object, its selected JSON representation and the resulting condition to that attempt. Use authenticated, peer-verified direct access with no stale intermediary result. Bound each GET or PUT by the smaller of 45 seconds and remaining authorized stage time under [H-DEADLINES](../01-Run-control/05-Execution-bounds-and-replay-order.md#1-time-that-survives-a-restart), including setup and body transfer. Recheck the end, not just individual waits. With no valid isolation withhold affected operations. Missing configuration, unavailable service or lack of store rights permits cold source work when independently authorized.

**Check.** The source grant is valid but the store token is missing. Do not attempt restore or upload. A working address that redirects to another resource cannot carry the existing authority. A general shared cache could reduce configuration only with the same isolation, conditional semantics, privacy and lifetime guarantees.

## 2. Establish what can be used

**2.1.** `H-RESTORE-BUNDLE` **FIXED.** Realize [W-OBJECT-CONDITION](../../02-What/05-Collection-outcomes/06-Checkpoint-admission-and-reuse.md#3-optional-hosted-object) on the resource in [H-STORE-BINDING](06-Hosted-checkpoint-restore-and-conditional-save.md#1-bind-the-object). Use one fixed representation without content transformation. Require a completed authorized read and a strong current entity tag for its replacement. Accept one quoted opaque value of 1–256 visible ASCII characters excluding interior double quotes. Preserve it exactly including quotes. Reject a weak, ambiguous, absent or unsupported tag for replacement. Bound the representation at 67,108,864 bytes. Detect a larger body by a reliable declared length or an excess-byte probe. Reject an incomplete read.

| Restore outcome | Local treatment | Possible save condition |
| --- | --- | --- |
| Missing configuration, unusable validator, denial or unavailable response | Cold. No credit. | None |
| Authenticated 404 | Cold. Presence can be concealed. | Only a permitted creation with actual absence enforced at the update |
| Successful 200 with usable tag and valid empty map | Cold empty | Exact tag |
| Successful 200 with usable tag and valid nonempty bundle | Restore a complete isolated generation | Exact tag |
| Invalid or oversized representation with usable tag | Reject the whole bundle | Exact tag only for separately authorized repair |

Parse one UTF-8 JSON object with the single member `checkpoints`, a map keyed by canonical stable IDs. An empty map differs from an empty body. Reject duplicate or unknown members, invalid types, unsupported record versions, unaccepted records, inconsistent identities and invalid evidence under [H-PENDING-RECORD](05-Checkpoint-acceptance-and-class-specific-reuse.md#1-stage-the-minimum-record) and the acceptance rules. Validate **every** record before making the generation available. Check origin and accepted shape independently of eligibility for this job. An invalid record defeats the whole restored object. An otherwise valid record can still be ineligible for a particular use under [H-CREDIT-CONTEXT](05-Checkpoint-acceptance-and-class-specific-reuse.md#4-authorize-the-requested-use) and [H-CREDIT-CLASS](05-Checkpoint-acceptance-and-class-specific-reuse.md#4-authorize-the-requested-use). A partial write into the local restore location supplies no usable generation.

**Check.** Records 11 and 12 are present. An invalid accepted identity on 12 prevents restoring 11 from that response. With two valid records and expired access for 12 alone, 11 still faces its own reuse checks. Accepting individual fragments from a damaged representation would require an independently authenticated and complete per-record boundary.

## 3. Replace only the selected representation

**3.1.** `H-CONDITIONAL-SAVE` **FIXED.** Realize [W-OBJECT-CONDITION](../../02-What/05-Collection-outcomes/06-Checkpoint-admission-and-reuse.md#3-optional-hosted-object) and [W-CHECKPOINT-STORE](../../02-What/05-Collection-outcomes/06-Checkpoint-admission-and-reuse.md#3-optional-hosted-object) after verified [H-CREDIT-COMMIT](05-Checkpoint-acceptance-and-class-specific-reuse.md#3-replace-one-accepted-record) advancement. Confirm actual durable local changes even if the status report failed. Bind the restore result under [H-RESTORE-BUNDLE](06-Hosted-checkpoint-restore-and-conditional-save.md#2-establish-what-can-be-used). Hold an uncertain local generation. Require the exact resource, representation, continued grant and a remaining valid write condition. Recheck origin and all dependencies of the intended records. Include every still-valid independent incumbent, including a prior record of an ID whose replacement failed. If protection of an independent record cannot be demonstrated, do not replace the object. Require separate authority to displace invalid input. A fresh record cannot justify dropping unknown valid work.

Under exclusive local selection encode a nonempty complete accepted map. Use sorted object keys, compact JSON with ASCII escaping and a final LF. Check actual bytes against 64 MiB and read them back for exact meaning. Reject an oversized, mixed, unvalidated, unchanged or empty proposal. Preserve the exact submitted representation and condition under protection before handoff.

Use one conditional PUT to the bound object. After an eligible 404 require `If-None-Match: *`. For an eligible replacement require `If-Match` with the exact strong tag from restore. Require enforcement at the actual update. Never substitute a preliminary presence test, another object's tag or a tag obtained on a different representation. A change to the selected endpoint requires a new restore.

**Check.** An intervening creation after a 404 blocks the creation. A changed tag blocks the update even on a shorter remote bundle. Exactly 67,108,864 eligible bytes fit. One more cannot be uploaded. Splitting a large bundle would change the consistency boundary. Require a separate store contract for that choice.

## 4. Settle the attempt

**4.1.** `H-STORE-OUTCOME` **FIXED.** Realize [W-OBJECT-OUTCOME](../../02-What/05-Collection-outcomes/06-Checkpoint-admission-and-reuse.md#4-a-separate-write-outcome) for [H-CONDITIONAL-SAVE](06-Hosted-checkpoint-restore-and-conditional-save.md#3-replace-only-the-selected-representation). Distinguish withheld, unchanged, confirmed refusal, reported failure, unknown external effect and confirmed satisfaction. Accept 200, 201 or 204 only on trustworthy conditional completion for the bound representation. Record saved or equivalently satisfied to the extent proved. Retire that save condition after confirmed completion. A 409 or 412 stops the attempted replacement. An explicit error proves nonapplication only when the service establishes that fact. A transport exception after possible send leaves the effect unknown.

Obtain a fresh authorized read for an uncertain effect. Compare the entire intended representation and its resource context. Matching bytes can establish current satisfaction. A matching tag after a return to old bytes need not establish continuity. When a lost intermediate update matters, require a trusted movement history or non-reused generation proof. Apply the exclusion or convergence test of [H-REPEAT-AFTER-LOSS](04-Lost-replies-and-safe-continuation.md#3-decide-whether-to-send-again) to this object alone, requiring a fresh eligible condition, continued advancement and remaining authorization. Never retry by silently replacing a conflicting tag. Absent sufficient evidence retain the uncertainty and proceed cold if permitted.

**Check.** A lost successful response followed by 412 and the same two responses after another writer's update can be indistinguishable locally. Compare the intended bytes and current object to resolve present satisfaction. Neither sequence changes the evidence branch. An attributable store history would help where the identity of the saving operation actually matters.
