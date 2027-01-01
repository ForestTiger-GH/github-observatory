# Workload scenarios and request valuation

The same recorded work and the same token totals can yield different prices. The scenario evaluator keeps the observed population, hypothetical requests and evidence of actual cost separate.

Candidate allocation · GHO / A01 · A290 · same Git edition for all references. Scope covers offline event and size scenarios, request pricing, workload, effort and funding claims. Narrower conditions apply at each use.

1. Locate the decisions and their enforcement.
2. Check the input, outcome and limits of each port.
3. Follow the authorized dependencies and exclusions.
4. Test the boundary and the alternative.

## 1. ARC-GHO-A01-000290 Workload scenarios and request valuation

**1.1.** `#R01` **FIXED.** Decides and enforces [H-WORK-SET](../../03-How/08-Analytical-comparisons/05-Git-evidence-and-reference-requests.md#1-establish-the-work-population), [H-REFERENCE-PACKAGE](../../03-How/08-Analytical-comparisons/05-Git-evidence-and-reference-requests.md#2-establish-the-representation), [H-TOKEN-ALLOCATION](../../03-How/08-Analytical-comparisons/05-Git-evidence-and-reference-requests.md#3-reconcile-composition), [H-SIZE-ESTIMATE](../../03-How/08-Analytical-comparisons/06-Workload-scenarios-and-revisions.md#1-select-complete-text-pairs), [H-EVENT-ESTIMATE](../../03-How/08-Analytical-comparisons/06-Workload-scenarios-and-revisions.md#2-price-the-event-sensitivity), [H-SCENARIO-REVISION](../../03-How/08-Analytical-comparisons/06-Workload-scenarios-and-revisions.md#3-reconcile-a-revision). Own one versioned scenario and the transformation from selected work to assumed requests. Keep event identity within the selected graph, exclusions, assumptions, unsupported work and overlap through return. Treat changed policies and revised work as different inputs. Never supplement a sparse event with invented usage.

**1.2.** `#R02` **FIXED.** Decides and enforces [H-PRICE-PROFILE](../../03-How/08-Analytical-comparisons/04-Request-prices-and-cache-classes.md#1-bind-the-comparison), [H-CHARGE-VECTOR](../../03-How/08-Analytical-comparisons/04-Request-prices-and-cache-classes.md#2-establish-the-charge), [H-REQUEST-PRICE](../../03-How/08-Analytical-comparisons/04-Request-prices-and-cache-classes.md#2-establish-the-charge), [H-PRICE-IDENTIFICATION](../../03-How/08-Analytical-comparisons/04-Request-prices-and-cache-classes.md#3-decide-whether-one-price-follows), [H-REPRICE](../../03-How/08-Analytical-comparisons/04-Request-prices-and-cache-classes.md#3-decide-whether-one-price-follows). Own pricing under an explicit profile and service period. Preserve request boundaries, charge classes, units, cache assumptions and effective terms. Keep the feasible alternatives when partition or eligibility is missing. Return only proved common totals, supported bounds or distinct scenarios. Repricing preserves the original case.

**1.3.** `#R03` **FIXED.** Decides and enforces [H-FUNDING-TEST](../../03-How/08-Analytical-comparisons/07-Expense-evidence-and-accepted-work.md#1-identify-the-accounting-question), [H-ACCEPTED-COST](../../03-How/08-Analytical-comparisons/07-Expense-evidence-and-accepted-work.md#2-establish-the-numerator-and-successes), [H-EFFORT-TEST](../../03-How/08-Analytical-comparisons/07-Expense-evidence-and-accepted-work.md#3-limit-the-interpretation). Own the sufficiency test for independent usage, funding, acceptance, attribution and labor evidence. The authorized supplier owns the actual statements. Keep failed attempts and unresolved allocation visible within their permitted scope. Withhold the unsupported measure without discarding a defensible hypothetical calculation. No spending, account retrieval or adjustment of entitlement.

## 2. Interfaces and authority

**2.1.** `#P01` **Model.** Receive the selected work, reference assumptions, attribution and requested scenario. Return observed support and a distinct estimated work or token vector with assumptions, or an explicit limit. Do not infer joint work from unrelated margins. Apply #R01.

**2.2.** `#P02` **Price.** Accept an identified vector or constraints, charge rules, units and period. Return typed price results with their validity, a bounded alternative or no exact value. Reject inconsistent inputs. Never emit a bill. Apply #R02.

**2.3.** `#P03` **Substantiate.** Take the claim, scenarios where relevant and separately authorized supplied evidence. Return the admissible resource or effort interpretation and scope, unresolved inputs and any valid per-accepted calculation. Do not translate credits into paid currency without the actual basis. Apply #R03.

## 3. Direct dependencies

| From | To | Relation | When |
| --- | --- | --- | --- |
| #R01 | [A270#P03](01-ARC-GHO-A01-000270-Offline-queries-and-evidence-selection.md#2-interfaces-and-authority) | requires dated evidence | qualifying events and flow |
| #R01 | [A280#P01](02-ARC-GHO-A01-000280-Analytical-comparison-and-unsupported-inference.md#2-interfaces-and-authority) | requires population and exposure contract | selecting recorded work |
| #R01 | [A280#P03](02-ARC-GHO-A01-000280-Analytical-comparison-and-unsupported-inference.md#2-interfaces-and-authority) | requires joint evidence test | narrowing by origin or category |
| #R01 | [A280#P02](02-ARC-GHO-A01-000280-Analytical-comparison-and-unsupported-inference.md#2-interfaces-and-authority) | requires matching or pooling rule | comparing normalized estimates |
| #R01 | [A110#R02](../02-Observation-and-measurement/05-ARC-GHO-A01-000110-Material-measurement-and-classification.md#1-arc-gho-a01-000110-material-measurement-and-classification) | requires event pairing basis | interpreting reference material |
| #R03 | [A20#P01](../01-Authority-and-execution/02-ARC-GHO-A01-000020-Operation-grants-and-recipient-disclosure.md#2-interfaces-and-authority) | requires distinct authority | using additional records |
| #R03 | [A280#P03](02-ARC-GHO-A01-000280-Analytical-comparison-and-unsupported-inference.md#2-interfaces-and-authority) | requires duration test | deriving an effort claim |
| #R01, #R02, #R03 | [A20#P03](../01-Authority-and-execution/02-ARC-GHO-A01-000020-Operation-grants-and-recipient-disclosure.md#2-interfaces-and-authority) | requires audience and combination check | disclosing assumptions, quantities or conclusions |
| #R01, #R02, #R03 | [A70#P01](../02-Observation-and-measurement/01-ARC-GHO-A01-000070-Source-service-and-evidence-of-origin.md#2-interfaces-and-authority), [A70#P02](../02-Observation-and-measurement/01-ARC-GHO-A01-000070-Source-service-and-evidence-of-origin.md#2-interfaces-and-authority), [A230#P02](../04-Commit-and-recovery/04-ARC-GHO-A01-000230-Repository-host-and-reference-continuity.md#2-interfaces-and-authority) | prohibits source calls and publication | all scenarios |

## 4. Invariants and challenges

**4.1.** `#I01` Changing a tariff can affect a modeled charge. It cannot change the measured work, increase its support or establish consumption.

**4.2.** `#V01` Under #R01 separate an ordinary edit from its integration. Under #R02 compare 300,000 ordinary input and 80,000 output at S as one request and two equal requests. Keep 2.40 and 1.40 USD distinct. Under #R03 withhold actual expense in both cases without independent proof.

**Boundary choice.** A factor per commit makes a reproducible proxy but hides request thresholds, unsuccessful work and class assignment. Retain the proxy only as an explicit scenario. Replace the reconstruction for consumption when complete authorized final usage establishes that different question.
