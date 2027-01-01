# Which material could change the answer?

The candidate reader answers two questions. An assigned total depends on the recorded buckets. A resolved total also depends on whether a missing classification could admit more material.

1. Choose the reading vocabulary.
2. Validate the joint predicate.
3. Test the unresolved remainder.

## 1. Translate recorded coordinates

**1.1.** `H-READ-LABELS` **FIXED.** Realize [W-READ-MAPPINGS](../../02-What/06-Reader-results/04-Portfolio-and-material-mappings.md#3-material-reading-profile) and [W-ROLE-GROUP](../../02-What/06-Reader-results/04-Portfolio-and-material-mappings.md#3-material-reading-profile) in the edition selected by [H-PORTFOLIO-EDITION](02-Repository-selection-and-overlapping-groups.md#2-intersect-the-declared-axes). Expand every file type in the reference table to its single language and format group, or use the declared replacement edition with the same uniqueness checks. Reject duplicate assignments. Supply unknown for a missing mapping. Keep none as an affirmative absence of language. Translate both data and collected_data to Data for role_group. Keep every other role's own spelling. Apply these functions to each recorded [H-MATERIAL-BUCKET](../03-Git-measurement/06-Path-classification-and-edition-changes.md#3-decide-the-role-and-tuple) tuple on every selected date, retaining the original tuple and measurement edition.

Do not infer a path, rerun a classifier, or assign provider bytes through this translation. Rebind the label functions after a map edit. A historical reclassification by path instead needs a proved transformation or new measurement.

**Check.** Type h gives Source Code and unknown language. Type csv gives Tabular Data and none. With 2,291 data files and 1,468 collected_data files the group has 3,759. Replacing the first role with the group would lose the narrower answer.

## 2. Reject a question that cannot be asked

**2.1.** `H-QUERY-PREDICATE` **FIXED.** Realize [W-FILTER-VALIDITY](../../02-What/06-Reader-results/04-Portfolio-and-material-mappings.md#4-which-contributions-match) before selection. Require at most one exact nonempty literal per allowed axis in dimensions. Reject duplicate, misspelled or extraneous axes, invalid types, controls and illegal values. For material allow file_type, role, kind, language, format_group and role_group. Use the vocabulary of the stored edition and [H-READ-LABELS](03-Material-predicates-and-unresolved-contributions.md#1-translate-recorded-coordinates). Check that at least one permitted assignment can satisfy the conjunction, independently of observed frequencies. Respect the type to language and format functions and the role to group function. Keep any known restriction. Drop a redundant implied predicate only after agreement, preserving an exact stored triple and its specific control.

For provider language bytes allow an optional literal item in the provider grammar under [H-LANGUAGE-INPUT](../02-Source-acquisition/03-Descriptions-counters-and-language-responses.md#4-acquire-the-language-map). For a rolling item require that family's item grammar under [H-NAVIGATION-LABEL](../02-Source-acquisition/05-Rolling-lists-and-navigation-eligibility.md#2-qualify-an-original-label), exact spelling and permitted access. For other metrics admit no dimension. Reject require_resolved outside a material selection with at least one predicate. In that mode reject the literal unknown on a required axis.

**Check.** Python and py can accompany an exact tuple. Python and csv cannot. A controlled language python fails before looking for a number. The same spelling can be a provider key. Filtering only existing rows would turn an invalid question and a valid empty match into the same result.

## 3. Establish what remains possible

**3.1.** `H-RESOLUTION-BOUND` **FIXED.** Realize [W-RESOLVED-READ](../../02-What/06-Reader-results/04-Portfolio-and-material-mappings.md#4-which-contributions-match) under [H-CLASS-COMPARISON](../03-Git-measurement/06-Path-classification-and-edition-changes.md#4-decide-comparability-before-reuse). Use the ordinary assigned intersection by default. When require_resolved is true keep the amounts supplied for definite matches. Defer any zero inferred solely from the absence of a match. Inspect each remaining joint contribution and limitation under [H-QUERY-PREDICATE](03-Material-predicates-and-unresolved-contributions.md#2-reject-a-question-that-cannot-be-asked).

1. Keep all known coordinates fixed, including other and none. A definite mismatch on any required axis excludes this fact. Unknown on an unrelated axis cannot defeat an established match.
2. For an unknown stored type consider admissible resolved types with their dependent labels together. For an unknown role use each possible role with its group. Respect kind constraints. For an unresolved label on a **known** type keep that type and its known labels. Test the unknown label against its permitted vocabulary. Other types occurring in the table need not exemplify every possible resolution of that label. Require the whole conjunction to be possible in one resolution.
3. For each possible additional match retain the unresolved amount once, even with multiple unknown axes. A proved zero cannot increase the total. A missing amount, incomplete support capable of containing a match or a possible positive prevents exactness. A bound on possible additions is separate from the observed subtotal.
4. Apply [W-VECTOR-ZERO](../../02-What/04-Evidence-preservation/03-Sparse-amounts-and-empty-channels.md#2-sparse-detail) per scope. Use the zero from an exhaustive but empty assigned intersection only if the resolved selection is also proved to contribute zero. If any additional positive contribution remains possible and there is no definite supplied amount, return a partial scope with no amount. Count no supplier for it. Preserve an independently supported amount on definite matches, even a measured zero, as a contribution despite the unresolved remainder.

Revisit on new evidence about dependencies or a changed mapping. Treating every unknown as material would suppress exact answers even where a known coordinate excludes all of it.

**Check.** Seven h files with unknown role and language can affect a Python implementation count by at most seven files. Their known type excludes them from a py-only count. For a language-only question about none, the unknown language on h still needs resolution even if the other Source Code rows all name languages. Replace seven by a proved zero and the exposure to additional files disappears. Remove the measurement instead and uncertainty remains.

For one exhaustive files_present vector with just seven (py, unknown, text) paths, asking for py and implementation gives assigned zero. With require_resolved the possible range is zero through seven. Both value fields are absent, with zero measured scopes of one. In a separate changed-lines question with a measured zero for matching implementation and seven lines of unknown role, retain the partial zero with one supplier of one. Treating the lower end of either range as an observation would erase the distinction.
