# What a query can return

Use the [commitment resolver](SRC-011_Commitment-uses.md). Directory `06-Reader-results/`. In the definition column Q refers to a local WHAT article. In the grounds column Q and V section numbers refer to Science at bc4f2a72. See [the scope and mapping challenge](../verification/EVD-041_Profiles-and-selection.md).

- Q01 = `01-Repository-profiles-and-selection.md`
- Q02 = `02-State-selection-and-freshness.md`
- Q03 = `03-Statistical-reduction-and-coverage.md`
- Q04 = `04-Portfolio-and-material-mappings.md`

Resolve individual metric uses through [the measurement partition](SRC-014_Measured-quantities.md) by exact metric name, including the reduction, channel grain, unit, status, valid source and governing control. For Q04 use the exact cited selectors, sector, project, cohort and material view codes. Resolve the file type table by the literal type in the first column with its two dependent labels. A change to a mapping affects all readings using its edition. Repository members themselves are versioned inputs, outside the definition of a group operation.

| Key | Input | Definition and check | Force | Grounds, decision and specific limit |
| --- | --- | --- | --- | --- |
| W-PROFILE | Q1 | Q01.1.1 | I | A3–34 F1–20 U107–109 Q01.1. One offline ID with distinct profile questions and visibility conditions. The worked example gives the type of reading, without making one ID mandatory. |
| W-READ-EDITION | Q1, Q4 | Q01.1.2 | P | Q01.1.3 Q02.1 EVD-015. Bind measurement and separately loaded grouping inputs. Reuse an invariant cache only across proved equivalent readings. |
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
| W-STATE-ORIGIN | Q2 | Q02.2.3 | P | Q02.2 O03.3 EVD-008 EVD-038. Preserve the last supported confirmation time over the direct-anchor shortcut. Reopen on correction of a gap, anchor or clock. |
| W-INTERVAL-STOCK | Q2 | Q02.3.1 | I | F28–30 Q02.2.3–4. Select once per ID within a confirmed interval only. |
| W-INTERVAL-CHOICE | Q2, Q1 | Q02.3.2 | P | Q02.2.2–4 H analytics.py 458–480 and 661–672. A potential unverified earlier member can defeat the extreme even when the known scopes supply amounts. Fixed selection can remove that uncertainty. |
| W-READ-WATERMARK | Q2, Q3 | Q02.4.1 | I | A33 S122–124 Q02.3. Admit only matching membership and threshold evidence. Reject stock and older event measures. |
| W-VERIFICATION-DISCLOSURE | Q2, Q3 | Q02.4.2 | P | Q02.3 F66 H analytics.py 327–360, 582–585. Report actual applicable verification even where H need not load refresh ranges for an unfiltered call. |
| W-STATISTICAL-OPERATION | Q3 | Q03.1.1 | I | A54 F30–68 S83–88 Q02.1. Retain grain-specific operators including path-days and one-item selection. See M01 for the exhaustive members. |
| W-OPERATION-ERROR | Q3 | Q03.1.2 | P | Q02.1.2 H analytics.py 180–203 and 539–564. Prevent membership drift from changing a valid operator. Reassess on a named new measure or reducer. |
| W-ITEM-READ | Q3 | Q03.1.3 | P | Q02.1.3 M04 in WHAT H analytics.py 675–698. Deterministic presentation with absent ranks preserved. Distribution stays separately controlled. |
| W-QUERY-GRAIN | Q3 | Q03.2.1 | I | A54 S83–88 Q02.3–4. Select independent total or supported detail once. No unsupported zeros for an incomplete wider scope. |
| W-SCOPE-RESULT | Q3 | Q03.2.2 | P | F62–66 Q02.5.1. Preserve all supported fields, evidence limits and failure locations over a single aggregate. Compact expansion must be lossless for this job. |
| W-QUERY-COUNTS | Q3 | Q03.3.1 | I | F62–66 Q02.5.1 E01.2. Distinguish amount supplier count from completeness and control denominators. |
| W-RESULT-FIELDS | Q3 | Q03.3.2 | P | F62–66 Q02.5 H analytics.py 27–67, 435–455. Preserve native types for all qualified values. The named fields do not authorize arithmetic. |
| W-AGGREGATE-STATUS | Q3 | Q03.4.1 | P | Q02.5 EVD-015. Keep carried and mixed populations distinct. Unknown membership can defeat a homogeneous status among known members. |
| W-RESULT-REFUSAL | Q3 | Q03.4.2 | P | Q02.5.3 A31–34. Protect the original request against silent scope reduction. Separate an authorized narrower result. |
| W-PRIMARY-SECTOR | Q4 | Q04.1.1 | I | A56 S130 L31–34 Q01.3.3. Bind the seven H repository_groups.json sectors with fallback and explicit unassigned state. |
| W-COHORT-UNION | Q4 | Q04.1.2 | I | S130 L35–44 F60 Q01.3. Bind all five H project and cohort IDs. Membership grants no visibility. |
| W-VIEW-CANDIDACY | Q4 | Q04.1.3 | P | Q01.3.5 L44 H repository_groups.json 92–118. Keep three views as questions requiring evidence rather than inferred classifications. Revisit with actual supporting measurements. |
| W-MAPPING-EDITION | Q4 | Q04.2.1 | I | A56 S100 S130 L17–29 G05.2 Q01.4. An analytical regrouping alone leaves observations unchanged. |
| W-MAPPING-INPUT | Q4 | Q04.2.2 | P | Q01.4.2 H portfolio.py 88–192. Strict validation over guessed group membership. The user seeking an effective date needs another premise. |
| W-READ-MAPPINGS | Q4 | Q04.3.1 | P | L21–25 Q02.4.2. Fix the two concrete 112-entry reference maps at H for reproduction with independently changeable versions. Hold unresolved labels apart from none. |
| W-ROLE-GROUP | Q4 | Q04.3.2 | I | S130 F60 Q02.4.3. Data combines two assigned roles, provider items use their own spelling. |
| W-FILTER-VALIDITY | Q4, Q3 | Q04.4.1 | P | Q02.4.1–3 EVD-015. Reject misspelled controlled categories and contradictions over the permissive literal empty match. Provider labels stay open. |
| W-RESOLVED-READ | Q4, Q3 | Q04.4.2 | P | Q02.4.4 G05.2 H analytics.py 246–304. Carry compatible classification uncertainty over implicit exclusion. Reject a self-contradictory request for an unresolved category as resolved. |
