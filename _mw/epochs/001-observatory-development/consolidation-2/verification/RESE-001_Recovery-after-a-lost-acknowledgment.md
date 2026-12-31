# What does a later read prove after a lost acknowledgment?

**K1 · Bounded result for deciding what an operator and a reader may rely on.** At a trusted branch sample, reachability supports inclusion in the sampled history. A matching current measurement needs a separate content check. Identifying the writer, excluding an intervening change and proving the present usability of separately stored progress require additional evidence. No inference about the actual operation of an unobserved service is made.

This analysis uses Git reference and HTTP conditional-request semantics checked on 31 December 2026, the Observatory source at f6cfe2c9bfedaaefbc37acf97045aae821679014, and finite synthetic histories. It compares consequences under explicit assumptions. It makes no operational change and selects no new service.

- 1. Observation model and the information needed for a positive claim.
- 2. Candidate identity, changing values and missed intermediate branch tips.
- 3. Protected progress and conditional storage.
- 4. Competing recovery strategies and the January case.
- 5. Scope, negative findings and re-entry.
- 6. Public protocol evidence.

## 1. A response and an effect have different lifetimes

**1.1.** Suppose a writer validates child C against base B, sends an update, and loses the reply. A later branch read returns R. A distinct object may hold a checkpoint for a particular observation tree and authorization scope. Three rival events fit a timeout alone. The server never accepted the update, it accepted it before the observation, or the update is still in flight. A fourth possibility after acceptance is an intervening edit. An independent writer can produce an equivalent result. A local timeout or failed local synchronization cannot select among these cases.

**1.2.** Assume an authoritative, fresh observation of the specified remote and reference, with reliable object identity and sufficient parent links. A positive ancestry result requires a path. A negative result requires adequate ancestry coverage. A shallow boundary can stop traversal. Git distinguishes failed evaluation from a negative answer [G2–G4]. Unavailable, stale or wrong-scope observations reduce the justified conclusion accordingly. A read establishes a proposition at its sampling time. The resource may change before the next effect.

| Claim | Sufficient witness under those assumptions | Insufficient substitute |
| --- | --- | --- |
| K1-a · Candidate is current | Exact ref equals C at the sample | Candidate exists in object storage |
| K1-b · Candidate is included | C equals R or a parent path from R reaches C | Changed paths are present, similar commit message or branch label |
| K1-c · Correction is effective | At R, reconstruct the affected typed scope and dependent answers, compare the selected evidence, clocks, coverage and required preserved neighbors | Ancestry, scalar equality or an unchanged image |
| K1-d · This attempt performed the update | Reliable operation-specific acknowledgment or durable attributable record of that transition | C is visible, the candidate was prepared locally or the current bytes match |
| K1-e · No intervening change | Authoritative transition history over the interval or a protocol whose advancement and non-reuse guarantees imply it | Two equal samples of a mutable reference |
| K1-f · Progress may be reused | Confirmed publication relationship and valid record, applicable current data tree, permission and all inputs actually required by that kind of progress | Object exists, its validator matches, or checkpoint was once applicable |

If provenance is part of the promised outcome, reestablish it with the other typed fields. Equality of answers under a single query proves less than equality of the contractually protected state. If attribution is unnecessary, current semantic satisfaction can justify withholding duplicate work while the original attempt's history remains unresolved.

## 2. A reachable commit need never have been the tip

**2.1.** A fast-forward requires descendant ancestry [G1]. It can skip intermediate tips. Let A have child B. Let B have children C and S. C has children D and E. S has child P. M has parents C and S. U has parent E. Fix the selected evidence values A=B=0, C=D=P=U=1 and E=S=M=2. D changes only other documentation. P achieves the same value independently. U restores that value after E. The selected value is a simplified test for content. It is weaker than equality of a complete observation tree.

From B to D directly and from B through C to D produce identical final commits and ancestry. Only the latter history exposed C as a sampled transition tip. From B through C to E retains C in history but replaces its effect. P shows value 1 without C in its ancestry. The merge M retains C without selecting its value. U has the same selected value as C after an interruption. If rewinds are admitted, B alone and B through C back to B also agree at both samples. No inspection of that final ref alone distinguishes the two.

**2.2.** Start each trace at B. Enumerate four additional positions from the nine nodes, allowing no change at any step. Compare three environments. In the first a change must go to a single-parent immediate child. In the second it may go to any descendant. In the third impose no ordering. Count predicates separately since the columns can overlap.

| Allowed movements | Traces | C included at end, never tip | C ever included, absent at end | C included, selected value different | Same value without C |
| --- | ---: | ---: | ---: | ---: | ---: |
| Single-parent steps only | 31 | 0 | 0 | 6 | 6 |
| Any fast-forward | 75 | 28 | 0 | 26 | 10 |
| Unrestricted | 6,561 | 2,048 | 2,660 | 1,458 | 729 |

These are exhaustive counts in a stated toy graph, without probability weights. The author checked all four-position products by transitive parent closure and separately propagated counts on triples (tip, C ever tip, C ever included) with hand-specified ancestor sets. All entries agreed. Under forward-only movement transitivity preserves inclusion indefinitely, regardless of enumeration depth. It does not preserve a chosen value. A negative ancestry result at a fresh complete sample in a forward-only history excludes earlier inclusion during that history. It cannot exclude a late future arrival. If the branch can be deleted, recreated or rewound, the historical exclusion fails.

**2.3.** Source application. In `scripts/publish.py` 657–671 and 749–821 eligibility uses equality and then ancestry. Tested all 81 ordered node pairs with a synthetic relation and again with a callback raising the declared generic publication error. Equality needed no callback. Of 162 calls, all 22 strict-ancestor positives in the error pass appeared false. The underlying wrapper maps nonzero process results to a common exception. A false result alone cannot support an absence verdict. Both hosted checkout declarations start at depth one. Subsequent fetches can supply additional links. No observed failure of those jobs follows from the test.

Ordinary publication verifies the direct child and uses an explicit expected base. The expected-value check compares the current reference [G1]. It does not record every intermediate tip. In the unrestricted model, 728 of the 729 traces ending at B have an intervening move. A different tip at the update is different from a tip that moved away and returned. The historical path in `_push_verified_workspace` checks the remote, then uses ordinary fast-forward submission. If a rewind from B to A were possible between those two steps, C would still descend from A. An expected-B condition would reject that current A. This distinguishes protocol guards without claiming the host allows such movement or excluding its other protections.

## 3. A conditional object is a separate state machine

**3.1.** Under an origin enforcing the applicable HTTP conditions, a matched strong entity tag guards replacement of the selected representation of that resource. Create-only preconditions protect against inadvertently replacing an existing representation. A 404 can also conceal presence. Idempotence concerns the intended effect of repeated identical requests. It does not prevent additional logs or guarantee an identical response. The conditional protocol can acknowledge an equivalent change already applied [H1–H4]. A conflict now does not prove that the earlier request failed. A success does not always identify a unique writer.

**3.2.** In `scripts/state.py` 393–470 a missing response classified as 404 leads to a local create-only context. Unavailable access or an unusable validator is distinct. An invalid document with a usable tag can be replaced conditionally from subsequently acknowledged local progress. The accepted tag syntax is a restricted quoted subset. The client treats 409 and 412 as conflict, accepts 200, 201 and 204 on save, and maps transport failures to a failed outcome. A remote write and loss of its success response can leave the same local context as a failed delivery. An external store's actual consistency, privacy and conditional enforcement are outside this evidence.

**3.3.** Model the object as absent, prior, desired or other. Start absent or prior, then enumerate four unrestricted observations of state under possible independent writes or removals. For the prior state assume a content-specific strong validator on a single representation. For absence assume create-only. Each start gives 256 sequences. In 64 the original precondition again holds at the end. In 63 of those an intervening state differs. In 111 the desired object occurred before the last observation and is now absent or different. Direct counts agree with 4³ − 1 and 3 × (4³ − 3³). A non-reused revision identifier can distinguish returning identical data from an untouched revision. It cannot establish a history of another resource. A store promising stronger semantics can narrow these traces. The protocol does not provide a joint transaction with a Git reference.

**3.4.** Check the dependency error separately. In the nine-node example, give only C and D the same relevant observation tree as the candidate. Cross the nine tips with five Boolean conditions for a reusable progress class requiring acknowledged state, matching authority, compatible method, valid pin and compatible control basis. Use tree equality and all five conditions as the oracle for this illustrative class. Of 288 cases, two qualify. Tip equality alone would allow 31 excess cases and exclude one qualified case. Ancestry alone allows 158 excess cases, selected value alone 126, and tree alone 62. These follow from the independent cardinalities 32, 160, 128 and 64 of the respective predicates. The fixture isolates missing guards, not their empirical frequency. It does not require the same dependencies for every progress type. For example, an unrelated documentation change can leave data dependencies valid, while the actual normal publisher conservatively skips immediate advancement after detecting a later tip.

## 4. Competing recovery claims

| Route | Best case | Defeater and boundary of use |
| --- | --- | --- |
| K1-g · Retry the same effect | A documented idempotent operation, still authorized, with enforced unchanged preconditions may converge after a lost response. | A changed base, replacement payload, affected neighbor, incompatible permission or still-pending original can change the consequence. Reconstruct the applicable current state before any new effect. |
| K1-h · Require tip equality | A direct, cheap witness for exact current commit identity. | Unrelated advance to D hides a still-effective correction. Use for exact head claims, leave other outcomes unresolved. |
| K1-i · Test inclusion | Can settle inclusion after unrelated advances without attributing the operation. | E and M disprove current value. An error or incomplete walk weakens negative inference. |
| K1-j · Compare full current meaning | Can recognize a correct effect even under P. Include range endpoints, protected siblings and evidence clocks. | Requires valid typed comparison, compatible interpretation and authority. The proof does not identify a writer. |
| K1-k · Retain authoritative receipts | Can discriminate transitions that final-state comparison cannot. | Cost, retention and trust scope increase. A receipt must cover the resource, attempted operation and time in question. It cannot freeze the next tip. Use only if this stronger claim is required and permitted. |

**4.1.** Apply these distinctions to a January 1 views omission repaired with 4 total and 3 unique at a January 15 acquisition while the fixed target is January 14. After a lost reply compare the candidate's actual inclusion, then separately the January 1 control, pair, source instant, prior label, ID, January 14 anchor in the contributing transition and protected neighboring families. A later reporting run can have its own target. A later different anchor alone does not invalidate the original acquisition. Use the transition edition for admission proof and the current edition for the current answer. If the identical counts were written against January 2 instead, equal monthly totals would fail this check. A protected zero must stay zero. A missing current answer is a gap and a different release can still show the old gap. Never use a previous attempt as authority for a fresh acquisition outside its window.

**4.2.** In a conflict, the claim that the current effect is already satisfied is different from permission to publish a new candidate or advance progress. Inspect a still-applicable attempt and its immutable admitted inputs first. A replacement needs the then-current scope, dependency and publication checks. Treat a failed local synchronization separately. A failed object save cannot reverse an admitted branch update. A cold read may remain the only warranted way to continue. Re-evaluate the progress against current data and scope at use even after prior confirmation.

## 5. What can change this result?

Positive parent-path arguments and counterexamples apply under the stated identity, access and completeness assumptions. The examples distinguish which questions have enough information. They do not measure throughput, real contention, service guarantees, deployment configuration or actual earlier events. No source collection, Git submission, HTTP write or remote checkpoint read was used for these tests. The two enumeration methods share author, graph and question. A service-specific immutable transition record, a stronger history guarantee, different observation consistency, new permitted retention or a revised observation contract can change individual inferences. Without such evidence, further examples cannot distinguish histories giving the same observations. Use the answer for bounded synthesis only.

## 6. Public protocol evidence

- **G1.** [Git push](https://git-scm.com/docs/git-push), explicit expected reference value under options and the fast-forward notes. These define the two distinct reference conditions. They do not describe the actual branch protection of a repository.
- **G2.** [Git merge-base](https://git-scm.com/docs/git-merge-base), the ancestor mode. Its three exit classes distinguish a positive comparison, a negative comparison and an error.
- **G3.** [Git revision traversal](https://git-scm.com/docs/git-rev-list), description. Parent traversal defines reachability independently of the values a merge selects.
- **G4.** [Git shallow repositories](https://git-scm.com/docs/shallow), the shallow boundary. This limits conclusions from incomplete local walks.
- **H1.** [RFC 9110 §8.8.1](https://www.rfc-editor.org/rfc/rfc9110.html#section-8.8.1) describes strong validators, resource scope and possible revision or representation-based constructions. It does not make an arbitrary tag a monotone counter.
- **H2.** [RFC 9110 §9.2.2](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2) defines method idempotence and the scope of the intended effect when the original response is unavailable.
- **H3.** [RFC 9110 §§13.1.1–13.1.2](https://www.rfc-editor.org/rfc/rfc9110.html#section-13.1.1) separates a matching precondition, conditional creation and recognition of already applied changes.
- **H4.** [RFC 9110 §15.5.5](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.5) gives the two relevant explanations of a not-found response.
