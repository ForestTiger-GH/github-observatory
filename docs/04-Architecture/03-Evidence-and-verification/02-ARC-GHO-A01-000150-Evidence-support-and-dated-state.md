# Evidence support and dated state

A confirmation can depend on an older body without becoming a measurement at the date of that body. The support evaluator resolves the entire dependency before permitting a correction.

Candidate allocation · GHO / A01 · A150 · same Git edition for all references. Scope covers current and historical stock, controls on measured units, dated observations and reconstructed ranges in a single edition. Narrower conditions apply at each use.

1. Locate the decisions and their enforcement.
2. Check the input, outcome and limits of each port.
3. Follow the authorized dependencies and exclusions.
4. Test the boundary and the alternative.

## 1. ARC-GHO-A01-000150 Evidence support and dated state

**1.1.** `#R01` **FIXED.** Decides and enforces [H-MEASURED-UNITS](../../03-How/04-Evidence-reconciliation/04-Control-selection-and-subtotals.md#1-interpret-the-control), [H-FACT-JOIN](../../03-How/04-Evidence-reconciliation/04-Control-selection-and-subtotals.md#2-locate-support-before-inheriting-anything), [H-SCALAR-CHOICE](../../03-How/04-Evidence-reconciliation/04-Control-selection-and-subtotals.md#3-reconcile-additive-contributions), [H-COUNT-BALANCE](../../03-How/04-Evidence-reconciliation/04-Control-selection-and-subtotals.md#3-reconcile-additive-contributions), [H-SUBTOTAL](../../03-How/04-Evidence-reconciliation/04-Control-selection-and-subtotals.md#4-preserve-the-limited-reading). Determine the exact contributing population and applicable controls. Separate common evidence, exceptions and independent totals. Resolve admitted scalar choice, balances and subtotal retention across the affected scope. Fail the affected join on incompatible grain even if two amounts match.

**1.2.** `#R02` **FIXED.** Decides and enforces [H-VECTOR](../../03-How/04-Evidence-reconciliation/06-State-selection-and-correction-survival.md#1-identify-the-whole-state), [H-STATE-WITNESS](../../03-How/04-Evidence-reconciliation/06-State-selection-and-correction-survival.md#2-locate-a-dated-witness), [H-COHORT-READ](../../03-How/04-Evidence-reconciliation/06-State-selection-and-correction-survival.md#3-determine-shared-support), [H-COHORT-WRITE](../../03-How/04-Evidence-reconciliation/06-State-selection-and-correction-survival.md#3-determine-shared-support), [H-LAST-EVIDENCE](../../03-How/04-Evidence-reconciliation/06-State-selection-and-correction-survival.md#4-resolve-missing-dates), [H-STATE-CORRECTION](../../03-How/04-Evidence-reconciliation/06-State-selection-and-correction-survival.md#5-preserve-later-observations). Own the meaning of whole vectors, individual and grouped confirmations, carry and the preservation set after an edit. Expand the affected chain before changing an anchor. Rebuild dependent bodies with their proper clocks across years. Compare possible group savings in complete context. Preserve individual precision.

**1.3.** `#R03` **FIXED.** Decides and enforces [H-RANGE-LOOKUP](../../03-How/04-Evidence-reconciliation/07-Reconstruction-intervals-and-tree-proofs.md#1-find-the-supported-dates), [H-TREE-RELATION](../../03-How/04-Evidence-reconciliation/07-Reconstruction-intervals-and-tree-proofs.md#2-compare-the-selected-trees), [H-TREE-LIMIT](../../03-How/04-Evidence-reconciliation/07-Reconstruction-intervals-and-tree-proofs.md#2-compare-the-selected-trees), [H-RANGE-JOIN](../../03-How/04-Evidence-reconciliation/07-Reconstruction-intervals-and-tree-proofs.md#3-resolve-overlaps), [H-RANGE-EDIT](../../03-How/04-Evidence-reconciliation/07-Reconstruction-intervals-and-tree-proofs.md#4-revise-only-the-authorized-span). Own date and tree interval interpretation, precedence, intrinsic limits and clipping. Require the exact domain including absent endpoints. Reopen every residual segment and its controls after a split. Never let a reconstruction overwrite an independent observed confirmation.

## 2. Interfaces and authority

**2.1.** `#P01` **Support.** Accept a typed record set or candidate logical facts, scope, coverage, quantities and required operation. Return the admitted unit set, balances, limitations and exceptions or exact reason for incompatibility. Resolve sparse facts only with their evidence. Report unknown when coverage cannot be established. Apply #R01.

**2.2.** `#P02` **State and dependencies.** Resolve one family and subject through the required bodies, confirmations, exceptions and intervening gaps. Return actual body, supported date, origin, precision, unresolved parts and dependents. For an authorized proposed change return the full logical preservation set and qualifying encoding choices. No authority to commit. Apply #R01, #R02.

**2.3.** `#P03` **Interval evidence.** Return the exact admissible support on supplied boundaries, tree and exclusions, with logical replacements or residuals for a proposed edit. Separate a retriable omission from a proved intrinsic limit. A carrier date is insufficient without matching scope. Apply #R01, #R03.

## 3. Direct dependencies

| From | To | Relation | When |
| --- | --- | --- | --- |
| #R01, #R02, #R03 | [A140#P02](01-ARC-GHO-A01-000140-Archive-representation-and-exact-expansion.md#2-interfaces-and-authority) | requires omission meaning | compact inputs |
| #R02, #R03 | [A140#P03](01-ARC-GHO-A01-000140-Archive-representation-and-exact-expansion.md#2-interfaces-and-authority) | requires exact encoding comparison | proposed representation change |

## 4. Invariants and challenges

**4.1.** `#I01` An edit can change the spelling of an unaffected fact only while preserving its prior support and meaning. The caller supplies a common immutable context for the entire dependency set.

**4.2.** `#V01` Exercise #R01 with equal totals and different contributors. Refuse an unsupported intersection. Exercise #R02 by correcting December four to five. Preserve a later confirmation of four at its own instant. Under #R03 start proof on 2 March and reject a zero for 1 March even with identical adjoining days.

**Boundary choice.** A single lookup for the nearest earlier row is cheaper, but it can carry a failed family or move a limit past its evidence. Permit a narrower search when a verified dependency boundary excludes all other contributors.
