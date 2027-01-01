# Reconciling a repeat traversal and a changed description

A renamed repository can be present in two scans of a day, appear under the first spelling in discovery, and acquire a later catalog spelling. The candidate makes membership and the descriptive pair separate decisions. Each decision starts from one checked archive edition. It produces a local proposal.

1. Establish which members may receive more work.
2. Decide whether a live result can supersede an earlier witness.
3. Revise the catalog and dated history together.
4. Insert an archived change without giving it a live clock.

## 1. Fix the day's population

**1.1.** `H-ROSTER-REPEAT` **FIXED.** Realize [W-REPEAT-ROSTER](../../02-What/02-Repository-population/01-Repository-identity-and-discovery.md#3-what-survives-another-attempt), [W-PARTIAL-ROSTER](../../02-What/02-Repository-population/01-Repository-identity-and-discovery.md#3-what-survives-another-attempt) and [W-PRESENCE](../../02-What/02-Repository-population/01-Repository-identity-and-discovery.md#3-what-survives-another-attempt) at [H-SCAN-HANDOFF](../02-Source-acquisition/02-Discovery-pages-and-membership-proof.md#4-continue-after-a-partial-or-changed-scan). Read the day D, observer and permission scope, control, individual sightings and any claims relying on them. Validate the existing count against distinct positives. A recorded negative requires its own absence proof in a complete traversal. A corrupt control, incompatible scope or unsupported negative blocks the affected decision. Retain the previous edition for investigation. Do not repair it with a new count.

For a compatible input let P be the set of old positive IDs and N the IDs from a fresh complete [H-SCAN-PROOF](../02-Source-acquisition/02-Discovery-pages-and-membership-proof.md#3-issue-a-discovery-result). Select by ID, preserving the label as it was recorded.

| Existing evidence | Incoming | Change and permitted normal work |
| --- | --- | --- |
| Any | Failed or incomplete | Preserve old sightings. Record an appropriate limitation if needed. No work set. |
| Complete | Complete | Keep the old control, count, acquisition and membership labels. Report P minus N and N minus P. Work only on the intersection. |
| No complete roster | Complete with P contained in N | Require compatible identity, exposure, earlier positives and all dependent evidence. Establish N with its actual control and labels on success. Use N. |
| No complete roster | Complete missing a prior positive or conflicting with evidence | Hold the change. No work dependent on the new set. |

When settling an earlier partial day preserve the independently admitted evidence and its provenance. A displaced spelling on an existing row must not rewrite earlier claims. If the required new membership and a protected prior sighting cannot be represented together, report a conflict. An empty complete membership fixes an empty work set on every normal repeat. An ID in the permitted set still needs effective access before every source request. Check the decision again if another writer establishes the first complete result. Apply [H-COHORT-READ](06-State-selection-and-correction-survival.md#3-determine-shared-support) before allowing any edit of a roster supporting a shared confirmation.

**Check.** For P = {11,12} complete and N = {12,13}, report 11 missing and 13 new. Only 12 can proceed, with its old membership label even if the new lookup requires a different spelling. If P was partial the same N cannot settle it. A union would give a stable-looking count of three but neither complete traversal supports it. A current inventory requires a separately scoped scan.

## 2. Compare the latest and dated witnesses

**2.1.** `H-DESCRIPTION-GATE` **FIXED.** Realize [W-DESCRIPTION-ORDER](../../02-What/02-Repository-population/02-Descriptive-state-and-order.md#2-one-decision-for-a-live-update) and [W-DESCRIPTION-REPAIR](../../02-What/02-Repository-population/02-Descriptive-state-and-order.md#3-archived-descriptions) for each proposed live vector from [H-DESCRIPTIVE-INPUT](../02-Source-acquisition/03-Descriptions-counters-and-language-responses.md#2-construct-the-descriptive-candidate). Require the ID in the work set of [H-ROSTER-REPEAT](01-Discovery-repeats-and-catalog-revisions.md#1-fix-the-days-population). Use [H-RECEIPT-ORDER](../01-Run-control/03-Attempt-time-and-receipt-order.md#3-admit-a-clock) with a direct receipt after D. Read the latest catalog vector, the final dated change across years and any point on D. Test all of the following before staging either file.

1. No later completed normal roster includes the ID. There is no later dated description. An existing archived point on D cannot be overwritten by a live one.
2. Where both catalog and terminal history exist their six descriptive values agree exactly. Do not assume their observation times are identical. A contradiction or missing required ordering proof goes to explicit reconciliation. Neither a newer label nor a later completion of the job can fix the inconsistency.
3. Compare with every relevant witness. For a prior proxy require a strictly later reporting day, a preceding proxy and independent evidence that the archived observation existed before this receipt. With only a run start leave order unresolved. With a direct observation compare the retained UTC seconds. Use the maximum comparable witness as the lower bound.
4. Retain the prior data on stale input. Require strict advance for change. A different value tied with a retained observation is a conflict. If unresolved competing proposals tie before admission, accept neither. A single later qualified result can settle these proposals against a consistent baseline. It cannot settle contradictory stored views. A proved repetition of the same acquisition has no effect on existing records.

Keep other independent measurements available. Report a limitation when the description is held. An order by label or completion would be deterministic but would establish no acquisition precedence. Reconsider only with independently evidenced order preserved through storage.

**Check.** Catalog a at 12 and terminal a at 10 reject b at 11. Catalog a and terminal b cannot be repaired by c at 13 alone. A later receipt than a proxy at 10 also fails when the archived run could still have observed the value after that receipt.

## 3. Apply a live decision

**3.1.** `H-DESCRIPTION-WRITE` **FIXED.** Realize [W-DESCRIPTION-WITNESS](../../02-What/02-Repository-population/02-Descriptive-state-and-order.md#2-one-decision-for-a-live-update), [W-DESCRIPTION-PAIR](../../02-What/02-Repository-population/02-Descriptive-state-and-order.md#2-one-decision-for-a-live-update) and [W-LABEL-TIME](../../02-What/02-Repository-population/02-Descriptive-state-and-order.md#1-three-questions-about-a-repository) after [H-DESCRIPTION-GATE](01-Discovery-repeats-and-catalog-revisions.md#2-compare-the-latest-and-dated-witnesses). Apply [H-ACT-GRANT](../01-Run-control/02-Authority-and-workspace-isolation.md#1-rights-at-the-point-of-use) and [H-RECIPIENT-TEST](../01-Run-control/02-Authority-and-workspace-isolation.md#4-exposure-after-combination) to the new information, including a change in timing alone. Bind the latest row and the dated change to one logical decision. Compare all fields, preserving case, empty text and the difference between a false flag and an unknown one.

- On a first qualified description create the catalog row and the first live dated point. If only a catalog row exists and agrees, establish the first supported date from the live witness even though the value did not change. Never derive that date from the catalog alone.
- On change replace the catalog and establish or revise the single live point on D. Use the incoming values and direct receipt on both. Retain a same-day revision even on a return to the preceding day's value.
- On a strictly later identical observation update just the catalog clock and basis if the history already has a dated predecessor. With a missing catalog and a matching dated witness establish the catalog on admissible live evidence. Do not add a dated point just to show a repeated sighting.
- Read the proposed pair back through [H-METADATA-FILES](03-Archive-files-and-logical-records.md#4-resolve-descriptive-files). Require matching terminal vectors, the exact new clock where due, unchanged earlier points and unchanged observation labels. Withhold both edits on a failed check or missing permission. Reconstruct from the original edition after interruption. Never rely on a half-written pair.

**Check.** Begin with a at 10. Another a at 12 leaves the dated witness at 10. A delayed b at 11 cannot displace it. A b at 13 followed by a at 14 on D leaves one a at 14 there and a matching catalog. The older edition can still show b. Writing only on value changes would reduce disclosure of activity but allow the delayed b. Use an alternative protected witness only if it preserves ordering through restart and concurrent publication under an accepted disclosure rule.

## 4. Restore a missing historical point

**4.1.** `H-ARCHIVED-DESCRIPTION` **FIXED.** Realize [W-DESCRIPTION-ORIGIN](../../02-What/02-Repository-population/02-Descriptive-state-and-order.md#3-archived-descriptions) and [W-DESCRIPTION-REPAIR](../../02-What/02-Repository-population/02-Descriptive-state-and-order.md#3-archived-descriptions) on a verified preserved input. Require the stable ID, original day, exact source revision and supported proxy. Compare with the predecessor, any same-day record, the next change and terminal catalog agreement. Require proof of the missing dated observation and the change it represents. A same-day match creates no second point. A conflict stays unresolved. Preserve later points even if the restored evidence makes their values look redundant. Never change the catalog, use the restoration time, convert unknown flags to false or infer the instant of a rename.

Stage only the permitted insertion. Read back the entire affected dated sequence and check that any changed as-of answers are confined to the supported interval until the next point. Require terminal agreement with an existing catalog. On a conflict hold the insertion and identify the gap and competing evidence. A broader rewrite could produce a shorter sequence but needs explicit authority and evidence for the displaced observations.

**Check.** A verified December b between an earlier a and a January c restores b up to the day before c. January and the catalog c remain untouched. Remove the January point and keep the catalog c. An insertion that would make b terminal must wait for reconciliation.
