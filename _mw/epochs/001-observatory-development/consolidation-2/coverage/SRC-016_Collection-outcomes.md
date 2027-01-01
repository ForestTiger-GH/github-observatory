# What an attempt can establish

Use the [commitment resolver](SRC-011_Commitment-uses.md). Directory `05-Collection-outcomes/`. Interpret the R section keys at bc4f2a72. See [the resource and verification challenges](../verification/EVD-039_Operating-bounds-and-recovery.md) and [the admission challenges](../verification/EVD-040_Admission-and-continuation.md). Operating names identify inherited user roles. Configuration values used as proposals bind this target only. The exact CLI syntax, hosting setup, retry implementation, cache representation and work queue remain with their mechanism or external owners.

- C01 = `01-Collection-limits-and-deferral.md`
- C02 = `02-Git-reconstruction-and-progress.md`
- C03 = `03-Historical-verification-and-repair.md`
- C04 = `04-Collection-quality-and-candidate-admission.md`
- C05 = `05-Remote-publication-and-lost-replies.md`
- C06 = `06-Checkpoint-admission-and-reuse.md`
- C07 = `07-Operator-reports-and-delivery.md`

Use the named modes, time and budget profiles, historical family names, progress types and verification levels in the provisions as the exact covered variants. The local historical profile permits explicitly changed material limits. It does not silently widen access or the common request ceiling.

| Key | Input | Definition and check | Force | Grounds, decision and specific limit |
| --- | --- | --- | --- | --- |
| W-REGULAR-SCOPE | C1 | C01.1.1 | I | A42–43 O9–24 U115–122 R01.1. Normal repeats use P03 and M03. Text and optional pointers affect coverage. |
| W-RECOVERY-MODES | C1, C3 | C01.1.2 | I | O39–49 O66–83 O94–104 A49 U116–118 R01.1. Distinguish the three recovery sources and the narrow late views route. |
| W-REQUEST-BUDGET | C1 | C01.2.1 | P | O18 R01.2–3 H observatory.py 114–117 and 1364–1367, reconstruct.py 105–114, backfill.py 273–283. Use one conservative cap across paths over independent pools to bound total load. Vary if separately granted resources and cost justify. |
| W-REQUEST-OUTCOME | C1 | C01.2.2 | P | R01.3 EVD-009 H github_api.py 190–258. Hold denial and defective reads apart from transient attempts. Missing access prevents a deletion inference. |
| W-RETRY-BOUND | C1 | C01.2.3 | P | R01.3.2–5 H github_api.py 133–165, 219–240. Respect combined limits over the shorter applicable hint. Respect exhaustion after error responses. Suspend unknown scope. |
| W-TIME-ENVELOPE | C1 | C01.3.1 | P | R01.4 R02.5.4 EVD-024 §1. Preserve setup-charged envelopes over independent clocks. Stronger than relying on eventual hosted cancellation. Shorten on lower outer grants. |
| W-MATERIAL-ENVELOPE | C1 | C01.3.2 | P | R02.2 H materials.py 39–42 and 550–628, native_work.py 18–19, 35–59 and 150–158, reconstruct.py 105–114 and 944, backfill.py 141–166, 302–306. Limit the whole normal workspace even where H checks individual roots. Count fresh logical reads for predictability over assuming physical transfer. Revisit on pooled accounting evidence. |
| W-WORK-PRIORITY | C1 | C01.4.1 | P | R01.4.2–5 O24 H observatory.py 1184–1315. Preserve an opportunity for expiring buckets and recovery over a uniform per-ID time division. The internal order among equally eligible items can vary. |
| W-PENDING-AGE | C1, C7 | C01.4.2 | P | R01.4.4 H observatory.py 1315–1339. Count evidenced opportunities. Retain age uncertainty after progress loss. Seven is an operating choice with no prediction of throughput. |
| W-HISTORY-SELECTION | C2 | C02.1.1 | I | A49 O66–81 R02.1. Retain owner and public-only semantics. Catalog comparison requires authority. |
| W-HISTORY-FAMILIES | C2 | C02.1.2 | I | A49 A55 O76–81 R02.1.5 R03.4. Split stock and events. A changed census can require withdrawing old flow even where the H history-only route cannot do so. |
| W-PLAN-DOMAIN | C2 | C02.1.3 | P | R02.1.2–5 EVD-013. Recheck P01 identity and access under a frozen selection. Preserve original proof for a rename within the same ID. |
| W-HISTORY-INTENT | C2 | C02.2.1 | I | O64–92 R02.1.1–4 R02.3.4. Keep status offline and estimates separate from advancement. |
| W-PLAN-MATCH | C2 | C02.2.2 | P | R02.1–3 H reconstruct.py 669–916 and 1023–1089. Effective limits and content over nominal method. Reuse an equivalent pin only with matching obligations. |
| W-FRESH-MEASUREMENT | C2 | C02.2.3 | P | O79 R02.1 R02.4 E05.5 in WHAT. Protect deliberate repeats against automatic early return. A compatible prior calculation could serve a comparison job without establishing a fresh observation. |
| W-PROGRESS-SUBJECT | C2 | C02.3.1 | P | R02.2–3 EVD-024 §2. Element identity over accumulated counts. Discard incoherent credit before relying on the output. |
| W-PROGRESS-UNITS | C2 | C02.3.2 | P | R02.3 R02.5.3 EVD-024 §2. Separate tree prefix, closed flow and verification. Multiple disjoint contributions must be independently identifiable. |
| W-INTERVAL-CAP | C1, C2 | C02.4.1 | I | O39–48 R02.5.4–6. Keep ceiling, verification and explicit single-day gaps. |
| W-INTERVAL-ACCOUNT | C2 | C02.4.2 | P | R02.5.5–6 H backfill.py 230–272, 359–365. Permit census-only admission. No forced bisection where time is exhausted. An unchanged proposal leaves a distinct comparison job. |
| W-GIT-VERIFICATION | C2 | C03.1.1 | I | A49 O83–92 U118 R02.5. H verify.py 745–792 EVD-048. Keep the requested local JSON report separate from the full receipt required even on a previously sampled scope. |
| W-VERIFIER-SCOPE | C2 | C03.1.2 | P | R02.5.1–3 H verify.py 155–171 and 489–637. Derive membership and affected results on another path over checking only agreement among stored totals. Require stronger independence if shared-rule defects threaten reliance. |
| W-COMPARISON-LEVEL | C2 | C03.1.3 | P | R02.5.1 H verify.py 464–465, 574–620. Retain reproducible material probes. The exact sample algorithm can change with the verifier edition. The full obligation is invariant. |
| W-VERIFIED-ABSENCE | C2 | C03.2.1 | P | R02.5.2 R03.4.3 EVD-013. Require each claimed reader zero over the cheaper census match. Weaken only if the public meaning itself changes. |
| W-RECEIPT-BOUNDARY | C2, C4 | C03.2.2 | P | R02.5.3 R03.4.1 H publish.py 908–944. Bind actual limits, object and scope. No positive receipt for the unverified interval. |
| W-ARCHIVE-REQUEST | C3 | C03.3.1 | I | A49 O94–104 S71 U117–122 R01.1 R03.4.4. Use E07 constraints and the approved edition. Recovery has no live acquisition privilege. |
| W-ARCHIVE-EFFECT | C3, C5 | C03.3.2 | P | R03.4.4 O100–104 H metadata_archive.py 225–289 and publish.py 1158–1180, 1254–1271. Retain ID filters across the effect even where H publication exposes dates only. |
| W-REPAIR-DOMAIN | C2, C3, C5 | C03.4.1 | P | R03.4.2–4 EVD-011 EVD-013 EVD-038. Require the exact dependency domain. Preserve neighboring support over a filename-only check and distinguish permissible carry. |
| W-COLLECTION-EXIT | C4 | C04.1.1 | I | O118–126 A55 R03.1. Preserve all five meanings and exclude 2 from admission. No local outcome supplies publication success. |
| W-QUALITY-ORDER | C4 | C04.1.2 | P | R03.1 R01.4 H observatory.py 386–460, 1283–1335, 1479–1511, 1559–1570. Protect actual daily coverage over process completion. Makes an unresolved target omission required, unlike an omission unaccompanied by a recorded issue at H. Missing comparison history cannot suppress a possible escalation. |
| W-CANDIDATE-CONTENTS | C4 | C04.2.1 | I | A55 S138 O106–126 R03.2. Validate permitted paths and actual archive with separate grants. A latest-partition check has narrower scope. |
| W-MANIFEST | C4 | C04.2.2 | P | R03.2.1–3 R03.4.1 H publish.py 296–414, 908–944. Retain identity equality, scope and governing editions even where H syntax admits unequal IDs. No schema equivalence by digest alone. |
| W-SOURCE-CORRESPONDENCE | C4 | C04.3.1 | P | R03.2.3–4 EVD-020. Bind the transient result at selection over the weaker later date predicate. Reconsider proof lifetime if an authorized independently verifiable witness exists. |
| W-ADMISSION-SCOPE | C4, C3 | C04.3.2 | P | A55 S138 R03.2–4 EVD-011. Preserve independent families while checking every affected date and representation against the operation grant. |
| W-PREPARED-RETRY | C4, C5 | C04.4.1 | P | R03.2.2 H publish.py 398–414, 695–729. Distinguish a prepared child from a journal entry. Reuse only with proven correspondence. |
| W-PUBLICATION-UNIT | C5 | C05.1.1 | I | A55 S138 O39–46 O126 R03.3–4. One data effect per package and a shared queue. Preserve separate admissions. |
| W-EXPECTED-TIP | C5 | C05.1.2 | P | R03.3.2 R03.4.5 H publish.py 805–823, 1138–1155. Close the ancestor rewind case on every route. An exact parent condition still cannot prove absence of intervening changes. |
| W-BASE-COMPATIBILITY | C5 | C05.2.1 | P | R03.3.1–3 EVD-011. Check semantics including changes outside H BASE_DEPENDENCIES. Permit a harmless advance with proof, refuse uncertain dependencies. |
| W-REAPPLICATION | C5 | C05.2.2 | P | R03.3.2–3 R04.3.3 EVD-011. Extend one bounded reassessment to verified historical work with fresh receipt when needed. No automatic replay on ambiguity. |
| W-CONFLICT-GROUP | C5 | C05.3.1 | P | S138 R03.4.1–4 EVD-011 EVD-038. Logical coupling over file or row boundaries. Reassess whenever evidence gets another consumer or shared form. |
| W-THREE-VERSIONS | C5 | C05.3.2 | P | R03.4.1–4 H publish.py 952–1141. Include provenance and clocks. Additional scope must be checked anew on conflict. |
| W-REMOTE-WITNESS | C5 | C05.4.1 | P | R04.1–2 RESE-001. State each supported use of a later branch read. A trusted attributable record can settle a stronger claim. |
| W-RECONCILED-CORRECTION | C5 | C05.4.2 | P | R04.3 EVD-020. The original acquisition and current resulting pair have different witnesses. Retain both checks until a durable equivalent binds them. |
| W-POST-UNCERTAINTY | C5, C6 | C05.5.1 | P | R04.2–3 R04.5 RESE-001. Withhold conflicting effects pending reconciliation, allow proved equivalent retries under existing limits. Extend to independent object outcomes using the object's condition. |
| W-CHECKPOINT-ROLE | C6 | C06.1.1 | I | S140 A55 O128–134 R04.4. Confirmed commit and observation tree with separate protected state. No statistical substitution. |
| W-CHECKPOINT-ACCEPTANCE | C6 | C06.1.2 | P | R04.1.3 R04.4.1–4 EVD-011. Admit independently proved continued applicability over the stricter immediate equality check. Withhold on stale or unproved effect. |
| W-CHECKPOINT-PARTIAL | C6 | C06.1.3 | P | R04.4.2 EVD-011 H state.py 307–345. Per-ID acceptance over a fictitious common transaction. Require coherent bundled output separately. |
| W-CHECKPOINT-CONTEXT | C6 | C06.2.1 | P | S140 R04.4.3–4 H observatory.py 1519–1535. Add actual eligibility and definitions to the same-tree and scope requirement. |
| W-CHECKPOINT-CLASS | C6 | C06.2.2 | P | O79 S140 R04.4.3 R02.3 EVD-024. Separate queue, private identity, stock and attributed operations. Stronger than returning all fields on a key match. |
| W-CHECKPOINT-STORE | C6 | C06.3.1 | I | S140 O128–134 R04.5. Dedicated protected object and conditional update. No live storage assumptions verified. |
| W-OBJECT-CONDITION | C6 | C06.3.2 | P | R04.5.1 H state.py 392–458. Preserve the observed strong condition, current permissions and independent records. Require actual absence on create. Reassess the cap on authorized size evidence. |
| W-OBJECT-OUTCOME | C6 | C06.4.1 | P | R04.5.2–4 RESE-001. Treat uncertain object writes independently. A later exact read can settle the representation without proving attribution. |
| W-OPERATOR-RESULTS | C7 | C07.1.1 | I | A53 A55 O48–60 O126–134 R03.1 R03.4.6. Report limited coverage even after data admission. |
| W-ATTEMPT-REPORT | C7 | C07.1.2 | P | R03.1 R02.5.6 H publish.py 1191–1244, backfill.py 359–411. Require an effective result for a favorable joint status. Preserve historical budget stops as distinct. |
| W-OPERATING-COUNTS | C7 | C07.2.1 | P | O24 O49–58 R03.1 R05.3 EVD-019. Protect distinct coverage against attempt counts and overlaps. A single counter suffices only at a proved common grain. |
| W-RECOVERY-ACTION | C7 | C07.2.2 | P | O24 O46–60 R01.1 R02.5. Qualify the next action by actual recoverability. Acceptance of an intrinsic limit is narrow. |
| W-HISTORICAL-EVENTS | C7 | C07.3.1 | I | O48–60 A53 R05.3.4–5. H backfill_diagnostics.py 329, 379–381 EVD-048. Retain the JSON event stream and Actions summary at the permitted scope with protected detail held back. |
| W-REPORT-FAILURE | C7 | C07.3.2 | P | R05.3.3–5 H backfill_diagnostics.py 208–391 EVD-019. Extend meaningful scope validation to extra fields, combinations and error reporting. |
| W-DASHBOARD-DELIVERY | C7, D6 | C07.4.1 | I | O26–35 L29 R03.5.1 H collect.yml 80–84, 116–119 EVD-048. Preserve the final automatic daily attempt after uncancelled successful publication. The display has its own outcome. |
| W-DELIVERY-EDITION | C7, D6 | C07.4.2 | P | R03.5.2 R05.4. Require the actual reading and release boundary. Authority for a later display does not derive from data publication. |
| W-REFRESH-ELIGIBILITY | C7, D6 | C07.4.3 | P | O28 O116–126 L29 R03.5 H publish.py 1241–1243 EVD-048. Include effective no-change cases. Preserve the attempt when only ancillary reporting or checkpoint work fails. |
| W-LOCAL-PREVIEW | C7, D6 | C07.4.4 | I | O28–35 Q08.1 H render_readme.py 184–206 EVD-048. Retain separate preview and checkout updates without measured-source credentials. |
