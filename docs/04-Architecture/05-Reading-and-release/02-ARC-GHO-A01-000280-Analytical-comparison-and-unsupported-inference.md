# Analytical comparison and unsupported inference

Two complete weekly results can share six days. Before reporting a change the analyst must establish what stayed comparable and which questions these observations cannot settle.

Candidate allocation · GHO / A01 · A280 · same Git edition for all references. Scope covers offline comparisons, allocation of analytical denominators, and tests of stronger interpretations. Narrower conditions apply at each use.

1. Locate the decisions and their enforcement.
2. Check the input, outcome and limits of each port.
3. Follow the authorized dependencies and exclusions.
4. Test the boundary and the alternative.

## 1. ARC-GHO-A01-000280 Analytical comparison and unsupported inference

**1.1.** `#R01` **FIXED.** Decides and enforces [H-COMPARISON-INPUT](../../03-How/08-Analytical-comparisons/01-Period-comparison-and-activity-runs.md#1-bind-both-selections), [H-CHANGE](../../03-How/08-Analytical-comparisons/01-Period-comparison-and-activity-runs.md#2-establish-the-sign), [H-ACTIVE-UNION](../../03-How/08-Analytical-comparisons/01-Period-comparison-and-activity-runs.md#3-count-activity-at-its-own-grain), [H-STREAK](../../03-How/08-Analytical-comparisons/01-Period-comparison-and-activity-runs.md#3-count-activity-at-its-own-grain). Own the comparison contract and the common units for both readings. Keep periods, overlap, origin, selection and uncertainty with every derived result. Rebind both sides on a changed input or policy. Return separate readings where a common basis cannot be defended.

**1.2.** `#R02` **FIXED.** Decides and enforces [H-MATCHED-SET](../../03-How/08-Analytical-comparisons/02-Matched-rates-and-concentration.md#1-keep-common-support), [H-POOLED-RATE](../../03-How/08-Analytical-comparisons/02-Matched-rates-and-concentration.md#2-compute-the-pooled-rate), [H-SHARE-BASIS](../../03-How/08-Analytical-comparisons/02-Matched-rates-and-concentration.md#3-preserve-mass), [H-CONCENTRATION](../../03-How/08-Analytical-comparisons/02-Matched-rates-and-concentration.md#3-preserve-mass). Own the eligible pairs, weights, disjoint allocation, numerator and denominator for the requested statistic. Use the same exposure boundary on both sides. A lower coverage figure survives any normalization. Withhold an undefined ratio while preserving independently meaningful terms.

**1.3.** `#R03` **FIXED.** Decides and enforces [H-MARGIN-TEST](../../03-How/08-Analytical-comparisons/03-Attribution-outcomes-and-timing-evidence.md#1-test-the-missing-association), [H-ENTRANT-TEST](../../03-How/08-Analytical-comparisons/03-Attribution-outcomes-and-timing-evidence.md#2-require-the-right-transitions), [H-DELIVERY-TEST](../../03-How/08-Analytical-comparisons/03-Attribution-outcomes-and-timing-evidence.md#2-require-the-right-transitions), [H-DURATION-TEST](../../03-How/08-Analytical-comparisons/03-Attribution-outcomes-and-timing-evidence.md#3-distinguish-clocks-and-samples), [H-FRESHNESS-TEST](../../03-How/08-Analytical-comparisons/03-Attribution-outcomes-and-timing-evidence.md#3-distinguish-clocks-and-samples), [H-INVENTORY-TEST](../../03-How/08-Analytical-comparisons/03-Attribution-outcomes-and-timing-evidence.md#3-distinguish-clocks-and-samples). Own the test of whether supplied evidence distinguishes the claimed interpretation. Accept additional evidence only within its actual lineage, purpose and access. Two possible histories with different answers defeat an exact inference. For process questions use authorized attempt facts, including missing stages. An archive alone cannot certify punctual delivery.

## 2. Interfaces and authority

**2.1.** `#P01` **Contrast.** Receive the question and two bound readings or matching offline requests. Return admissible comparisons and their scopes, unresolved mismatches and separate results where possible. Identify shared days, channels and definition changes. Apply #R01.

**2.2.** `#P02` **Normalize.** Require the requested basis and comparable scope data. Return the matched set or disjoint population, totals, ratio or identified limit with all exclusions. Reject silent double membership. Apply #R01, #R02.

**2.3.** `#P03` **Challenge.** Receive a proposed claim, relevant readings and permitted independent evidence. Return the supported statement, counterexample or missing test. Do not fetch hidden inventory or inspect an account on the caller's behalf. Apply #R01, #R03.

## 3. Direct dependencies

| From | To | Relation | When |
| --- | --- | --- | --- |
| #R01 | [A270#P04](01-ARC-GHO-A01-000270-Offline-queries-and-evidence-selection.md#2-interfaces-and-authority) | requires both qualified readings | forming or revisiting a comparison |
| #R01 | [A110#P03](../02-Observation-and-measurement/05-ARC-GHO-A01-000110-Material-measurement-and-classification.md#2-interfaces-and-authority) | requires comparability decision | material editions differ or are uncertain |
| #R02 | [A270#P02](01-ARC-GHO-A01-000270-Offline-queries-and-evidence-selection.md#2-interfaces-and-authority) | requires exact group selection | measuring shares within an edition |
| #R03 | [A20#P01](../01-Authority-and-execution/02-ARC-GHO-A01-000020-Operation-grants-and-recipient-disclosure.md#2-interfaces-and-authority) | requires separate use authority | additional evidence or inventory |
| #R03 | [A260#R01](../04-Commit-and-recovery/07-ARC-GHO-A01-000260-Attempt-evidence-and-operator-reporting.md#1-arc-gho-a01-000260-attempt-evidence-and-operator-reporting) | requires attempt evidence standard | freshness and operating claims |
| #R03 | [A270#P01](01-ARC-GHO-A01-000270-Offline-queries-and-evidence-selection.md#2-interfaces-and-authority) | requires historical binding | testing availability as of a cutoff |
| #R01, #R02, #R03 | [A20#P03](../01-Authority-and-execution/02-ARC-GHO-A01-000020-Operation-grants-and-recipient-disclosure.md#2-interfaces-and-authority) | requires combined disclosure decision | returning or combining results |
| #R03 | [A270#R04](01-ARC-GHO-A01-000270-Offline-queries-and-evidence-selection.md#1-arc-gho-a01-000270-offline-queries-and-evidence-selection) | requires scope and support | testing inference from margins |

## 4. Invariants and challenges

**4.1.** `#I01` A failed comparison cannot turn an observation into a zero or an unknown start into a measured duration.

**4.2.** `#V01` Under #R01 compare adjacent windows and then slide one over the other. The second contrast retains the shared dates. Under #R02 put one ID into two groups and reject their sum as a disjoint total. Under #R03 show identical endpoints for an uninterrupted spell and for a spell interrupted between observations. Withhold continuous duration.

**Boundary choice.** A single reporting reducer could share totals cheaply but would allow each output to pick its own population after seeing results. Combine the evaluation only where the same selection evidence and failed inference remain inspectable outside presentation.
