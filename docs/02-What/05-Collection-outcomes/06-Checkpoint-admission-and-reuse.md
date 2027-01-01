# Checkpoint admission, reuse and conditional storage

Optional progress can save repeated work. Losing it can remove the ability to prove that a new graph has the same members. The observations already in shared history have their own authority.

The candidate inherits the protection and publication boundary. The conditions for credit after a restart and an uncertain object write are FIXED for the candidate.

1. Distinguish pending progress from accepted records.
2. Determine which work is still compatible.
3. Identify what a hosted restore authorizes.
4. Interpret a lost save reply.

## 1. Publication before acceptance

**1.1.** `W-CHECKPOINT-ROLE` **Inherited.** Support cold collection without a checkpoint. Where enabled, bind each prospective record to a repository and publication identity. Keep pending publication state and accepted progress in separate protected locations outside the checkout. Require publication state for checkpoint reuse. Only confirmed remote publication permits advancement. Bind each accepted record to its confirmed publication commit and observation tree. Reuse requires the same observation tree and authorization scope. Retain only permitted aggregate progress, private fingerprints and the minimum necessary pinned Git references. Keep these records outside the observations and ordinary reader inputs. Preserve the [lifetime and processing restrictions](../01-Observatory-boundary/02-Source-access-and-retention.md#2-what-may-persist).

**Check.** A completed source read and a local commit leave pending progress ineligible. A missing checkpoint after a confirmed update cannot withdraw the observation. Cold work may still lack the comparison evidence needed for a new check.

**1.2.** `W-CHECKPOINT-ACCEPTANCE` **Proposed.** Require the exact validated publication and a confirmed effective remote state to which the pending work legitimately belongs. Accept a verified unchanged publication with equivalent bindings. Require the exact commit and observation tree, authorization scope, ID, attempt and protected evidence for the record. A proved inclusion plus current compatible evidence can support reuse without claiming this writer performed the transition. A matching amount on an unrelated history cannot authenticate the pending record. If the branch has advanced, withhold promotion unless the published origin and continued compatibility are both established. Recheck before each use.

**Check.** An intervening documentation change leaves the same evidence tree and an established publication in its ancestry. It need not block otherwise compatible progress. A commit containing an older candidate with superseded contents fails. Requiring tip equality would be simpler but would also discard the first case. Prefer cold operation if ancestry or current applicability is unavailable.

**1.3.** `W-CHECKPOINT-PARTIAL` **Proposed.** Treat acceptance as a result per ID. A reader must see a complete old or complete new record for an ID, or reject it. Require proved agreement before treating a pending duplicate as satisfied. Identify accepted, unchanged, failed, unresolved and outstanding IDs under protection. Preserve successful independent records. Do not infer completion of a set from the first record or retry all its effects from a failed summary.

**Check.** Record 11 advances, recording 12 fails and both pending entries remain. Validate 11 before crediting it. Reconcile 12 against any incumbent independently. One atomic transaction for every ID could simplify recovery at the cost of blocking valid independent progress. Require it if future progress actually depends on a common indivisible state.

## 2. Eligibility for reuse

**2.1.** `W-CHECKPOINT-CONTEXT` **Proposed.** For every class require valid content, confirmed origin, the same observation tree, permitted working lifetime, current authority for this subject, same observer ID and owner scope, applicable measurement edition, compatible controls and relevant source identity. Require current eligibility even when observer and owner names remain unchanged. Reject uncertain, duplicate, inconsistent or out-of-range evidence. A changed tree makes the old checkpoint ineligible for direct reuse. Keep unresolved obligations distinct from successful work on a new basis.

**Check.** A matching tree after a visibility change cannot grant access. A different tree after an unrelated observation also prevents direct reuse. A finer proof over all actual dependencies could avoid some of these cold starts if it accounted for shared dates, anchors, grants and definition changes.

**2.2.** `W-CHECKPOINT-CLASS` **Proposed.** Apply these additional tests to each proposed credit. Keep pins and private comparison evidence protected. Apply [the progress unit limits](02-Git-reconstruction-and-progress.md#3-reusable-progress).

| Record | Further evidence for the claimed use |
| --- | --- |
| Graph and closed census | Compatible head and tree, complete verified population, matching interval and private membership context with consistent public basis and member counts for each claimed channel |
| Stock snapshot or partial stock | Same applicable pin, tree, date, method, classifier, effective content settings, order and credited contributions. No dependence on a separate event comparison key unless used in its proof. |
| Partial flow | Exact closed membership under a compatible comparison identity and matching public basis, operation order, settings and contributions |
| Pending flow | A reminder scoped by ID, day and channel. Require a compatible population and opportunity history to credit its age. It supplies no measurements. |

A changed or absent private comparison identity prevents credit depending on that identity. Reconcile by separately established comparable evidence or [handle unproved renewal](../04-Evidence-preservation/06-Git-census-replacement-and-verification.md#3-lost-comparison-evidence). A new public basis alone proves no change of members.

**Check.** With the same valid stock tree and no surviving event comparison key, independently verified stock progress may remain usable. A matching commit count cannot recover the earlier completed flow indices. Dropping every class together is safe when their dependencies cannot be separated, but can otherwise waste usable stock work.

## 3. Optional hosted object

**3.1.** `W-CHECKPOINT-STORE` **Inherited.** Persistent hosted progress uses a dedicated private HTTPS object encrypted at rest with separate access, a stable protected membership key and conditional writes using entity tags. Restore precedes collection. Save only accepted progress after remote confirmation. Protect the object, working copies, credentials, store address and operational reports under their respective authority. Report restoration, admission and storage separately.

**Check.** Source access without the store grant permits no restore or save. An available store with no publication confirmation permits no advancement. No configured store still permits cold work.

**3.2.** `W-OBJECT-CONDITION` **Proposed.** Bind the exact protected object and representation to the authorized restore. Require enforcement of the stated condition at replacement. Limit the object to 64 MiB in either direction. A single unusable record invalidates that restored bundle. Validate each accepted record again for use. A changed endpoint or indeterminate validator cannot authorize a save.

| Observation | Credit and subsequent write permission |
| --- | --- |
| No configuration, denied access, unusable validator or unavailable service | Start cold. No upload on this basis. |
| Authenticated response with HTTP 404 | No progress credit. If creation is authorized, require the store to establish actual absence at creation. Concealed presence remains possible. |
| Empty or valid content with a strong current tag | Check records for reuse. Only replace when the selected representation still matches that tag. |
| Invalid or oversized content with a usable tag | No progress credit. A separately authorized repair can conditionally replace it from newly accepted evidence. |

Require an actual advancement before requesting a hosted save. Preserve any still-valid independent records in the authorized bundle. If their protection cannot be established, withhold replacement pending resolution. Withhold output that is empty, oversized, incompletely validated or mixed with unaccepted work.

**Check.** A competing creation after a 404 prevents create-only success. A changed tag prevents replacement even if the new bundle contains fewer records. Merging unexamined contents would retain more progress but could credit the wrong scope. An independently governed per-record store would justify narrower conflicts.

## 4. A separate write outcome

**4.1.** `W-OBJECT-OUTCOME` **Proposed.** Interpret a trustworthy successful conditional completion for the bound representation as saved or equivalently satisfied. Treat explicit conflicts, including 409 and 412, as reasons to stop that replacement. Distinguish withheld, unchanged, confirmed refusal, reported failure and unknown effect. On lost acknowledgment require a fresh authorized read and comparison of the whole intended representation before claiming current satisfaction. Apply the [uncertain retry conditions](05-Remote-publication-and-lost-replies.md#5-safe-continuation) to this object's own identity, validator and late effects. No branch success, conflict or rollback follows from this store outcome.

**Check.** An attempted save loses its response. A subsequent conflict alone cannot tell whether an earlier write succeeded. Finding the exact intended object establishes current satisfaction without attributing the operation. Finding the old representation again does not prove uninterrupted presence. A never-reused generation or trusted service history is needed if intervening changes matter. Start cold when the required evidence is unavailable.
