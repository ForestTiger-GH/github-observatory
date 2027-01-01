# Which repositories enter the answer?

In the candidate reader a population is evidence in its own right. The reader establishes the expected subjects before counting the values that survived measurement.

1. Choose dated or fixed membership.
2. Check assignments and combine groups.
3. Distinguish an empty selection and an unqualified view.

## 1. Bind the subjects

**1.1.** `H-READ-ROSTER` **FIXED.** Realize [W-DAILY-POPULATION](../../02-What/06-Reader-results/01-Repository-profiles-and-selection.md#2-expected-subjects) and [W-ELIGIBLE-SET](../../02-What/06-Reader-results/01-Repository-profiles-and-selection.md#3-filters-incomplete-discovery-and-empty-sets) under [W-PRESENCE](../../02-What/02-Repository-population/01-Repository-identity-and-discovery.md#3-what-survives-another-attempt). For each requested date with repository_ids omitted, recover the named traversal's scope, clock, control and distinct positive repository_present IDs. Check count agreement and reject contradictions, including an explicit negative under incomplete discovery. Keep independently admitted positives on an incomplete or missing traversal, with an unknown-population flag for that date. Keep the flag through filtering even when all known members are removed. A failed page supplies no additional members by itself.

Start the denominator from that selection. Never derive it from the amounts found. Preserve absent days. Reading a recorded presence for an explicit subject still requires the actual value. Absence from a complete roster can answer a set question without creating a recorded zero.

**Check.** The only proved positive on an incomplete date has two views. The eligible subtotal is two from one subject with unknown expected count. Exclude that ID by sector and there is no subtotal. The flag contributes no subject. Restricting to complete dates could support a different, smaller comparison.

**1.2.** `H-FIXED-SET` **FIXED.** Realize [W-EXPLICIT-POPULATION](../../02-What/06-Reader-results/01-Repository-profiles-and-selection.md#2-expected-subjects) and [W-COMMON-POPULATION](../../02-What/06-Reader-results/01-Repository-profiles-and-selection.md#4-comparing-populations). Validate an explicit collection before membership filtering. Accept only positive integers excluding Booleans or their canonical ASCII decimal strings without sign, padding or whitespace. Reject a bare string. Normalize to stable ID and deduplicate. Apply every ID once on every requested date, even with no catalog entry or no scan. The empty collection selects none. Record the original IDs, construction rule and dates.

For a fixed union or intersection of dated rosters require all input sets from [H-READ-ROSTER](02-Repository-selection-and-overlapping-groups.md#1-bind-the-subjects) complete or independently proved for that scope. Form the set, retain entrants, departures and dates excluded or added relative to each roster and apply it as explicit. Without the proof offer a separately named fixed set of identified IDs. Report survivor restriction on an intersection. No claim follows for unseen subjects.

**Check.** Two rosters 11,12 then 12,13 supply four dated ID-days. A fixed intersection supplies two, the union six. The explicit input 11,12,12,13 also supplies six. A complete answer for 12 can survive a missing page that defeats the union. Today's roster would be convenient for change in today's subjects alone.

## 2. Intersect the declared axes

**2.1.** `H-PORTFOLIO-EDITION` **FIXED.** Realize [W-MAPPING-INPUT](../../02-What/06-Reader-results/04-Portfolio-and-material-mappings.md#2-grouping-editions) and [W-MAPPING-EDITION](../../02-What/06-Reader-results/04-Portfolio-and-material-mappings.md#2-grouping-editions). Bind one authorized repository assignment, sector order, project membership, analytical cohort definition, material view and applicable type mapping edition to the common reading. Check the original entries for duplicate keys and duplicate IDs before building lookups. Require exact unique selector keys, one entry per declared ID with at most one sector, distinct valid project references and explicit cohort sets. Check sector references and the complete display order. Require unique nonempty labels separately for sectors, sector chart names, all projects and cohorts together, and material views. Reject conflicting assignments and missing required references. Keep an unselected mapped ID outside the roster.

Hold affected selections on failure. Isolate a defect confined to graphical encoding from independently proved membership. To read again after an assignment change, replace the whole affected mapping in a new reading and recompute all dependent dates. To reproduce, recover the original mapping. A dated classification requires dated authority. File modification times and changes of read mapping supply no measured role history.

**Check.** Seven events move from Business to Trading under a revised assignment. The total stays seven. An invalid color alone can prevent an image while preserving that membership answer. A duplicate assignment with two sectors defeats it.

**2.2.** `H-PORTFOLIO-FILTER` **FIXED.** Realize [W-PRIMARY-SECTOR](../../02-What/06-Reader-results/04-Portfolio-and-material-mappings.md#1-portfolio-assignments) and [W-COHORT-UNION](../../02-What/06-Reader-results/04-Portfolio-and-material-mappings.md#1-portfolio-assignments) using [H-PORTFOLIO-EDITION](02-Repository-selection-and-overlapping-groups.md#2-intersect-the-declared-axes). On each date start with [H-FIXED-SET](02-Repository-selection-and-overlapping-groups.md#1-bind-the-subjects) when supplied, otherwise [H-READ-ROSTER](02-Repository-selection-and-overlapping-groups.md#1-bind-the-subjects). For each distinct ID take its single primary sector or the Others fallback. Preserve assigned Others, absent entry and unset sector separately. Require others last in display order. Accept collections of exact keys in sectors and cohorts. Reject a bare string and unknown keys. A missing or empty restriction imposes no filter on its axis.

Take the union within the sector selection. Intersect it with the union of selected project and analytical cohort sets and with the initial set. Keep before and after counts and unresolved membership separately. Count every ID once. Projects alone can supply display symbols. A group called private proves no access right. Repeating the work by group then adding is valid only for disjoint contributions or after removing overlaps.

**Check.** Two projects with six and four IDs and one shared ID select nine subjects before sector filtering. If only the shared ID supplies six views their union has six. Excluding its sector removes that contribution from both. The key `Private` fails where `private` is defined.

## 3. Decide what selection proves

**3.1.** `H-EMPTY-SET` **FIXED.** Realize [W-EMPTY-SELECTION](../../02-What/06-Reader-results/01-Repository-profiles-and-selection.md#3-filters-incomplete-discovery-and-empty-sets) after the operation is valid. For known zero selected scopes report zero measured and zero expected. Return complete with exact empty zero for an additive sum, positive membership count, explicit path-days sum or sum of extensive numeric stocks. Tag the empty origin. For a valid single-subject operation removed by the filter, such as a push instant, unique audience, rolling item or unreduced path count, return not_applicable without a value. Keep a nonempty selection with all units proved inapplicable distinct, also without a value. An unresolved roster cannot pass the emptiness test.

**Check.** A known empty sector can contribute zero to a portfolio views sum. It has no zero push instant. A zero measured on a member has a contributing scope. Refusing every empty sum would lose reconciliation across valid sectors.

**3.2.** `H-MATERIAL-VIEW` **FIXED.** Guard [W-VIEW-CANDIDACY](../../02-What/06-Reader-results/04-Portfolio-and-material-mappings.md#1-portfolio-assignments) after [H-PORTFOLIO-FILTER](02-Repository-selection-and-overlapping-groups.md#2-intersect-the-declared-axes). Intersect declared candidates with measured evidence under a defined correspondence. For cognitive_knowledge_bases require identified qualifying knowledge material. For documentation_knowledge_production require observed qualifying changes to documentation or knowledge. For programming require measured implementation or explicitly qualifying executable material. Preserve units, exclusions and support. With no valid correspondence show candidates and direct quantities only. Require a separate definition and evidence before promoting another proxy.

**Check.** A candidate with 20 identified documentation lines added and 800 generated lines can support a qualified 20. Counting 820 as knowledge produced or treating a matching project name as proof of programming fails.
