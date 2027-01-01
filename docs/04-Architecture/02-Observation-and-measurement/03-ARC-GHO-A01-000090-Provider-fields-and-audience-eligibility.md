# Provider fields and audience eligibility

A valid observation can fail at two different points. Its response may lack a usable value, or a prior admission may already occupy the slot. The response qualifier owns the first decision.

Candidate allocation · GHO / A01 · A90 · same Git edition for all references. Scope covers normal acquisition and authorized transient comparison of provider, daily Traffic and rolling list evidence. Narrower conditions apply at each use.

1. Locate the decisions and their enforcement.
2. Check the input, outcome and limits of each port.
3. Follow the authorized dependencies and exclusions.
4. Test the boundary and the alternative.

## 1. ARC-GHO-A01-000090 Provider fields and audience eligibility

**1.1.** `#R01` **FIXED.** Decides and enforces [H-PROVIDER-REPLY](../../03-How/02-Source-acquisition/03-Descriptions-counters-and-language-responses.md#1-qualify-the-envelope), [H-DESCRIPTIVE-INPUT](../../03-How/02-Source-acquisition/03-Descriptions-counters-and-language-responses.md#2-construct-the-descriptive-candidate), [H-COUNTER-INPUT](../../03-How/02-Source-acquisition/03-Descriptions-counters-and-language-responses.md#3-quantities-in-the-repository-response), [H-PUSH-INPUT](../../03-How/02-Source-acquisition/03-Descriptions-counters-and-language-responses.md#3-quantities-in-the-repository-response), [H-LANGUAGE-INPUT](../../03-How/02-Source-acquisition/03-Descriptions-counters-and-language-responses.md#4-acquire-the-language-map). Qualify the shared response and separately typed description, counter vector, push and language map. Enforce the binding at every split. Retain the successful parts with their own time and support. A missing distribution cannot erase an independent push. A malformed common identity blocks both.

**1.2.** `#R02` **FIXED.** Decides and enforces [H-DAILY-DUE](../../03-How/02-Source-acquisition/04-Daily-traffic-and-late-bucket-selection.md#1-decide-whether-to-send), [H-BUCKET-INDEX](../../03-How/02-Source-acquisition/04-Daily-traffic-and-late-bucket-selection.md#2-select-by-date-inside-one-response), [H-TARGET-RESULT](../../03-How/02-Source-acquisition/04-Daily-traffic-and-late-bucket-selection.md#2-select-by-date-inside-one-response), [H-LATE-BUCKETS](../../03-How/02-Source-acquisition/04-Daily-traffic-and-late-bucket-selection.md#3-qualify-earlier-views), [H-RESPONSE-REPLAY](../../03-How/02-Source-acquisition/04-Daily-traffic-and-late-bucket-selection.md#4-replay-and-uncertain-effects). Determine each due target request and qualify the exact date pairs. Keep the whole relevant response available only for bounded comparison. Use the actual target admission supplied by reconciliation before releasing a proposed earlier fill. Check the same reply, earlier omission and date-specific eligibility at its original receipt. Produce a restricted replay comparison for the exact proposed effect. No raw reply goes to durable storage.

**1.3.** `#R03` **FIXED.** Decides and enforces [H-LIST-REQUEST](../../03-How/02-Source-acquisition/05-Rolling-lists-and-navigation-eligibility.md#1-select-the-list-and-close-its-identity), [H-NAVIGATION-LABEL](../../03-How/02-Source-acquisition/05-Rolling-lists-and-navigation-eligibility.md#2-qualify-an-original-label), [H-LIST-ASSEMBLY](../../03-How/02-Source-acquisition/05-Rolling-lists-and-navigation-eligibility.md#3-establish-the-whole-observation), [H-LIST-EVIDENCE](../../03-How/02-Source-acquisition/05-Rolling-lists-and-navigation-eligibility.md#4-pass-the-status-through-to-the-reader). Check list acquisition and its visibility independently for each requested direction. Preserve source rank and status under the actual returned parent. A permitted response can justify a suppression without authorizing the corresponding label. Withhold unqualified children and report the parent under its own rules.

## 2. Interfaces and authority

**2.1.** `#P01` **Observed state.** Accept a released ID, D, actual name and settings. Return only eligible typed state, original clocks, coverage and bounded failure information. Either qualify an already acquired reply with matching evidence or make a separately charged request. Apply #R01.

**2.2.** `#P02` **Daily observation.** Accept released subject, target, creation evidence, existing controls and due families. Return the per-family decision, bounded comparison handle and independently qualified omissions or failures. Distinguish no call, unusable reply, omitted bucket, measured zero and a positive pair. Apply #R02.

**2.3.** `#P03` **Earlier views.** Require the same valid handle, admitted target, earlier controls and labels at the candidate base. Return the dated proposals and protected comparison outcome including unchanged neighbors. A stale base requires reassessment. For a replay require identical relevant contents and bindings. No new send on this port. Apply #R02.

**2.4.** `#P04` **List observation.** Return the independently qualified ranked parent with its admissible children or a restricted limitation. Selection, direction, eligibility, public checks and window evidence belong to this acquisition alone. Apply #R03.

## 3. Direct dependencies

| From | To | Relation | When |
| --- | --- | --- | --- |
| #R01, #P02, #R03 | [A80#P04](02-ARC-GHO-A01-000080-Observer-identity-and-population-closure.md#2-interfaces-and-authority) | requires identity interval | named replies without a sufficient individual binding |
| #R01, #P02, #R03 | [A60#P01](../01-Authority-and-execution/06-ARC-GHO-A01-000060-Dispatch-and-shared-resource-accounting.md#2-interfaces-and-authority) | requires charged request | each new observation call |
| #R01, #R02, #R03 | [A30#P02](../01-Authority-and-execution/03-ARC-GHO-A01-000030-Attempt-clocks-and-time-limits.md#2-interfaces-and-authority) | requires time evidence | each acquired answer |
| #R01, #R02, #R03 | [A20#P02](../01-Authority-and-execution/02-ARC-GHO-A01-000020-Operation-grants-and-recipient-disclosure.md#2-interfaces-and-authority) | requires authorized projection | on output |
| #R03 | [A20#P01](../01-Authority-and-execution/02-ARC-GHO-A01-000020-Operation-grants-and-recipient-disclosure.md#2-interfaces-and-authority) | requires list rights | before access and before passing any label |
| #P03 | [A60#P01](../01-Authority-and-execution/06-ARC-GHO-A01-000060-Dispatch-and-shared-resource-accounting.md#2-interfaces-and-authority) | prohibits fresh acquisition | testing a prior response |
| #R01, #R02, #R03 | [A70#P01](01-ARC-GHO-A01-000070-Source-service-and-evidence-of-origin.md#2-interfaces-and-authority) | prohibits direct service access | all modes |
| #R01 | [A80#R02](02-ARC-GHO-A01-000080-Observer-identity-and-population-closure.md#1-arc-gho-a01-000080-observer-identity-and-population-closure) | requires released subject | accepting a normal provider result |
| #R02 | [A30#R01](../01-Authority-and-execution/03-ARC-GHO-A01-000030-Attempt-clocks-and-time-limits.md#1-arc-gho-a01-000030-attempt-clocks-and-time-limits) | requires original day | testing due Traffic |
| #R02 | [A80#R02](02-ARC-GHO-A01-000080-Observer-identity-and-population-closure.md#1-arc-gho-a01-000080-observer-identity-and-population-closure) | requires released subject | testing due Traffic |
| #R03 | [A80#R02](02-ARC-GHO-A01-000080-Observer-identity-and-population-closure.md#1-arc-gho-a01-000080-observer-identity-and-population-closure) | requires released subject | opening a normal list request |

## 4. Invariants and challenges

**4.1.** `#I01` Daily pairs, ranked children and independent observed state cannot supply one another's missing proof. A change to a submitted response invalidates its comparison handle.

**4.2.** `#V01` Test #R01 by corrupting a shared identity and then just one counter. Only the latter preserves a valid push. Under #R02 on 15 January with D equal to 14, permit consideration of a direct omission on day 1 and a new pair 4 and 3. Shift the pair to day 2 at the same second. Reject replay. A prior zero or a clone pair is never an earlier views candidate. Under #R03 remove public visibility at close and withhold the dependent list.

**Boundary choice.** Applying writes in the response handler would shorten the lifetime of the response but bypass protection on a changed base. Retain transient proof until comparison. Merge the steps only where old admissions, independent checks and exact replay remain protected.
