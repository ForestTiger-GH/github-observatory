# Archive representation and exact expansion

A blank can remove a value, repeat a key or represent an omitted zero. The archive interpreter makes that distinction once for a reader, a producer and a checker.

Candidate allocation · GHO / A01 · A140 · same Git edition for all references. Scope covers admitted calendar, state, catalog and dated description forms and controlled candidates, including permitted earlier spellings. Narrower conditions apply at each use.

1. Locate the decisions and their enforcement.
2. Check the input, outcome and limits of each port.
3. Follow the authorized dependencies and exclusions.
4. Test the boundary and the alternative.

## 1. ARC-GHO-A01-000140 Archive representation and exact expansion

**1.1.** `#R01` **FIXED.** Decides and enforces [H-ARCHIVE-INPUT](../../03-How/04-Evidence-reconciliation/03-Archive-files-and-logical-records.md#1-bind-the-input), [H-ARCHIVE-TYPES](../../03-How/04-Evidence-reconciliation/03-Archive-files-and-logical-records.md#1-bind-the-input), [H-CALENDAR-KEY](../../03-How/04-Evidence-reconciliation/03-Archive-files-and-logical-records.md#2-resolve-calendar-evidence), [H-CALENDAR-PROOF](../../03-How/04-Evidence-reconciliation/03-Archive-files-and-logical-records.md#2-resolve-calendar-evidence), [H-STATE-FILE](../../03-How/04-Evidence-reconciliation/03-Archive-files-and-logical-records.md#3-resolve-state-blocks), [H-METADATA-FILES](../../03-How/04-Evidence-reconciliation/03-Archive-files-and-logical-records.md#4-resolve-descriptive-files), [H-CSV-WRITE](../../03-How/04-Evidence-reconciliation/03-Archive-files-and-logical-records.md#5-emit-canonical-bytes). Own input recognition, physical keys, field types, record boundaries, controls, order and canonical emission. Validate the applicable edition, complete header, path and sequence before delivering typed rows. Require original context for any inherited field. Return qualified physical evidence or a bounded defect. No repair by choosing a convenient parser.

**1.2.** `#R02` **FIXED.** Decides and enforces [H-FORM-ORDER](../../03-How/04-Evidence-reconciliation/05-Sparse-values-and-empty-channels.md#1-interpret-each-carrier-once), [H-SCALAR-RESTORE](../../03-How/04-Evidence-reconciliation/05-Sparse-values-and-empty-channels.md#2-recover-a-scalar), [H-VECTOR-RESTORE](../../03-How/04-Evidence-reconciliation/05-Sparse-values-and-empty-channels.md#3-resolve-a-vector-at-its-own-grain), [H-EMPTY-FLOW](../../03-How/04-Evidence-reconciliation/05-Sparse-values-and-empty-channels.md#4-expand-an-empty-channel), [H-COMPACT-WRITE](../../03-How/04-Evidence-reconciliation/05-Sparse-values-and-empty-channels.md#5-compact-only-after-deciding-the-evidence). Own the inverse of each compact local form. Require exact premises on grain, measure, counterpart and coverage, including supplied support when needed. Test a new encoding by independent read-back in preserved record context. Report lost meaning before any output becomes eligible. The caller must qualify cross-record dependencies separately.

## 2. Interfaces and authority

**2.1.** `#P01` **Decode.** Accept a pinned, authorized archive view with its exact selection, applicable definitions and predecessor context. Return typed record identities, original evidence and local omissions or a defect bound to its true scope. Never substitute a different version. The caller supplies the input and controls access. Apply #R01.

**2.2.** `#P02` **Resolve.** Given typed records and the qualified basis of an omission, return its precise logical facts and surviving unknowns. Return unresolved on insufficient support. A free-standing row stripped of its premise cannot prove zero. Apply #R02.

**2.3.** `#P03` **Encode and reopen.** Take the complete logical group, preservation constraints and adjacent repetition context. Produce candidate bytes or an explicit refusal. Reopen to compare the represented facts and actual byte extent including changed neighbors. Require matched semantics before accepting a saving. No direct file installation. Apply #R01, #R02.

## 3. Direct dependencies

This role provides the stated interface. It initiates no calls to other elements in this allocation.

## 4. Invariants and challenges

**4.1.** `#I01` Independent implementations must recover equal keys, amounts, proof and absences at the same scope. A typed zero and an unanswered question have different representations or different provable context.

**4.2.** `#V01` Test #R01 with a changed repeated field followed by another repeat. Ensure the second effective key survives or reject the encoding. Test #R02 with a proved omitted pair beside an unsupported blank and a zero census without flow proof. The first alone supplies a pair of zeros.

**Boundary choice.** Independent parsers per consumer would avoid sharing a decoder defect but could disagree on repeat context. Keep one interpretation contract and challenge it by independent derivation from original facts. Permit a different encoding only after a complete inverse and a supported edition transition.
