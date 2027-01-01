# What a measurement and its control mean

Use the [commitment resolver](SRC-011_Commitment-uses.md). Directory `03-Measured-quantities/`. Fixed for the candidate. A field in M01 answers a question about admissible evidence and units. The other rules define the population and conditions that can supply an observation. See [the descriptor and source challenges](../verification/EVD-035_Descriptor-and-source-challenges.md) and [the graph, pairing and material challenges](../verification/EVD-036_Git-populations-and-material-policy.md).

- M01 = `01-Measurement-keys-and-reductions.md`
- M02 = `02-Provider-state-and-language-coverage.md`
- M03 = `03-Daily-traffic-and-late-views.md`
- M04 = `04-Popular-paths-and-referrer-lists.md`
- M05 = `05-Git-graph-and-dated-populations.md`
- M06 = `06-Tracked-paths-and-blob-volumes.md`
- M07 = `07-File-operations-and-endpoint-counts.md`
- M08 = `08-Text-eligibility-and-edit-units.md`
- M09 = `09-Material-classification-and-comparability.md`

Resolve each grouped M01 table rule to all and only the rows of its table. Each first column name maps one to one to H scripts/metrics.py _catalog by exact string and to the named member under that provision using its dot substitution. Verify the full tuple rather than relying on a unit or equal control shape. All rows inherit the local check including the interpretations of the quantities and controls. Read support ranges through E02 with the exact catalog and schema as the source of force. A source statistic omitted in a concrete archive remains part of this definition.

| Key | Input | Definition and check | Force | Grounds, decision and specific limit |
| --- | --- | --- | --- | --- |
| W-MEASUREMENT-KEY | M1 | M01.1.1 | I | S11 S15–19 S49 S88 A54 E02.1–5. H metrics.py KEY_FIELDS and daily.py _validate_row. Refuse an incomplete tuple. E1 owns the record representation. |
| W-REDUCTION | M1 | M01.1.2 | I | S16 S73–88 S112 E02.1–5. H metrics.py coverage_key. Coverage uses its own grain. Service names or statuses confer no right to sum. |
| W-SCAN-FIELDS | M1 | M01.2.1 | I | S28 E02.1 O01.2. Two discovery members. P1–2 own the selection and repeat. |
| W-PROVIDER-FIELDS | M1 | M01.2.2 | I | S44–46 S77 S80 E02.1. Eight members across counters, independent push and provider languages. S30 descriptive facts are not counter members. |
| W-CENSUS-FIELDS | M1 | M01.3.1 | I | S81 S122–124 E02.2. Four members with two different proof roles beside the controlling census. E4 owns renewal. |
| W-EARLIER-FIELDS | M1 | M01.3.2 | I | S47 S86 E02.2. Four names on their prior populations. Keep the missing-change exception. No implicit current series replacement. |
| W-STOCK-FIELDS | M1 | M01.3.3 | I | S42–43 S78–79 E02.2 EVD-032 §3. Fifteen members. Test tree, reachability and four material populations independently. |
| W-OPERATION-FIELDS | M1 | M01.4.1 | I | S82 E02.3 E01.3. Eleven members including one total, seven classes and separate path day count. E2 owns the required evidence before any complement. |
| W-ENDPOINT-FIELDS | M1 | M01.4.2 | I | S83 S112 E02.3 EVD-032 §3. Twelve members. Four controls for the sides and populations. G04 distinguishes endpoint encoding from stored size. |
| W-DAILY-FIELDS | M1 | M01.5.1 | I | S68 S84 E02.4. Six members. Preserve the declared daily unit labels, interpreting unique by its own reduction and family. |
| W-LIST-FIELDS | M1 | M01.5.2 | I | S69 S85 E02.4. Eight members. Two independent lists. No joint origin and destination entitlement. |
| W-SUPPORT-FIELDS | M1 | M01.6.1 | I | S53 S59 S124–126 E02.5. Six members with controlled item and marker vocabularies. Empty-channel markers carry different evidence. |
| W-PROVIDER-OBSERVATION | M2 | M02.1.1 | I | S44–46 S65 S71 S77 S80 O02.3–4. Select observed families independently. Earlier evidence can retain proxy qualifications. |
| W-PROVIDER-VALIDITY | M2 | M02.1.2 | P | O02.3–4 R05.1. Contrast H sources.py repository_metadata and observatory.py _provider_snapshot. Restrict a malformed counter to its dependent family where the rest remain verifiable. Preserve shared identity failures. |
| W-COUNTER-VALUES | M2 | M02.2.1 | I | S77 U88 O02.3. H sources.py 92–122. Count four positions, including reported subscribers. Separate the fork flag from count. |
| W-COUNTER-ADMISSION | M2 | M02.2.2 | P | O02.3 EVD-021 §2. Preserve strict extensions only. A complete later but incompatible set may lose same-date eligibility. No cross-response composition. |
| W-PUSH-INSTANT | M2 | M02.3.1 | P | S77 O02.3 O03.3. H daily.py _validate_row and sources.py canonical_clock. Hold when original order cannot be represented, even at a cost in missingness. Revisit with adequate retained precision. |
| W-LANGUAGE-INPUT | M2 | M02.4.1 | P | O02.4 H daily.py _PROVIDER_LANGUAGE and observatory.py 488–548. Tighten duplicate, blank and ambiguous acceptance. Reject mixing even a retained partial with a different response. Revisit if the provider supplies one consistently identified partitioned snapshot. |
| W-LANGUAGE-SCOPE | M2 | M02.4.2 | I | S80 S130 L25 O02.4. Exhaustive within the provider dictionary only. Q4 owns mapping and valid selectors. |
| W-DAILY-UNIT | M3 | M03.1.1 | I | S68 S84 F68 O04.1. Whole returned pair. Conditional bounds require comparable identities and explicit scope. |
| W-DAILY-REQUEST | M3 | M03.1.2 | P | A43 O22 O04.2–3 H observatory.py _dated_traffic. Preserve per-family request suppression and bracketing identity even though they limit opportunities. |
| W-BUCKET-MATCH | M3 | M03.1.3 | P | S68 S118 O04.2 H sources.py traffic_bucket. A known other date can isolate a broken count. An unparseable date defeats that isolation. |
| W-FIRST-PAIR | M3 | M03.2.1 | I | A43 U120 S114–118 O04.2 O04.5. Preserve zero. Reject equal-clock replacement, rolling revision and invented companions. |
| W-BUCKET-OMISSION | M3 | M03.2.2 | I | S116–118 O04.2. An explicit missing bucket is positive evidence of an omission. No inference from failure. |
| W-TARGET-REPEAT | M3 | M03.2.3 | P | O04.2–3 R03.2. Keep the current distinction between a views anchor and clone omission. Reject a stale views anchor. More frequent diagnostics cannot justify losing an earlier omission. |
| W-LATE-VIEWS | M3 | M03.3.1 | I | A43 S118 O22 O04.3–5. New paired views only within age and scope. No historical clone repair from a fresh response. |
| W-LATE-PROOF | M3 | M03.3.2 | P | O04.3–4 EVD-020. Exact pair and day correspondence and strictly earlier direct omission. The startup bound is redundant under an ordinary receipt after D but makes the intersection explicit. C4 owns verification before release. |
| W-VIEWS-REPLAY | M3 | M03.4.1 | P | O04.4–5 R04.1. Preserve logical replay and earlier labels. Replacing confirmed amounts needs a different authorized series. A local replay cannot settle a lost acknowledgment. |
| W-ROLLING-UNIT | M4 | M04.1.1 | I | S22 S69 S85 F68 O05.1 O05.3. Unknown bounds cannot be inferred. Even known bounds do not identify departing events. |
| W-LIST-PAIR | M4 | M04.1.2 | I | S85 O05.1 and daily.py _check_list. Same-item paired observation. Equal marginals do not establish attribution. |
| W-LIST-RIGHTS | M4 | M04.2.1 | I | A45 S19 S120 O05.4. The retained dated name constrains public path ownership. B3 governs acquisition and further release separately. |
| W-LIST-LABEL | M4 | M04.2.2 | P | O05.4 R05.2. H daily.py 124–153 and sources.py top_items. Narrow ambiguous escapes at a cost in representable names. No inference that a label is safe for any other use. |
| W-LIST-ADMISSION | M4 | M04.2.3 | P | O05.1 O05.4 H sources.py top_items. Preserve a whole top ten or fewer. A new complete selection carries original positions. |
| W-LIST-COVERAGE | M4 | M04.3.1 | I | S85 S102–114 F68 O05.2. Do not upgrade historical zero-item partial results. Distinguish item absent from measured zero. |
| W-LIST-POSITION | M4 | M04.3.2 | I | S85 O05.1 H daily.py _check_list. Keep rank optional on retained evidence. Sorting creates no missing rank. |
| W-LIST-REPEAT | M4 | M04.4.1 | P | O05.2–4 R05.2. Preserve retained items against a moving replacement window. Legacy partial selection is distinct from a new complete one. |
| W-GIT-PIN | M5 | M05.1.1 | I | A44 A49–50 S66–71 G01.1. One immutable population per ID and acquisition. No reference names in durable public dimensions. |
| W-GIT-IDENTITY | M5 | M05.1.2 | P | G01.1 EVD-005 Independent calculation and isolated fixtures, item 4, H native_work.py 183–239. Full identity within each format, including existing object contexts. Reject implicit conversion. |
| W-GIT-RESOLUTION | M5 | M05.1.3 | P | G01.1 H history.py resolve_head, native_work.py remote_head and reconstruct.py _acquire_pin. Keep qualified public-only empty evidence separate. Unknown default can require a later attempt. |
| W-GIT-CLOSURE | M5 | M05.2.1 | P | G01.2 EVD-005 source example. Strengthen H partial parent evidence. Accept the cost of a complete graph over certifying an omitted merge edge. Reconsider equivalent attestation. |
| W-GIT-EMPTY | M5 | M05.2.2 | P | G01.1 G01.3 S66–71. Separate proved emptiness from the selected empty tree. No invented frontier. |
| W-GIT-DAY | M5 | M05.3.1 | I | A33 S67 S81 O81 G01.3. Count all reachable members at UTC committer dates. A future parent does not block earlier children. |
| W-GIT-CHANNEL | M5 | M05.3.2 | I | S18 S81–82 A54 G01.3. Preserve ordered parent relation for comparison, even for an empty integration difference. |
| W-GIT-HORIZON | M5 | M05.3.3 | I | S71 G01.3 G02.1. Historical state also needs a selected commit. Reconcile displaced coverage independently of new work start. |
| W-GIT-UNKNOWN-BIRTH | M5 | M05.3.4 | P | S71 G01.3 H reconstruct.py _record_pin can use frontier alone. Restrict proof of pre-creation stock and full horizon without excluding verified imports. |
| W-GIT-STATE | M5 | M05.4.1 | I | S66–71 G01.3–4. First qualifying first-parent state followed by full ancestry. EVD-022 includes coincident counts with different membership. |
| W-GIT-DIFFERENCE | M5 | M05.5.1 | P | G02.1–2 A55 S122. Protect empty-day withdrawal and event maturity beyond the change of head. E4 owns persistence, refresh and pending flow. |
| W-TREE-POPULATION | M6 | M06.1.1 | I | A46 S78 G03.1 EVD-005 truncation probes. Preserve path multiplicity even with one object read. |
| W-GIT-PATH | M6 | M06.1.2 | P | A45 G03.1–2 H materials.py 78–205 and 890–958. Strengthen object identity and refuse ambiguous normalization. B2 retains the disposal boundary. |
| W-TREE-ENTRIES | M6 | M06.2.1 | I | A46 S78 G03.1. Do not count links twice or include submodule contents. |
| W-BLOB-BYTES | M6 | M06.2.2 | I | A46 S78 G03.1–3. One full size per qualifying occurrence of a path. No inference from provider kilobytes or a failed size read. |
| W-POINTER-POPULATION | M6 | M06.3.1 | I | S79 O18 G04.4. Inspection optional. Separate declared payloads by path from the physical size of the pointer and the inaccessible payload. |
| W-POINTER-ACCEPTANCE | M6 | M06.3.2 | P | G04.4 EVD-013 H materials.py 637–661 EVD-048. Reserve the full extension prefix. Generic acceptance can count an invalid declaration. Adopt the bounded local recognition rule. It is not a guarantee of upstream validity or of remote availability. |
| W-STOCK-COVERAGE | M6 | M06.4.1 | P | S51 S112 EVD-032 §3 G03.1 G04.4. Preserve measured zero on proved disqualification. Incomplete evidence leaves missing counts. |
| W-STOCK-EMPTY | M6 | M06.4.2 | P | G03.1 G04.1 H materials.py 850–883. Empty population, no eligible text, unresolved member and disabled mode have distinct outcomes. |
| W-COMPARISON-PARENT | M7 | M07.1.1 | I | A54 S82 G03.2. A root, ordinary event and merge each have a single comparison. |
| W-CHANGE-CLASS | M7 | M07.2.1 | I | S82 G03.3 H metrics.py OPERATIONS. The primary tuple need not own the old amounts. |
| W-CHANGE-TOTAL | M7 | M07.2.2 | I | S82 S88 E01.3 G03.3. Preserve a proved independent total without solving an underdetermined split. E2 owns omission rules. |
| W-EXACT-PAIR | M7 | M07.3.1 | I | S82 A50 G03.2–4. Preserve the native exact-content criterion and unchanged-source eligibility, without adopting an incidental tie as intent. |
| W-PAIR-TIE | M7 | M07.3.2 | P | G03.2 EVD-036 §2. Explicit byte-order tie policy can change native attribution. Keep old results qualified. Require remeasurement for a new split without sufficient evidence. |
| W-PATH-DAYS | M7 | M07.4.1 | I | S82 G03.3–4. Counts within one day, ID and channel. No surviving cross-day path linkage. |
| W-ENDPOINT-BYTES | M7 | M07.4.2 | I | S83 G03.3–4. Test old and new sides separately. Copy example defeats the tempting stock-change interpretation. |
| W-FLOW-COVERAGE | M7 | M07.5.1 | P | G03.2–3 S112 H materials.py 933–958 and 1292–1368. Permit stable comparisons only. Tighten any ambiguous prefix. |
| W-DECODING | M8 | M08.1.1 | I | S79 S83 L11 G04.1. Strict policy with exact path exception. No implicit fallback. |
| W-TEXT-RECOGNITION | M8 | M08.1.2 | P | G04.1 H classification.py 68–99 and materials.py _inspect_blob. Retain the explicit byte and control boundary, distinguish an unsupported encoding. |
| W-TEXT-STOCK | M8 | M08.2.1 | I | S79 G04.2. Include mark and LF, count the final nonempty unterminated segment. No token equivalence. |
| W-TEXT-EDIT | M8 | M08.3.1 | I | S83 G04.3. Measure directional segments and original bytes. Preserve endpoint context. |
| W-TEXT-ALIGNMENT | M8 | M08.3.2 | P | G04.3 H materials.py _edit_plan and EVD-036 §3. Bind a behavioral reference for equal-length alignments. No product dependency or enforcement action. |
| W-TEXT-RECODING | M8 | M08.3.3 | I | S83 G04.2–3. Equal text has zero edits despite changed storage. Same object can have different decoding contexts. |
| W-EDIT-COVERAGE | M8 | M08.4.1 | P | S51 S59 S83 G04.3 H materials.py _measure_changes. Distinguish opposite unknown, ineligible, disabled and failed. Hold even a known endpoint when the comparison is uncertain. |
| W-MATERIAL-TRIPLE | M9 | M09.1.1 | I | A54 S17 S90–98 L9–15 G05.1. A classified unknown is a real bucket. A blank is not that bucket. |
| W-FILE-TYPE | M9 | M09.2.1 | P | G05.1 H classification.py _file_type and file_types.json under L9. Retain bounded precedence despite possible ambiguity of names as clues. |
| W-ROLE-RESOLUTION | M9 | M09.3.1 | P | S100 G05.1 H classification.py 111–325. Keep priority and explicit uncertainty over incidental order. Separate authorization for protected settings. |
| W-PUBLIC-ROLES | M9 | M09.3.2 | P | S94 L10 G05.2 H material_roles.json. Extend public collected-data treatment to the Observatory's own descriptive history. Thirty-nine changed matches on H alone. Protect earlier assignments. |
| W-CLASSIFICATION-EDITION | M9 | M09.4.1 | I | A56 S100 L9–25 G05.2. Separate repositories, provider language, measured attributes and analytical mappings. No inference of effective protected settings from a public digest. |
| W-MATERIAL-COMPARABILITY | M9 | M09.4.2 | P | G05.2–4 G04.3. Extend the compatibility test to pairing and text alignment. Keep earlier historically useful results with their own limits. |
| W-MATERIAL-INTERSECTION | M9 | M09.5.1 | I | S98 G05.3–4 H analytics.py 245–305. Assigned versus resolved answers and limits of aggregate attribution. Q3 governs actual selection results. |
