# Git object access and historical populations

A tree can be readable when an ancestor is missing. The graph reader keeps separate proof for the object, the reachable population and the path used to choose historical state.

Candidate allocation · GHO / A01 · A100 · same Git edition for all references. Scope covers normal auto, always and never profiles, historical pinning, resumed measurement and independent checks under both object formats. Narrower conditions apply at each use.

1. Locate the decisions and their enforcement.
2. Check the input, outcome and limits of each port.
3. Follow the authorized dependencies and exclusions.
4. Test the boundary and the alternative.

## 1. ARC-GHO-A01-000100 Git object access and historical populations

**1.1.** `#R01` **FIXED.** Decides and enforces [H-OBJECT-CONTEXT](../../03-How/03-Git-measurement/01-Git-pin-and-ancestry-verification.md#1-bind-repository-and-object-format), [H-RESOLVE-PIN](../../03-How/03-Git-measurement/01-Git-pin-and-ancestry-verification.md#2-acquire-one-pin), [H-ANCESTRY](../../03-How/03-Git-measurement/01-Git-pin-and-ancestry-verification.md#3-prove-closure), [H-GRAPH-LIMIT](../../03-How/03-Git-measurement/01-Git-pin-and-ancestry-verification.md#4-separate-the-surviving-claims). Own the object context and authority to use an exact pin for a specified ID. Validate the reference evidence, algorithm and full object identities. Separate bounded native work from service reads. Native access must be enabled and protected. Never switch profiles to repair missing proof. On loss of closure retain only independently proved selections.

**1.2.** `#R02` **FIXED.** Decides and enforces [H-GIT-DOMAIN](../../03-How/03-Git-measurement/02-Commit-days-and-stock-selection.md#1-determine-the-horizon), [H-EVENT-SETS](../../03-How/03-Git-measurement/02-Commit-days-and-stock-selection.md#2-establish-two-sets-per-closed-day), [H-STOCK-FRONTIER](../../03-How/03-Git-measurement/02-Commit-days-and-stock-selection.md#3-choose-the-root-of-a-stock), [H-REVISIT-DAYS](../../03-How/03-Git-measurement/02-Commit-days-and-stock-selection.md#4-build-the-comparison-domain). Own the ordered parent relationships, event sets, date domain, selected first-parent states and affected earlier dates. Keep ordinary and merge memberships distinct even at an equal count. Return changes against the prior proved basis, including dates on which all work might have disappeared. Do not equate observed stock with a historical selection.

## 2. Interfaces and authority

**2.1.** `#P01` **Pin or reopen.** Take ID, observer, mode, requested profile, limits and either a new lookup or one retained binding. Return an exact format, pin and tree with proof, qualified empty evidence or an unresolved reason. Never replace a retained head by a newer one. A resumed request rechecks grant and object access. Apply #R01.

**2.2.** `#P02` **Population and dates.** Given a qualified pin, requested horizon, prior evidence and scope, return closure, channels, actual selected states, changes and explicit gaps. A missing parent stops dependent renewal. Withhold a change that would require withdrawal outside scope. One selected tree can remain measurable independently. Apply #R01, #R02.

**2.3.** `#P03` **Pinned objects.** Resolve a specified commit, tree or blob within the authorized context, including type and logical length. Provide a bounded read on a verified reservation or an explicit limit. Do not execute content or follow a submodule. Access ends on revocation, exhaustion or loss of the continuing object binding. Apply #R01.

**2.4.** `#P04` **Local graph check.** Accept the protected selection, actual supplied objects, settings and prior membership. Reconstruct the applicable closure, event and state evidence within authorized caller limits. No fetch, account check or pin substitution. A missing edge leaves that scope unsupported. Apply #R02.

## 3. Direct dependencies

| From | To | Relation | When |
| --- | --- | --- | --- |
| #P04 | [A40#P01](../01-Authority-and-execution/04-ARC-GHO-A01-000040-Workspace-isolation-and-disposal.md#2-interfaces-and-authority) | requires protected local proof | local comparison |
| #P04 | [A60#P02](../01-Authority-and-execution/06-ARC-GHO-A01-000060-Dispatch-and-shared-resource-accounting.md#2-interfaces-and-authority) | requires material grant | chargeable local reinspection |
| #P04 | [A60#P01](../01-Authority-and-execution/06-ARC-GHO-A01-000060-Dispatch-and-shared-resource-accounting.md#2-interfaces-and-authority), [A70#P02](01-ARC-GHO-A01-000070-Source-service-and-evidence-of-origin.md#2-interfaces-and-authority) | prohibits source access | local comparison |
| #R01 | [A20#P01](../01-Authority-and-execution/02-ARC-GHO-A01-000020-Operation-grants-and-recipient-disclosure.md#2-interfaces-and-authority) | requires source right | open, reuse and transfer |
| #R01 | [A80#P01](02-ARC-GHO-A01-000080-Observer-identity-and-population-closure.md#2-interfaces-and-authority) | requires subject check | selecting or reopening a repository |
| #R01 | [A80#P04](02-ARC-GHO-A01-000080-Observer-identity-and-population-closure.md#2-interfaces-and-authority) | requires identity interval | acquisition dependent on name |
| #R01 | [A70#P02](01-ARC-GHO-A01-000070-Source-service-and-evidence-of-origin.md#2-interfaces-and-authority) | requires Git transfer | authorized native exchange |
| #R01 | [A60#P01](../01-Authority-and-execution/06-ARC-GHO-A01-000060-Dispatch-and-shared-resource-accounting.md#2-interfaces-and-authority) | requires charged API access | service read where eligible |
| #R01 | [A60#P02](../01-Authority-and-execution/06-ARC-GHO-A01-000060-Dispatch-and-shared-resource-accounting.md#2-interfaces-and-authority) | requires material grant | native operation or fresh object inspection |
| #R01 | [A40#P01](../01-Authority-and-execution/04-ARC-GHO-A01-000040-Workspace-isolation-and-disposal.md#2-interfaces-and-authority) | requires isolation | object access |
| #R01 | [A40#P02](../01-Authority-and-execution/04-ARC-GHO-A01-000040-Workspace-isolation-and-disposal.md#2-interfaces-and-authority) | requires protected installation | retaining a pin or authorized working objects |
| #R02 | [A30#P02](../01-Authority-and-execution/03-ARC-GHO-A01-000030-Attempt-clocks-and-time-limits.md#2-interfaces-and-authority) | requires subject time | event and reconstruction dating |
| #R01 | [A70#P01](01-ARC-GHO-A01-000070-Source-service-and-evidence-of-origin.md#2-interfaces-and-authority) | prohibits direct API call | all profiles |
| #R01 | [A80#R02](02-ARC-GHO-A01-000080-Observer-identity-and-population-closure.md#1-arc-gho-a01-000080-observer-identity-and-population-closure) | requires released subject | binding a normal object context |
| #R01 | [A110#R04](05-ARC-GHO-A01-000110-Material-measurement-and-classification.md#1-arc-gho-a01-000110-material-measurement-and-classification) | requires actual method edition | binding material work |

## 4. Invariants and challenges

**4.1.** `#I01` One measurement context carries a single repository and object format. Missing objects never supply a proved empty graph or a completed selection.

**4.2.** `#V01` Test #R01 with a full 64-digit object beginning with a valid 40-digit spelling. Require the complete matching format. Test #R02 with ordinary members a,b changing to b,c and a tree held fixed. Return the changed day and withdrawal concern even at count two. Remove a parent and retain only independently proved tree work.

**Boundary choice.** Resolving the default head in each worker reduces retained state but lets one attempt span different graphs. A shared immutable snapshot is equivalent only if its ID, membership, method binding and later access remain provable.
