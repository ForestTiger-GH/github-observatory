# Offline queries and evidence selection

A January request can depend on a February check or a missing December body. The query evaluator decides which recorded facts answer this question and what remains unsupported.

Candidate allocation · GHO / A01 · A270 · same Git edition for all references. Scope covers authorized offline archive and item reads, profiles, comparison inputs, display inputs and historical claims. Narrower conditions apply at each use.

1. Locate the decisions and their enforcement.
2. Check the input, outcome and limits of each port.
3. Follow the authorized dependencies and exclusions.
4. Test the boundary and the alternative.

## 1. ARC-GHO-A01-000270 Offline queries and evidence selection

**1.1.** `#R01` **FIXED.** Decides and enforces [H-READ-ROOT](../../03-How/07-Archive-queries/01-Offline-inputs-and-information-cutoffs.md#1-establish-the-reading), [H-AS-PUBLISHED](../../03-How/07-Archive-queries/01-Offline-inputs-and-information-cutoffs.md#1-establish-the-reading), [H-READ-RANGE](../../03-How/07-Archive-queries/01-Offline-inputs-and-information-cutoffs.md#2-establish-the-dates), [H-PROFILE](../../03-How/07-Archive-queries/01-Offline-inputs-and-information-cutoffs.md#3-combine-without-transferring-evidence). Own the binding of one request or reusable context. Include expected absences, original and subsequent evidence, all relevant editions, the recipient and the precise as-of claim. Freeze before selection. Check the binding on reuse and return. A changed input invalidates affected results even with unchanged dates. An accessible revision alone cannot prove receipt.

**1.2.** `#R02` **FIXED.** Decides and enforces [H-READ-ROSTER](../../03-How/07-Archive-queries/02-Repository-selection-and-overlapping-groups.md#1-bind-the-subjects), [H-FIXED-SET](../../03-How/07-Archive-queries/02-Repository-selection-and-overlapping-groups.md#1-bind-the-subjects), [H-PORTFOLIO-EDITION](../../03-How/07-Archive-queries/02-Repository-selection-and-overlapping-groups.md#2-intersect-the-declared-axes), [H-PORTFOLIO-FILTER](../../03-How/07-Archive-queries/02-Repository-selection-and-overlapping-groups.md#2-intersect-the-declared-axes), [H-EMPTY-SET](../../03-How/07-Archive-queries/02-Repository-selection-and-overlapping-groups.md#3-decide-what-selection-proves), [H-MATERIAL-VIEW](../../03-How/07-Archive-queries/02-Repository-selection-and-overlapping-groups.md#3-decide-what-selection-proves), [H-READ-LABELS](../../03-How/07-Archive-queries/03-Material-predicates-and-unresolved-contributions.md#1-translate-recorded-coordinates), [H-QUERY-PREDICATE](../../03-How/07-Archive-queries/03-Material-predicates-and-unresolved-contributions.md#2-reject-a-question-that-cannot-be-asked), [H-RESOLUTION-BOUND](../../03-How/07-Archive-queries/03-Material-predicates-and-unresolved-contributions.md#3-establish-what-remains-possible). Own eligibility, predicates and grouping for this reading. Separate the population from contributions and measurement policy from a later mapping. Establish domain and permission before looking for a matching label. Carry uncertainty through exclusions. Reclassify only within the distinctions actually preserved.

**1.3.** `#R03` **FIXED.** Decides and enforces [H-STATE-QUESTION](../../03-How/07-Archive-queries/04-State-selection-and-history-thresholds.md#1-bind-the-available-histories), [H-POINT-SELECTION](../../03-How/07-Archive-queries/04-State-selection-and-history-thresholds.md#2-choose-before-filtering), [H-INTERVAL-SELECTION](../../03-How/07-Archive-queries/04-State-selection-and-history-thresholds.md#2-choose-before-filtering), [H-READ-VERIFICATION](../../03-How/07-Archive-queries/04-State-selection-and-history-thresholds.md#3-establish-applicable-verification). Own the selected witnesses and the interpretation of a threshold for each ID, date and channel. Keep selected date, body date, effective acquisition, applicable later evidence and missing verification distinct. Re-evaluate the affected selection when an interval changes. Never fall back to a neighboring fact to satisfy a point request.

**1.4.** `#R04` **FIXED.** Decides and enforces [H-OPERATOR](../../03-How/07-Archive-queries/05-Statistical-operations-and-item-lookups.md#1-fix-the-operation), [H-READ-GRAIN](../../03-How/07-Archive-queries/05-Statistical-operations-and-item-lookups.md#2-bind-one-contribution), [H-READ-LIST](../../03-How/07-Archive-queries/05-Statistical-operations-and-item-lookups.md#3-read-the-rolling-source), [H-SCOPE-ANSWER](../../03-How/07-Archive-queries/06-Coverage-counts-and-qualified-results.md#1-construct-the-support), [H-DAILY-ELIGIBILITY](../../03-How/07-Archive-queries/06-Coverage-counts-and-qualified-results.md#1-construct-the-support), [H-QUERY-COUNTS](../../03-How/07-Archive-queries/06-Coverage-counts-and-qualified-results.md#2-count-without-substituting-units), [H-ANSWER-BOUNDARY](../../03-How/07-Archive-queries/06-Coverage-counts-and-qualified-results.md#3-return-the-decision), [H-QUERY-RESULT](../../03-How/07-Archive-queries/06-Coverage-counts-and-qualified-results.md#3-return-the-decision). Own the qualified answer and its support through return. Preserve scope-level reasons, usable contributions, exactness and evidence of position separately. The caller must enforce their limits in any later use. A valid absence, invalid request and refusal have different protected dispositions. A refusal must offer no test for the existence of the denied fact.

## 2. Interfaces and authority

**2.1.** `#P01` **Bind.** Receive an authorized question with root, range, revision, measures, output audience and policies. Return a fixed context with dependencies, or hold a mixed or unsupported binding. Require supplied release evidence for an as-issued claim. Apply #R01.

**2.2.** `#P02` **Select.** Given a bound context, requested roster, filters and measures, return admissible subjects by period, selection basis, applicable assignments and uncertainty. Reject invalid combinations even on an empty root. Apply #R01, #R02.

**2.3.** `#P03` **Choose witnesses.** Given the selection, question, qualification and requested threshold, return the applicable state, interval or daily evidence and limits, including explicit lack of support. No provider lookup to complete missing information. Apply #R01, #R02, #R03.

**2.4.** `#P04` **Answer.** Accept a fresh request or a context covering the request. Return the qualified result with original units and contributing scopes, or permitted items with status and actual order evidence. Keep unavailable claims out of exact values. Recheck combined exposure on return. Apply #R01, #R02, #R03, #R04.

## 3. Direct dependencies

| From | To | Relation | When |
| --- | --- | --- | --- |
| #R01 | [A20#P01](../01-Authority-and-execution/02-ARC-GHO-A01-000020-Operation-grants-and-recipient-disclosure.md#2-interfaces-and-authority), [A40#P01](../01-Authority-and-execution/04-ARC-GHO-A01-000040-Workspace-isolation-and-disposal.md#2-interfaces-and-authority) | requires authorized isolated read | binding the actual edition |
| #R01 | [A140#P01](../03-Evidence-and-verification/01-ARC-GHO-A01-000140-Archive-representation-and-exact-expansion.md#2-interfaces-and-authority) | requires decoded archive and metadata | binding evidence, absences and interpretation |
| #R01, #R04 | [A20#P03](../01-Authority-and-execution/02-ARC-GHO-A01-000020-Operation-grants-and-recipient-disclosure.md#2-interfaces-and-authority) | requires delivery check | new disclosure, including an old answer |
| #R02 | [A90#R01](../02-Observation-and-measurement/03-ARC-GHO-A01-000090-Provider-fields-and-audience-eligibility.md#1-arc-gho-a01-000090-provider-fields-and-audience-eligibility) | requires provider vocabulary | testing a language literal |
| #R02 | [A90#R03](../02-Observation-and-measurement/03-ARC-GHO-A01-000090-Provider-fields-and-audience-eligibility.md#1-arc-gho-a01-000090-provider-fields-and-audience-eligibility) | requires navigation grammar | testing an item literal |
| #R02 | [A110#P03](../02-Observation-and-measurement/05-ARC-GHO-A01-000110-Material-measurement-and-classification.md#2-interfaces-and-authority) | requires policy compatibility | material grouping, resolution or translation |
| #R03 | [A150#P02](../03-Evidence-and-verification/02-ARC-GHO-A01-000150-Evidence-support-and-dated-state.md#2-interfaces-and-authority) | requires state evidence | point, vector or interval comparison of states |
| #R03 | [A150#P03](../03-Evidence-and-verification/02-ARC-GHO-A01-000150-Evidence-support-and-dated-state.md#2-interfaces-and-authority) | requires interval evidence | using interval coverage |
| #R03 | [A170#P03](../03-Evidence-and-verification/04-ARC-GHO-A01-000170-Git-evidence-renewal-and-replacement.md#2-interfaces-and-authority) | requires verification judgment | historical counts and flow |
| #R03 | [A170#R02](../03-Evidence-and-verification/04-ARC-GHO-A01-000170-Git-evidence-renewal-and-replacement.md#1-arc-gho-a01-000170-git-evidence-renewal-and-replacement) | requires original unkeyed exception | historical flow without a comparable key |
| #R02, #R03, #R04 | [A150#P01](../03-Evidence-and-verification/02-ARC-GHO-A01-000150-Evidence-support-and-dated-state.md#2-interfaces-and-authority) | requires logical support | admitting population, selected evidence or values |
| #R02, #R03, #R04 | [A140#P02](../03-Evidence-and-verification/01-ARC-GHO-A01-000140-Archive-representation-and-exact-expansion.md#2-interfaces-and-authority) | requires omission meaning | using compressed evidence |
| #R04 | [A90#R03](../02-Observation-and-measurement/03-ARC-GHO-A01-000090-Provider-fields-and-audience-eligibility.md#1-arc-gho-a01-000090-provider-fields-and-audience-eligibility) | requires list proof | using a retained item or position |
| #R04 | [A20#P03](../01-Authority-and-execution/02-ARC-GHO-A01-000020-Operation-grants-and-recipient-disclosure.md#2-interfaces-and-authority) | requires joint clearance | before disclosing a match, absence, reason or rank |
| #R01, #R02, #R03, #R04 | [A70#P01](../02-Observation-and-measurement/01-ARC-GHO-A01-000070-Source-service-and-evidence-of-origin.md#2-interfaces-and-authority), [A70#P02](../02-Observation-and-measurement/01-ARC-GHO-A01-000070-Source-service-and-evidence-of-origin.md#2-interfaces-and-authority), [A230#P02](../04-Commit-and-recovery/04-ARC-GHO-A01-000230-Repository-host-and-reference-continuity.md#2-interfaces-and-authority) | prohibits source access and publication | all offline paths |
| #R01 | [A320#R01](../06-System-composition/01-ARC-GHO-A01-000320-Invocation-routing-and-composition-of-effects.md#1-arc-gho-a01-000320-invocation-routing-and-composition-of-effects) | requires authorized reading mode | opening a local context |

## 4. Invariants and challenges

**4.1.** `#I01` No reading changes archive evidence. The denominator comes from the requested population, never from the number of usable values. Repetition on the same supported binding preserves the answer.

**4.2.** `#V01` Under #R01 change only a later verification and reject reuse. Under #R02 filter out the only known member of a partial scan. The denominator stays unknown. Under #R03 a later equal count without comparable membership supplies no renewal. Under #R04 return a supported zero beside an unknown as a subtotal with its coverage. Suppress even item presence for an unauthorized caller.

**Boundary choice.** A prepared daily cube improves repeated scans. It erases distinctions when the admissible witness, requested grouping or observer changes beyond its keys. Use it only with proved coverage, invalidation and equivalent scope evidence for the requested operations.
