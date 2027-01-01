# Operation grants and recipient disclosure

The last party able to stop an effect needs a decision about this act, its contents and its recipient. A right to inspect an observation answers only the first question for one particular read.

Candidate allocation · GHO / A01 · A20 · same Git edition for all references. Scope covers all attempted operations and outputs, including partial results, diagnostics and offline transfers. Narrower conditions apply at each use.

1. Locate the decisions and their enforcement.
2. Check the input, outcome and limits of each port.
3. Follow the authorized dependencies and exclusions.
4. Test the boundary and the alternative.

## 1. ARC-GHO-A01-000020 Operation grants and recipient disclosure

**1.1.** `#R01` **FIXED.** Decides and enforces [H-ACT-GRANT](../../03-How/01-Run-control/02-Authority-and-workspace-isolation.md#1-rights-at-the-point-of-use). The policy evaluator matches current rights at the point of use. Keep the decision bound to the exact operation, resource identity and validity interval. Its consumer enforces the decision immediately before access or effect. If a positive answer could expire before commitment, require protection through commitment or equivalent enforcement by the receiver. Denial or uncertainty withholds the act. A suspected earlier effect remains subject to inspection.

**1.2.** `#R02` **FIXED.** Decides and enforces [H-OUTPUT-FILTER](../../03-How/01-Run-control/02-Authority-and-workspace-isolation.md#2-source-work-and-admissible-outputs), [H-RECIPIENT-TEST](../../03-How/01-Run-control/02-Authority-and-workspace-isolation.md#4-exposure-after-combination). The output evaluator owns the vocabulary and combination tests. It checks final bytes and what the audience could learn from those bytes with earlier authorized releases. The delivering participant enforces the result on the actual payload. Keep only the authorized proof of the check. A narrower substitute requires a new decision. Refer newly discovered exposure to the responsible custodian.

## 2. Interfaces and authority

**2.1.** `#P01` **Act check.** Accept an actor and the specific proposed act with its current binding. Return scoped authority, refusal or insufficient proof. Recheck after a change of destination, provider, audience, session or evidence. No successful check transfers the actor's powers to another caller. Apply #R01.

**2.2.** `#P02` **Content check.** Accept the final typed output and encoding, origin, destination class and protection. Return permitted contents for precisely that binding or a hold. Include failure text, hidden fields and associated files. A clean result supplies no permission to deliver. Apply #R02.

**2.3.** `#P03` **Delivery check.** Require the act and content checks on this exact delivery, plus audience, current visibility, related answers and joint disclosure constraints. Return clearance with its limits or hold all affected transfers. Never contact an observed repository to make an offline answer releasable. Recheck changes before exposure. Apply #R01, #R02.

## 3. Direct dependencies

| From | To | Relation | When |
| --- | --- | --- | --- |
| #R01 | [A10#P01](01-ARC-GHO-A01-000010-Operator-mandate-and-custody-of-unresolved-work.md#2-interfaces-and-authority) | requires current authority | on every act check |
| #R02 | [A10#P01](01-ARC-GHO-A01-000010-Operator-mandate-and-custody-of-unresolved-work.md#2-interfaces-and-authority) | requires applicable restrictions | on review of an output or combination |
| #R02 | [A10#P02](01-ARC-GHO-A01-000010-Operator-mandate-and-custody-of-unresolved-work.md#2-interfaces-and-authority) | requires referral | on discovery of possible prior exposure |
| #R01 | [A320#R01](../06-System-composition/01-ARC-GHO-A01-000320-Invocation-routing-and-composition-of-effects.md#1-arc-gho-a01-000320-invocation-routing-and-composition-of-effects) | requires operation and scope | checking the grant |

## 4. Invariants and challenges

**4.1.** `#I01` A clearance is evidence for one operation within its checked envelope. It cannot confer permission to add a primitive, redistribute restricted navigation or open a public explorer.

**4.2.** `#V01` Test #R01 with a permitted read followed by a revoked write. Exercise #R02 with a permitted total of 17 and a proposed subtotal of 12 for all but one protected contributor. Withhold the combination revealing five even if both files pass individual format checks.

**Boundary choice.** Separate rules at each endpoint can be cheaper for a single closed payload. Here one label can escape through the summary or an accompanying download. Use one decision contract and local enforcement. Independent evaluation is sufficient only where all joint consequences remain controlled.
