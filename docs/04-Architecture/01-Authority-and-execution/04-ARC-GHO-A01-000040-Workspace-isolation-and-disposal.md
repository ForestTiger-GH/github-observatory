# Workspace isolation and disposal

Two different names can reach the same directory. To keep proof out of a release and a measured program out of execution, the workspace manager binds the actual storage and execution objects.

Candidate allocation · GHO / A01 · A40 · same Git edition for all references. Scope covers controlled local inputs, temporary work, protected continuity, previews and checkout operations on either host. Narrower conditions apply at each use.

1. Locate the decisions and their enforcement.
2. Check the input, outcome and limits of each port.
3. Follow the authorized dependencies and exclusions.
4. Test the boundary and the alternative.

## 1. ARC-GHO-A01-000040 Workspace isolation and disposal

**1.1.** `#R01` **FIXED.** Decides and enforces [H-WORK-ROOTS](../../03-How/01-Run-control/02-Authority-and-workspace-isolation.md#2-source-work-and-admissible-outputs). The manager owns checked locations, permitted users, exclusion and the association between each handle and its actual object. Keep a restricted generation for the attempt or the longer authorized historical job. A local file transaction requires both a valid binding and the owning participant's decision on the change. A handle cannot authorize a different operation. Prevent execution or automatic transformation of measured content.

**1.2.** `#R02` **FIXED.** Decides and enforces [H-WORK-LIFETIME](../../03-How/01-Run-control/02-Authority-and-workspace-isolation.md#3-interruption-and-retirement). The manager closes access, drains or isolates outstanding work and verifies removal of authorized temporary copies. The custodian decides unresolved disposition. Stop reuse on lost protection even if cleanup failed. Separate the permitted lifetime of a job, a pending write and a retained observation. Losing the first cannot authorize removal of the other two.

## 2. Interfaces and authority

**2.1.** `#P01` **Isolated access.** Require the intended role, actual root, purpose, operation and branch or edition where relevant. Check identity, containment, aliases, protection and access before returning a scoped read or work handle. Include object reads without checkout and bounded native execution under controlled configuration. Inspect without executing inputs. Hold a changed binding and any dependent result. Apply #R01.

**2.2.** `#P02` **Controlled change.** On an authorized handle take an exact scope, protected starting state, intended bytes or absence, lifetime and required exclusion. Require prior content validation and a delivery check on any newly visible result. Reserve privately, then install and verify under the required exclusion. Return a read-back witness or actual refusal, interruption or uncertainty. Fence mixed results. A multi-file operation needs caller-defined recovery before use. A local change cannot operate a remote reference. Apply #R01.

**2.3.** `#P03` **End or transfer.** Accept the actual reader and worker set, surviving obligations and permitted retention. Return independently established closures, continuing holds and custody acknowledgments. Never credit disposal of an unknown copy. Restrict a delayed operation even after a handle is closed. Apply #R02.

## 3. Direct dependencies

| From | To | Relation | When |
| --- | --- | --- | --- |
| #R01 | [A20#P01](02-ARC-GHO-A01-000020-Operation-grants-and-recipient-disclosure.md#2-interfaces-and-authority) | requires act check | binding and use of each location |
| #R01 | [A50#P02](05-ARC-GHO-A01-000050-Execution-host-and-local-storage-guarantees.md#2-interfaces-and-authority) | requires identity and exclusion | local binding or protected file operation |
| #R01 | [A50#P03](05-ARC-GHO-A01-000050-Execution-host-and-local-storage-guarantees.md#2-interfaces-and-authority) | requires controlled execution | native access |
| #R01 | [A20#P02](02-ARC-GHO-A01-000020-Operation-grants-and-recipient-disclosure.md#2-interfaces-and-authority) | requires content decision | persistent output or outgoing result |
| #R01 | [A20#P03](02-ARC-GHO-A01-000020-Operation-grants-and-recipient-disclosure.md#2-interfaces-and-authority) | requires clearance | new exposure |
| #R02 | [A50#P03](05-ARC-GHO-A01-000050-Execution-host-and-local-storage-guarantees.md#2-interfaces-and-authority) | requires worker disposition | completion, cancellation or loss of protection |
| #R02 | [A50#P02](05-ARC-GHO-A01-000050-Execution-host-and-local-storage-guarantees.md#2-interfaces-and-authority) | requires verified closure or isolation | disposal or handoff |
| #R02 | [A20#P01](02-ARC-GHO-A01-000020-Operation-grants-and-recipient-disclosure.md#2-interfaces-and-authority) | requires disposal authority | before removal |
| #R02 | [A10#P02](01-ARC-GHO-A01-000010-Operator-mandate-and-custody-of-unresolved-work.md#2-interfaces-and-authority) | requires custody | residue or continuing duty |

## 4. Invariants and challenges

**4.1.** `#I01` A pending publication, accepted progress, transient source and public tree cannot alias. A control on the receiver cannot undo an earlier public transfer.

**4.2.** `#V01` Exercise #R01 by substituting the accepted-progress directory for the pending root after opening it. Stop any unprotected write. Under #R02 leave a possibly sent operation after a worker vanishes. Quarantine its workspace, preserve the permitted witness separately and keep the external question open.

**Boundary choice.** A private directory per process is simpler until the name changes or a subprocess outlives the parent. Accept fixed names without repeated resolution only under demonstrated object stability, exclusion and bounded descendants.
