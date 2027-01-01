# What a measurement and its control mean

Use the [commitment resolver](SRC-011_Commitment-uses.md). Directory `03-Measured-quantities/`. Fixed for the candidate. A field in M01 answers a question about admissible evidence and units. The other rules define the population and conditions that can supply an observation. See [the descriptor and source challenges](../verification/EVD-035_Descriptor-and-source-challenges.md).

- M01 = `01-Measurement-keys-and-reductions.md`
- M02 = `02-Provider-state-and-language-coverage.md`
- M03 = `03-Daily-traffic-and-late-views.md`
- M04 = `04-Popular-paths-and-referrer-lists.md`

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
