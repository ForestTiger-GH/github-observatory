# What a lost publication reply leaves open

When a writer loses the server reply, the change may have failed, arrived, been replaced or still be in flight. A later branch read can settle the current measurement without settling who wrote it. A checkpoint in another store has its own outcome.

This article separates the evidence needed for each claim under the December 2026 rules. The examples describe possible histories with specified assumptions. The counts measure logical possibilities in those examples.

1. Match the claim to its witness.
2. Distinguish inclusion, effectiveness and attribution.
3. Reconcile a late views correction.
4. Decide which progress can survive the branch update.
5. Interpret a conditional checkpoint write.

## 1. Six questions about one change

**1.1.** Suppose a writer validates commit C against base B, requests a branch update and receives no definitive reply. Let R be a fresh, authoritative reading of the intended branch. Assume reliable commit identity. If the read is stale, incomplete or from a different reference, restrict each inference accordingly.

| Question | Sufficient evidence under those assumptions |
| --- | --- |
| Is C the current tip? | R equals C at the time sampled. |
| Is C included? | Equality or an actual parent path from R to C. |
| Is the correction effective? | Agreement on the affected typed contents, required provenance, clocks, coverage and preserved neighbors at R. |
| Did this attempt perform the transition? | An attributable acknowledgment or trusted record of that specific operation. |
| Were there no intervening changes? | Complete trustworthy transition history or guarantees of advancement and non-reuse strong enough to imply it. |
| Can this progress be reused? | Valid progress tied to confirmed data with all relevant permissions and measurement dependencies still satisfied. |

**1.2.** A positive parent path witnesses inclusion. A trustworthy negative answer needs adequate parent coverage. Shallow history and a failed comparison can both hide an ancestor. In the December publication helper an error in the ancestry command can produce the same negative Boolean as a genuine negative comparison. Equality takes a separate path. A hosted checkout starts at depth one, though later fetches may supply more links.

**1.3.** A successful ordinary submission can return immediately. After a lost reply the writer can classify a reachable candidate as already published. A different later tip then prevents immediate checkpoint promotion on that path. If the fresh read fails, a publication error can coexist with an unknown remote effect. Retrying solely because the client reported failure risks another effect.

## 2. A reachable commit need never have been the tip

**2.1.** Use nine commits. The last column stands for a single relevant value. Complete evidence can differ even when this number agrees.

| Commit | Parents | Value |
| --- | --- | ---: |
| A | None | 0 |
| B | A | 0 |
| C | B | 1 |
| D | C | 1 |
| E | C | 2 |
| S | B | 2 |
| P | S | 1 |
| M | C and S | 2 |
| U | E | 1 |

**2.2.** The branch can move from B directly to D or go through C first. Both end with exactly the same history visible from D. Only the second exposed C as the branch tip. A move to E retains C but changes the value. M keeps C as a parent while selecting another value. P supplies the value independently. U restores it after E. If rewinds are permitted, a branch that stayed at B and one that visited C before returning to B can be identical at both samples.

**2.3.** Start at B and choose the next four tips from the nine rows. Allow the tip to stay in place at any step. For each permitted sequence follow all parents of the final tip and record the following predicates. Columns can overlap.

| Allowed movements | Sequences | C included at end but never tip | C included earlier and lost | C included at end with different value | Value 1 at end without C |
| --- | ---: | ---: | ---: | ---: | ---: |
| Immediate single-parent children only | 31 | 0 | 0 | 6 | 6 |
| Any descendant, including a merge | 75 | 28 | 0 | 26 | 10 |
| Unrestricted | 6,561 | 2,048 | 2,660 | 1,458 | 729 |

For unrestricted movement there are 9⁴ sequences. To retain C without ever naming it, the last tip can be D, E, M or U and each earlier choice has eight possibilities. That gives 4 × 8³ = 2,048. For the restricted rows reject a sequence at the first disallowed consecutive pair. There is no traffic or reliability estimate in these counts.

**2.4.** Under continuous forward-only movement each later tip includes its predecessors. A valid negative inclusion test therefore rules out earlier inclusion during that history. It cannot rule out a delayed future arrival. Deletion, recreation or rewind breaks the historical inference. Two equal samples of a mutable reference do not prove that the branch stayed fixed.

## 3. Reconcile the January correction

**3.1.** A normal run with a fixed January 14 target on January 15 obtains 4 views and 3 unique viewers for an explicitly omitted January 1. Suppose the update reply is lost. For the contributing transition check the stable ID, prior omission, historical label, source clock, [window and identity conditions](../01-Observation/04-Daily-traffic-and-late-views.md), January 14 acquisition anchor and the exact January 1 pair. Check the independent clone pair and other protected groups. A shift to January 2 could keep the monthly amount while moving the point.

**3.2.** At the current tip resolve the effective control and amounts again. The later target may be different. A new anchor does not invalidate the original acquisition by itself. A preserved confirmed zero would have forbidden that repair. For a reader selecting this ID the expected January 1 point is 3 after the admissible correction, 0 for an earlier confirmed zero and a gap for unresolved evidence. A previously released chart can still show the gap.

**3.3.** With the exact effect satisfied, withholding duplicate work can be justified even if attribution remains unknown. If the result differs, inspect the actual intervening evidence. A replacement needs current authority, eligible inputs and [new comparison with the branch](03-Competing-writes-and-publication.md). The earlier attempt cannot extend the window for a fresh observation. Repeating an operation can be appropriate when its effect is demonstrably idempotent and all relevant preconditions remain enforced, including protection against late arrival. A trusted operation record can resolve stronger attribution questions at additional cost in retention, access and trust.

## 4. Branch evidence and progress have different lifetimes

**4.1.** In ordinary operation prospective progress belongs to an attempt. On remote confirmation, accepted records can acquire a published commit and the corresponding observation tree. Confirmation can advance progress, find nothing to advance, fail or skip promotion after learning of a later tip. Only an advanced result requests a hosted checkpoint save. None of those statuses rewrites the branch.

**4.2.** Suppose two pending IDs have been validated. The first accepted file is replaced and the second replacement fails. Both pending records can remain, alongside one new accepted file. A successful retry can rewrite two files and a subsequent duplicate can find none. Each replacement can be atomic while the set is mixed. Read each record against the actual confirmed data before using it.

**4.3.** The December first filter compares observation tree and authorization scope. The latter binds observer ID and normalized owner for automatic discovery. It does not encode every change in visibility. Given a usable record, a matching nonempty membership key identity permits wider reuse. Otherwise only stock snapshot, stock progress and pending flow can pass this first filter. A mismatched tree or scope leaves no reusable fields on that path. A retained queue entry describes unfinished work. It cannot certify a measured operation.

**4.4.** Consider a progress class requiring the same observation tree, acknowledgment, matching authority, compatible method, valid pin and compatible control basis. Assign the needed tree only to C and D above. Vary the last five conditions independently. There are 9 × 2⁵ = 288 cases. Only two qualify. Accepting just C would admit 31 excess cases and exclude one qualified case. Accepting the tree alone would admit 62 excess cases. Neither identical amounts nor ancestry substitutes for testing the dependencies. Each progress class needs its own [compatibility argument](02-Pins-progress-and-verification.md#3-three-kinds-of-progress).

## 5. Conditional storage of one object

**5.1.** The optional store handles a separate object bounded at 64 MiB in this configuration. Assume the origin enforces conditions on the selected representation. A strong matching entity tag permits a replacement when the representation matches. A create-only condition guards against replacing an existing representation. These predicates apply to that object only.

| Restore result | Available next step under the examined rules |
| --- | --- |
| No store configured | Start cold without transferring progress. |
| 404 | Prepare create-only. Presence may be concealed. |
| Access unavailable or unusable validator | Start cold without authority from a restored generation to upload. |
| Invalid content and usable validator | Discard invalid progress. Newly acknowledged data can supply a conditional replacement. |
| Empty or valid object with usable validator | Validate any records for actual reuse. Retain the validator for a conditional save to the same object. |

**5.2.** A save with no accepted records can be unchanged. An oversized result is withheld. The client recognizes 200, 201 and 204 as success, 409 and 412 as conflict. A lost response can report failure after a real write. A subsequent conflict alone cannot establish the previous result. A successful conditional response can also reflect an equivalent change already applied. Idempotence concerns the intended effect and does not guarantee identical replies or a single log entry.

**5.3.** Model the object as absent, prior, desired or other. Begin absent with create-only or prior with a content-specific strong validator. Allow four successive observations, each in any state. For either start, 4⁴ = 256 sequences exist. The original condition holds again at the end in 4³ = 64. In 63 of those, an intermediate state differs. The desired object appears earlier and is missing or different at the end in 3 × (4³ − 3³) = 111. A never-reused generation identifier could distinguish a return to equal content from an untouched version. It would still leave the branch history unsettled.

**5.4.** Where acknowledgment or compatibility cannot be established, restarting eligible work from confirmed evidence avoids carrying a disputed result forward. The cost is time and potentially a lost source opportunity. Reusing an independently proved subset can save work. Neither route restores a provider reply that was never kept and has expired.
