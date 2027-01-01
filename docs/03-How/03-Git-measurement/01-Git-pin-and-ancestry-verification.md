# Pinning a Git source and proving its ancestry

A head name can move between requests. Resolve it once for the repository, then require every object used in the measurement to belong to that acquisition. A matching file tree can justify file work without identifying a single missing parent.

These candidate decisions apply to the December 2026 normal and historical Git profiles. They separate access, pin resolution, closure of the graph and verification of an empty source.

1. Choose the authorized object population and format.
2. Resolve a nonempty pin or a scoped empty result.
3. Prove reachability through every parent.
4. Keep independently established results when a proof fails.

## 1. Bind repository and object format

**1.1.** `H-OBJECT-CONTEXT` **FIXED.** Realize [W-GIT-PIN](../../02-What/03-Measured-quantities/05-Git-graph-and-dated-populations.md#1-pinning-one-source) and [W-GIT-IDENTITY](../../02-What/03-Measured-quantities/05-Git-graph-and-dated-populations.md#1-pinning-one-source) for each authorized ID. Use [H-SCAN-HANDOFF](../02-Source-acquisition/02-Discovery-pages-and-membership-proof.md#4-continue-after-a-partial-or-changed-scan) for the normal work set or [H-SELECTOR](../02-Source-acquisition/01-Observer-and-repository-resolution.md#3-resolve-a-request) for a selected historical job. Apply [H-ACT-GRANT](../01-Run-control/02-Authority-and-workspace-isolation.md#1-rights-at-the-point-of-use), [H-WORK-ROOTS](../01-Run-control/02-Authority-and-workspace-isolation.md#2-source-work-and-admissible-outputs) and [H-MATERIAL-CHARGE](../01-Run-control/05-Execution-bounds-and-replay-order.md#2-capacity-before-use) before touching private objects. Bind [H-MATERIAL-EDITION](06-Path-classification-and-edition-changes.md#1-bind-the-effective-policy) for material work. In normal auto mode prefer authorized, adequately bounded native access. If that path is unavailable, use a permitted service response only for the claims it independently proves. In always mode require native proof for the selected Git work. In never mode perform no native access and report the unsupported part as a gap. Do not retry on a different profile implicitly. Bind the ID, permitted access mode, acquisition or plan, source object format and effective measurement settings. Verify the selected identity when resolving by name. Do not initialize a working object store from a default format before the source format is known.

| Source format | Complete object value | Check on every use |
| --- | --- | --- |
| SHA-1 | 40 hexadecimal digits | Require the selected store, pin, commit, parents, tree and entries in this format. |
| SHA-256 | 64 hexadecimal digits | Require that same agreement at full width. No prefix conversion. |

Normalize ASCII hexadecimal case for object equality. Require a present object of the expected type or a valid reference of the declared kind. Treat a null endpoint sentinel separately. Reject wrong width, ambiguous abbreviations, incompatible store or an unexpected type. The same bytes or object value in another repository do not combine the two observations. Keep pins and resolution names in protected work. A branch name never becomes a measurement dimension.

**Check.** A 64-digit commit beginning with the exact digits of a 40-digit commit passes only in its own format at full width. An old store for the other format must be isolated or replaced under authority. A universal 40-digit representation would be shorter but could join different objects. Consider translation only with proved correspondence through all affected objects.

## 2. Acquire one pin

**2.1.** `H-RESOLVE-PIN` **FIXED.** Realize [W-GIT-RESOLUTION](../../02-What/03-Measured-quantities/05-Git-graph-and-dated-populations.md#1-pinning-one-source) and [W-GIT-EMPTY](../../02-What/03-Measured-quantities/05-Git-graph-and-dated-populations.md#2-reachability-evidence) in [H-OBJECT-CONTEXT](01-Git-pin-and-ancestry-verification.md#1-bind-repository-and-object-format). For a new acquisition ask for the default head under the selected authority. Require a matching ID and one unambiguous default commit. Bind the commit, its verified root tree, count evidence and acquisition. For a nonempty result require a positive reachable count compatible with the selected graph. Check any supplied total against the proved set before finalizing membership. A graph may establish the count directly. On a historical resume resolve the retained pin rather than adopting today's default.

| Observation | Outcome |
| --- | --- |
| Authenticated explicit empty result and no conflicting references | Proved empty in that scope |
| Successful complete empty public advertisement with no default under public-only selection | Proved empty for the advertised public scope alone |
| Missing default beside a tag, incomplete advertisement, denied access, conflicting identity or inconsistent empty indication | Unresolved. No new empty measurement. |
| Qualified root commit selecting an empty tree | Nonempty graph with an actual selectable tree |

A proved empty repository yields zero observed reachable commits and no tracked paths. It can support an empty event census within a proved interval. It provides no historical tree to select. Do not synthesize a root commit. On unresolved access leave the previous evidence alone and identify the missing witness. Reattempt only under a current grant. A retry of a pinned read uses the original object. A new default starts a new acquisition if authorized.

**Check.** A root commit with an empty tree gives one reachable commit and zero files. The explicit empty case has zero of each. A denied lookup supplies neither. Guessing empty whenever the default is missing would close more dates but lose the ability to distinguish a real gap. Change only with equivalent positive source evidence.

## 3. Prove closure

**3.1.** `H-ANCESTRY` **FIXED.** Realize [W-GIT-CLOSURE](../../02-What/03-Measured-quantities/05-Git-graph-and-dated-populations.md#2-reachability-evidence) for the selected commit in [H-RESOLVE-PIN](01-Git-pin-and-ancestry-verification.md#2-acquire-one-pin). Require a complete enumeration under that pin. With native access use canonical commit objects in the bound store, including the actual parent headers in order. Disallow replacement history, grafted ancestry and shallow stopping points. With a permitted source interface require the equivalent full ordered edges for every member, completing any nested pagination as well as the outer enumeration. Observe the same read and retry limits. Never treat a shortened list of returned parents as evidence that the final edge was reached.

1. Start a protected work set with the pin. For each requested identity verify a single consistent commit record, tree reference, usable committer instant and full ordered list of parents. Check the tip's tree against the pin. Missing or contradictory inputs prevent an exact census.
2. Traverse all parents, including those outside the date window. Track the active ancestry separately from completed identities. An edge back into active ancestry is a cycle. An edge to a completed ancestor reuses that member. Preserve the parent sequence even though membership uses a set.
3. Close only with no unresolved edge. Compare the reached set to the claimed enumeration in both directions and compare its cardinality to each applicable source total. Ignore unrelated inventory in a local store. An unrelated record inside a claimed exact population invalidates that claim. Keep the verified population and comparison evidence within the protected scope.

**Check.** For a merge of B and C both descended from A, require four members including the merge. Returning the merge, B and A with a reported count of three cannot suffice even if a truncated interface shows only B as parent. A traversal by reported count alone would cost less. Use it only with independent attestation identifying the exact members and every ordered edge.

## 4. Separate the surviving claims

**4.1.** `H-GRAPH-LIMIT` **FIXED.** Guard [W-GIT-CLOSURE](../../02-What/03-Measured-quantities/05-Git-graph-and-dated-populations.md#2-reachability-evidence) and [W-UNPROVED-RENEWAL](../../02-What/04-Evidence-preservation/06-Git-census-replacement-and-verification.md#3-lost-comparison-evidence) on an interrupted, disputed or repeated traversal. Pass the successful [H-ANCESTRY](01-Git-pin-and-ancestry-verification.md#3-prove-closure) result to event and state selection. If closure fails, withhold exact counts, membership renewal and dependent comparisons. Retain the proved scope and reason. A separately verified pinned tree can still support observed tree work even when ancestry is incomplete. A selected historical tree additionally needs the full selection proof through the first qualifying state. Never turn a later page from another head into a completion of the old one.

On recovery identify the original object context, surviving work and remaining authorization. Fetch missing objects only within the still-valid pin and limits. Otherwise leave the affected claim unresolved. A fresh acquisition can produce new evidence for a new comparison. It cannot provide the missing edges of a different observed graph by agreement of totals.

**Check.** Two tips name the same tree. One graph is complete and the other is missing a parent. The second can have an exact file count with no exact current reachability. Refusing both would simplify recovery but lose an independent tree measurement. Hold both when their shared tip or tree binding itself fails.
