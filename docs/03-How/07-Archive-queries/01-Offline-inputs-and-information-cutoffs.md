# Which question can this archive answer?

The candidate reader takes one bounded offline question. A date inside the data and the date when someone could have read the answer require different evidence.

1. Choose an edition and an audience.
2. Bind the reporting interval.
3. Build a profile from separate questions.

## 1. Establish the reading

**1.1.** `H-READ-ROOT` **FIXED.** Realize [W-READ-EDITION](../../02-What/06-Reader-results/01-Repository-profiles-and-selection.md#1-one-profile-several-observations) at the offline entry under [H-ENTRY](../01-Run-control/01-Invocation-and-result-routing.md#1-select-the-work). The caller supplies an Observatory root and the intended edition. Resolve an immutable archive and its metadata under [H-ARCHIVE-INPUT](../04-Evidence-reconciliation/03-Archive-files-and-logical-records.md#1-bind-the-input). Identify owner and observer, representation and measurement definitions, mapping revisions, permissions, intended recipient and any release evidence needed. Label a separately permitted local candidate explicitly. Require no network, source credentials or new observation file.

Bind the range, selected IDs and their origin, measures, units, channels, family, source, policies, predicates, operators and requested verification to every answer. A reusable context fixes the root and input revisions, date domain, relevant absences, predecessor bodies and all applicable controls, including later intervals and refresh evidence. Accept a narrower request only within this coverage. Verify the binding before reuse and return. If the root, dependency or applicable grant changes, discard affected results and establish a new reading. Hold a mixed result. Rebuilding for each call is safer than accepting a cache by filename alone and costs repeated scanning. Reuse on proved equivalence.

**Check.** Two roots have identical January event files. Only the second has a February confirmation for them. The January totals may agree. Reusing the first verification result in the second root fails even if the request names January alone.

**1.2.** `H-AS-PUBLISHED` **FIXED.** Realize [W-INFORMATION-CUTOFF](../../02-What/02-Repository-population/03-Reporting-days-and-evidence-time.md#4-information-available-to-a-reader) for a historical claim. Identify the instant in UTC, audience and exact surface. Resolve an edition established and accessible to that audience by the cutoff. For an image require the actual release and correspondence between that release and the claimed reading, for a particular receipt require delivery evidence too. Apply [H-RECIPIENT-TEST](../01-Run-control/02-Authority-and-workspace-isolation.md#4-exposure-after-combination) again to any new distribution. Separate latest revised history, known availability, actual release and actual receipt. Withhold an unsupported assertion. A dated acquisition or an eventual successful write cannot establish all four.

**Check.** On 15 January an accepted correction supplies four views and three unique views for 1 January. A fresh reading can return three even with disputed authorship. A 14 January report showing a gap stays a gap. Recomputing with the corrected archive can reproduce a later report, and can represent the earlier one only with independent proof of equivalent evidence and issue.

## 2. Establish the dates

**2.1.** `H-READ-RANGE` **FIXED.** Realize [W-READ-BOUNDS](../../02-What/06-Reader-results/01-Repository-profiles-and-selection.md#2-expected-subjects). Parse the start and optional end as Gregorian UTC reporting dates. Default the end to the start. Reject a nonexistent date, reversed order, unknown metric, control or form offered as an amount. Match the measure to its definition and grain before enumerating dates. Include both endpoints and each intervening date, even across a year with no file. Keep the requested bounds, last eligible closed day and any separate display endpoint. A date still open under the bound time cannot supply a closed-day reading. Preserve the limitation. An explicit narrower comparison is a separate request.

**Check.** From 28 February through 1 March 2028 retain three dates. Two files and an unverified middle date do not make a two-day period. File enumeration can accelerate the search only if the independent date expectation survives.

## 3. Combine without transferring evidence

**3.1.** `H-PROFILE` **FIXED.** Realize [W-PROFILE](../../02-What/06-Reader-results/01-Repository-profiles-and-selection.md#1-one-profile-several-observations) and [W-PYTHON-READ](../../02-What/06-Reader-results/01-Repository-profiles-and-selection.md#1-one-profile-several-observations). In `scripts/analytics.py` call `query` with root, metric, start and optional end, explicit repository_ids where required and the chosen filters, source, snapshot, channel, operator and checks. Use `read_items` for one authorized rolling selection. For a profile, join individual answers by stable identity and applicable dates under [H-READ-ROOT](01-Offline-inputs-and-information-cutoffs.md#1-establish-the-reading). Retain the typed status, exact value or subtotal and supporting scopes under [H-QUERY-RESULT](06-Coverage-counts-and-qualified-results.md#3-return-the-decision) for each query. Use [H-READ-LIST](05-Statistical-operations-and-item-lookups.md#3-read-the-rolling-source) for item order, absent ranks and exposure checks. Preserve each list's own window and status. Issue separate single-ID calls for unique audiences within a group. Preserve measurement status on every panel of the profile.

For descriptions use [H-METADATA-FILES](../04-Evidence-reconciliation/03-Archive-files-and-logical-records.md#4-resolve-descriptive-files). For latest use the catalog with its actual acquisition. For dated use the last supported change at or before the requested day and retain its date and proxy if present. Show a known gap. Leave the description unknown before the first dated witness. Neither the latest label nor the date of a change supplies membership on another date. Report ambiguous identity before joining. Keep granted independent measurements even if a separate descriptive lookup fails.

**Check.** A repository renamed in January with an unchanged February witness can still have a December reading under the earlier name. A latest archive flag cannot tell when it changed. Ten paths and three unique viewers on one profile supply no link between a path and a viewer. A single flattened row is useful for export only if each field retains its origin, support and authorization.
