# What a query can return

Use the [commitment resolver](SRC-011_Commitment-uses.md). Directory `06-Reader-results/`. In the definition column Q refers to a local WHAT article. In the grounds column Q and V section numbers refer to Science at bc4f2a72. See [the scope and mapping challenge](../verification/EVD-041_Profiles-and-selection.md) and [the comparison and pricing tests](../verification/EVD-042_Comparison-and-price-conditions.md).

- Q01 = `01-Repository-profiles-and-selection.md`
- Q02 = `02-State-selection-and-freshness.md`
- Q03 = `03-Statistical-reduction-and-coverage.md`
- Q04 = `04-Portfolio-and-material-mappings.md`
- Q05 = `05-Comparable-periods-and-matched-rates.md`
- Q06 = `06-Attribution-delays-and-unavailable-answers.md`
- Q07 = `07-Git-work-and-conditional-estimates.md`
- Q08 = `08-Request-pricing-and-accounting.md`

Resolve individual metric uses through [the measurement partition](SRC-014_Measured-quantities.md) by exact metric name, including the reduction, channel grain, unit, status, valid source and governing control. For Q04 use the exact cited selectors, sector, project, cohort and material view codes. Resolve the file type table by the literal type in the first column with its two dependent labels. A change to a mapping affects all readings using its edition. Repository members themselves are versioned inputs, outside the definition of a group operation.

| Key | Input | Definition and check | Force | Grounds, decision and specific limit |
| --- | --- | --- | --- | --- |
| W-PROFILE | Q1 | Q01.1.1 | I | A3–34 F1–20 U107–109 Q01.1. One offline ID with distinct profile questions and visibility conditions. The worked example gives the type of reading, without making one ID mandatory. |
| W-READ-EDITION | Q1, Q4 | Q01.1.2 | P | Q01.1.3 Q02.1 EVD-015. Bind measurement and separately loaded grouping inputs. Reuse an invariant cache only across proved equivalent readings. |
| W-PYTHON-READ | Q2, Q3 | Q01.1.3 | I | F34–66 A20–28 Q02.3 Q03.1 EVD-048. H analytics.py 26–65, 483–491, 675–697. Preserve the offline Python consumer, documented operations, fields and scope semantics. Example values and internal classes remain free. |
| W-READ-BOUNDS | Q1, Q3 | Q01.2.1 | P | Q02.1.1 H analytics.py 87–146 and 483–535. Preserve a whole requested calendar domain including gaps over a list of present files. |
| W-DAILY-POPULATION | Q1 | Q01.2.2 | I | F18–20 S28 Q01.2 O01.4. The implicit observation set belongs to that day's discovery. |
| W-EXPLICIT-POPULATION | Q1 | Q01.2.3 | I | F18–20 S122 Q01.2 Q02.1.2. Keep fixed IDs and deduplication separate from a changing roster. No invented amounts on earlier dates. |
| W-ELIGIBLE-SET | Q1, Q4 | Q01.3.1 | P | Q01.2.4 Q02.5 H analytics.py 565–611. Preserve known contributions with unknown outer support. A warning is outside measured subjects. |
| W-EMPTY-SELECTION | Q1, Q3 | Q01.3.2 | P | Q02.5.2 EVD-015. Protect the native result type over unconditional empty numeric aggregation. Retain the identity for a proved empty sum. |
| W-COMMON-POPULATION | Q1, Q5 | Q01.4.1 | P | Q01.2 Q03.1 EVD-004. Support different population questions explicitly. Survivor scope cannot stand for portfolio growth. |
| W-QUERY-SOURCE | Q2 | Q02.1.1 | I | A32 F22–30 S55 S136 Q02.2. Apply whole-vector selection for one evidence source. |
| W-QUERY-SOURCE-ERROR | Q2, Q3 | Q02.1.2 | P | Q02.1–2 EVD-015 H analytics.py 517–558. Distinguish invalid source from missing data. Applies to a carried instant as well. Reconsider if another provider timeline is independently supported. |
| W-CONFIRMED-READ | Q2 | Q02.2.1 | I | S55 S136 F26–28 Q02.2. Confirmed block or applicable confirmation. Completeness of the confirmation cannot upgrade the measure. |
| W-LAST-KNOWN-READ | Q2 | Q02.2.2 | I | F27 S136 Q02.2.1–2. Explicit single-date permission. A partial family defeats per-field fallback. |
| W-STATE-ORIGIN | Q2 | Q02.2.3 | P | Q02.2 O03.3 EVD-008 EVD-038. H analytics.py 462–480, 657–660 EVD-048. Keep state_day as body date while preserving the last supported confirmation time over the direct-anchor shortcut. Reopen on correction of a gap, anchor or clock. |
| W-INTERVAL-STOCK | Q2 | Q02.3.1 | I | F28–30 Q02.2.3–4. Select once per ID within a confirmed interval only. |
| W-INTERVAL-CHOICE | Q2, Q1 | Q02.3.2 | P | Q02.2.2–4 H analytics.py 458–480 and 661–672. A potential unverified earlier member can defeat the extreme even when the known scopes supply amounts. Fixed selection can remove that uncertainty. |
| W-READ-WATERMARK | Q2, Q3 | Q02.4.1 | I | A33 S122–124 Q02.3. Admit only matching membership and threshold evidence. Reject stock and older event measures. |
| W-VERIFICATION-DISCLOSURE | Q2, Q3 | Q02.4.2 | P | Q02.3 F66 H analytics.py 327–360, 582–585. Report actual applicable verification even where H need not load refresh ranges for an unfiltered call. |
| W-STATISTICAL-OPERATION | Q3 | Q03.1.1 | I | A54 F30–68 S83–88 Q02.1. Retain grain-specific operators including path-days and one-item selection. See M01 for the exhaustive members. |
| W-OPERATION-ERROR | Q3 | Q03.1.2 | P | Q02.1.2 H analytics.py 180–203 and 539–564. Prevent membership drift from changing a valid operator. Reassess on a named new measure or reducer. |
| W-ITEM-READ | Q3 | Q03.1.3 | P | Q02.1.3 M04 in WHAT H analytics.py 675–697. Deterministic presentation with absent ranks preserved. Distribution stays separately controlled. |
| W-QUERY-GRAIN | Q3 | Q03.2.1 | I | A54 S83–88 Q02.3–4. Select independent total or supported detail once. No unsupported zeros for an incomplete wider scope. |
| W-SCOPE-RESULT | Q3 | Q03.2.2 | P | F62–66 Q02.5.1. Preserve all supported fields, evidence limits and failure locations over a single aggregate. Compact expansion must be lossless for this job. |
| W-QUERY-COUNTS | Q3 | Q03.3.1 | I | F62–66 Q02.5.1 E01.2. Distinguish amount supplier count from completeness and control denominators. |
| W-RESULT-FIELDS | Q3 | Q03.3.2 | P | F62–66 Q02.5 H analytics.py 27–67, 435–455. Preserve native types for all qualified values. The named fields do not authorize arithmetic. |
| W-TRAFFIC-DOMAIN | Q1, Q3, M3 | Q03.3.3 | P | S28 S110–118 F62–66 Q01.2 H analytics.py 596–617. Admission of an exclusion controls the offline denominator. The request boundary alone cannot remove a selected day. |
| W-AGGREGATE-STATUS | Q3 | Q03.4.1 | P | Q02.5 EVD-015. Keep carried and mixed populations distinct. Unknown membership can defeat a homogeneous status among known members. |
| W-RESULT-REFUSAL | Q3 | Q03.4.2 | P | Q02.5.3 A31–34. Protect the original request against silent scope reduction. Separate an authorized narrower result. |
| W-PRIMARY-SECTOR | Q4 | Q04.1.1 | I | A56 S130 L31–34 Q01.3.3. Bind the seven H repository_groups.json sectors with fallback and explicit unassigned state. L33 retains the final position of Others on every edit. |
| W-COHORT-UNION | Q4 | Q04.1.2 | I | S130 L35–44 F60 Q01.3. Bind all five H project and cohort IDs. Membership grants no visibility. |
| W-VIEW-CANDIDACY | Q4 | Q04.1.3 | P | Q01.3.5 L44 H repository_groups.json 92–118. Keep three views as questions requiring evidence rather than inferred classifications. Revisit with actual supporting measurements. |
| W-MAPPING-EDITION | Q4 | Q04.2.1 | I | A56 S100 S130 L17–29 G05.2 Q01.4. An analytical regrouping alone leaves observations unchanged. |
| W-MAPPING-INPUT | Q4 | Q04.2.2 | P | Q01.4.2 H portfolio.py 88–192. EVD-048. Use distinct labels over resolving a conflict by order. Hold only the dependent view when a graphical defect can be isolated. Reject the entire affected mapping if identity becomes ambiguous. The user seeking an effective date needs another premise. |
| W-READ-MAPPINGS | Q4 | Q04.3.1 | P | L21–25 Q02.4.2. Fix the two concrete 112-entry reference maps at H for reproduction with independently changeable versions. Hold unresolved labels apart from none. |
| W-ROLE-GROUP | Q4 | Q04.3.2 | I | S130 F60 Q02.4.3. Data combines two assigned roles, provider items use their own spelling. |
| W-FILTER-VALIDITY | Q4, Q3 | Q04.4.1 | P | Q02.4.1–3 EVD-015. Reject misspelled controlled categories and contradictions over the permissive literal empty match. Provider labels stay open. |
| W-RESOLVED-READ | Q4, Q3 | Q04.4.2 | P | Q02.4.4 G05.2 H analytics.py 246–304. Carry compatible classification uncertainty over implicit exclusion. Reject a self-contradictory request for an unresolved category as resolved. |
| W-COMPARISON-BASIS | Q5, Q1 | Q05.1.1 | P | Q03.1 EVD-025. Equal closed spans isolate length. Overlapping windows answer a rolling question. Revisit for known differing exposure. |
| W-CHANGE | Q5 | Q05.1.2 | P | Q03.1–2. Preserve direction only if identified, unlike change of incomplete subtotals. Narrow the bounds only on new evidence or constraints. |
| W-ACTIVE-SET | Q5 | Q05.2.1 | P | Q03.1 V04.4. Choose positive commits for broad participation. An operation criterion would exclude empty commits and answers a different job. |
| W-ACTIVITY-STREAK | Q5 | Q05.2.2 | P | Q03.1.3. Preserve both limits rather than choosing an imputation. Revisit if an external constraint links the missing days. |
| W-MATCHED-VOLUME | Q5, Q3 | Q05.3.1 | P | Q03.2 EVD-025 §2. Prefer common support over the larger available side. A creation-specific measure can relax the pairing with explicit proof. |
| W-POOLED-RATE | Q5, Q3 | Q05.3.2 | P | Q03.4.1 EVD-042. A pooled volume ratio keeps even measured events on zero-denominator dates. For an average member require a distinct positive exposure selection. |
| W-COMPOSITION | Q5, Q4 | Q05.4.1 | P | Q03.3–4 Q01.3. Preserve residuals over renormalization on visible entries. Separate the returned mass if the larger denominator is unknown. |
| W-CONCENTRATION | Q5 | Q05.4.2 | P | Q03.3. Select positive-count entropy to keep zero padding invariant. A capacity comparison might normalize by all eligible members instead. Recompute from underlying contributions. |
| W-UNSUPPORTED-INFERENCE | Q5, B1, B5 | Q06.1.1 | I | A34 A47 Q03.4 Q04.1. Absent joins and private evidence constrain mixed-event assertions, even with exact operation counts. |
| W-ATTRIBUTION-SCOPE | Q5, Q6 | Q06.1.2 | P | Q03.4.2–4 V01.4. Preserve feasible bounds where a point needs absent joint evidence. Revisit on sufficient linkage and permission. |
| W-COHORT-OUTCOME | Q5 | Q06.2.1 | P | Q04.1–2 X01. Preserve the observed volume question over an unsupported probability. No intake of lifecycle events under this authority. |
| W-DELIVERY-EVIDENCE | Q5 | Q06.2.2 | P | Q04.2.3–5 X01. A logical result can obscure failures. No service metric until the relevant identities, effects and eligible transitions are known. |
| W-DURATION-EVIDENCE | Q5 | Q06.3.1 | P | Q04.3 X02. Keep only the defensible bin when exact pooling is impossible. No new archive of durations. |
| W-HEALTH-EVIDENCE | Q5, C7 | Q06.3.2 | P | Q04.4.3–4 X02. Require evidence through cutoff over last visible success. Reopen for sufficient operational records within their grants. |
| W-INVENTORY-LIMIT | Q5, B5 | Q06.3.3 | P | Q04.4.1–2 Q04.4.5 QST-001 D2. Preserve the inventory's scope over unsupported utilization claims. A new measurement needs an authority decision. |
| W-WORK-EVIDENCE | Q6, B1, B2, B5 | Q07.1.1 | I | A34 A45–48 V01.1 V01.4. Preserve the collector boundary. No attribution, employee history, paths or prompts from observed counts. |
| W-WORK-POPULATION | Q6 | Q07.1.2 | P | V01.2–4 V04.3. Use a deliberately broad ordinary channel with explicit losses. An evidenced subset would displace full attribution for questions of origin. |
| W-REFERENCE-INPUT | Q6 | Q07.2.1 | P | V02.1–3. Supply the reference basis and vectors or decline the identified charge. Full source and local windows remain distinct possible inputs. No request generation from the archive. |
| W-REFERENCE-ALLOCATION | Q6 | Q07.2.2 | P | V02.1 V02.3–4. Five purposes P R C S O. First-byte assignment conserves joined counts. Independent field encodings need a distinct representation. Preserve unallocable shared costs. |
| W-SIZE-SCENARIO | Q6 | Q07.3.1 | P | V01.3 V04.2–3. Half and quarter equivalents retain gross reversals. Material coverage and mixed origin limit both. Prefer demonstrated quantities if separately available. |
| W-EVENT-SCENARIO | Q6 | Q07.3.2 | P | V04.1–3. Event fallback preserves the packaging question at the cost of equal weight for unequal edits. No extrapolation across missing coverage. |
| W-SCENARIO-REVISION | Q6, Q5 | Q07.4.1 | P | V04.3–4 V01.2. Separate release history from corrected comparison. No new economics panel. Conditional allocations need a conserving crosswalk and paired denominators. |
| W-PRICE-DATE | Q6 | Q08.1.1 | P | V03.1 V05.1–2 RSL-016 V4. The four periods preserve the reported convention on a closed edition. Do not select by API chronology. Reopen for extended attribution dates. |
| W-CHARGE-CLASSES | Q6 | Q08.2.1 | P | V03.2–3. Keep U H W30 W12 Y with total input I. Explicit ordinary-only cases are alternatives to assumptions of cache entitlement. Missing counters restrict identification. |
| W-REQUEST-BAND | Q6 | Q08.2.2 | P | V03.2 V05.2. Numerical contract C S A by short and long. Applying the premium just to excess loses the stated whole-request effect. Reopen on different service units. |
| W-PRICE-IDENTIFICATION | Q6 | Q08.3.1 | P | V03.3. Retain the answer invariant to unknown splits when proved, otherwise only conditional results. Avoid universal refusal when all feasible requests stay short. |
| W-REPRICING | Q6 | Q08.3.2 | P | V03.4 V05.1. Compare fixed vectors to isolate price over extrapolating one scalar change to other models. The historical basket illustrates that test and creates no permanent tariff series. |
| W-FUNDING | Q6 | Q08.4.1 | P | V05.3 Q04.4.1 V01.1. No inference from purchased to included use or paid currency. Reassessment requires applicable account and charge facts. No billing feature. |
| W-TASK-COST | Q6 | Q08.4.2 | P | V06.1–3. Matched accepted denominator and all attempts over success-only cost. Retain an attempted-task comparison for that separate question. No benchmark calibration from Git. |
| W-EFFORT-LIMIT | Q6 | Q08.4.3 | P | V01.4 V06.2–3. Preserve time and charge boundaries over a labor equivalent inferred from elapsed time. Only matched workload and accounting evidence can change this limit. |
