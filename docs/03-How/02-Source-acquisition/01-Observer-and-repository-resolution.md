# Resolving the observer and the repository behind a name

A name is a means of asking for a repository. The answer must identify the intended repository under the intended observer. Preserve both facts. A correct ID alone cannot qualify a path collected under the wrong name.

These candidate decisions apply to normal discovery, new historical selections and checks made when resuming or verifying them. They use the December 2026 identity model.

1. Choose the authenticated or explicitly public scope.
2. Establish what an owned sighting proves.
3. Resolve selectors without assigning a name twice.
4. Test the identity around each dependent acquisition.

## 1. Establish the observer

**1.1.** `H-OBSERVER` **FIXED.** Realize [W-OWNER-SCOPE](../../02-What/02-Repository-population/01-Repository-identity-and-discovery.md#2-the-population-an-observer-saw) and guard [W-AUTHORITY](../../02-What/01-Observatory-boundary/02-Source-access-and-retention.md#1-grant-for-a-specific-act) for the operation from [H-ENTRY](../01-Run-control/01-Invocation-and-result-routing.md#1-select-the-work). Bind the configured login and its independently established account identity when known. Apply [H-ACT-GRANT](../01-Run-control/02-Authority-and-workspace-isolation.md#1-rights-at-the-point-of-use) before account lookup and on any change of scope. Use the authenticated account response for owner-scoped work. Require the selected login and a positive account ID. On a first binding retain that verified ID for comparison. A conflicting established ID requires resolution by the owner. Never reassign an old scope from the login alone.

In a local public-only historical selection obtain the public owner record for the requested login, apply the same identity test and restrict discovery and every later read to the public scope. Do not retry under owner credentials. Separate the account being examined from the observer's authorized view. The normal view requests all owned repositories visible to the authorized observer. Include archived repositories and forks. Exclude another owner's collaborations. Carry the mode, authority scope and identities with the protected traversal evidence.

**Check.** Suppose normal discovery can return an owned public archived fork and an owned restricted project. A third entry belongs to another account. The normal set can have two, the public set one. Neither the single public entry nor a same-sized response for a different account qualifies as the normal set. A public fallback would yield useful independent evidence only under a separately requested public operation.

## 2. Accept an owned entry

**2.1.** `H-SIGHTING` **FIXED.** Realize [W-SIGHTING](../../02-What/02-Repository-population/01-Repository-identity-and-discovery.md#2-the-population-an-observer-saw) and [W-REPOSITORY-ID](../../02-What/02-Repository-population/01-Repository-identity-and-discovery.md#1-stable-identity-and-mutable-lookup) for each returned entry under [H-OBSERVER](01-Observer-and-repository-resolution.md#1-establish-the-observer). Apply the label limits of [W-ARCHIVE-SPELLING](../../02-What/04-Evidence-preservation/01-Public-records-and-identity.md#5-stable-output). Read identity integers exactly, either as positive integers or canonical nonempty ASCII decimal strings. Reject signs, leading zero, zero, Boolean, fractional or rounded representations. Compare canonical integer values and preserve all digits. Fold only ASCII letters for login and name matching. Keep original spellings for evidence.

1. Establish ownership before using the entry. Require a well-formed owner. A known different login is outside scope unless its ID asserts the same account, which conflicts. A matching login requires a matching account ID. Missing or contradictory ownership that could conceal a member defeats traversal completion.
2. For an owned repository require an ID and a qualified label matching the owner and supplied name. Use an ASCII owner of 1–39 characters starting with an alphanumeric and continuing with alphanumerics or hyphens. The name is 1–100 ASCII alphanumerics, dots, underscores or hyphens, excluding the two names dot and double dot. The qualified form has one slash. Preserve the observed label.
3. Test visibility and the optional Boolean private flag together. A contradiction or an unrecognized supplied classification spoils the sighting. Keep the restricted fallback distinct from a known private classification in descriptive work.

| Explicit visibility | Permitted flag in normal work | Public-only test |
| --- | --- | --- |
| public | absent or false | require false |
| private or internal | absent or true | fails |
| absent | true, restricted handling only | fails |

An owned entry failing the required public-only test invalidates that purported public result. Do not silently drop it and claim the source returned a complete public set. Reject duplicate owned IDs even when the labels match.

**Check.** Keep 9007199254740992 and 9007199254740993 distinct through reading, grouping and round trip. A false private flag by itself cannot certify public visibility. Treating every unclassified sighting as restricted could preserve a larger count while concealing an unresolved source contract. Use that approach only with evidence establishing the missing classification's meaning.

## 3. Resolve a request

**3.1.** `H-SELECTOR` **FIXED.** Realize [W-SELECTOR](../../02-What/02-Repository-population/01-Repository-identity-and-discovery.md#1-stable-identity-and-mutable-lookup) and guard [W-PLAN-DOMAIN](../../02-What/05-Collection-outcomes/02-Git-reconstruction-and-progress.md#1-selection-and-requested-outcome) at selection, verification and admission. Build the eligible ID set and the qualified and short name indexes for the stated scope and edition. A typed selector consults just that index. For untyped input collect the distinct IDs under every valid interpretation. Require sufficient evidence of the matching domain. An incomplete index cannot rule out a second eligible match. Keep absent, unresolved and multiple matches distinct. A typed exact ID can be checked directly against authorized source evidence.

Resolve every selector before claiming the requested set, collapse repeated selections of the same ID and retain each selector's binding. Compare the bindings as well as the final ID set on reuse. A verified rename can preserve an ID and historical pin when the new access is authorized. It cannot redirect a still-active name selection to the new holder of the old label. Hold the disputed selection. A catalog of older observations can aid diagnosis within its grant but cannot supply current eligibility.

**Check.** ID 1 has the name `2`, and ID 2 has another name. An untyped `2` matches both. Explicit ID 2 selects the latter. An explicit qualified name selects the former. Even if two name lookups exchange IDs and leave the union unchanged, neither binding survives. ID-first selection saves a lookup only when the grammar reserves digits for identifiers.

## 4. Check a name-addressed observation

**4.1.** `H-IDENTITY-INTERVAL` **FIXED.** Realize [W-SOURCE-IDENTITY](../../02-What/02-Repository-population/01-Repository-identity-and-discovery.md#1-stable-identity-and-mutable-lookup) for an observation obtained by name. Apply [W-PROVIDER-VALIDITY](../../02-What/03-Measured-quantities/02-Provider-state-and-language-coverage.md#1-independent-acquisitions), [W-DAILY-REQUEST](../../02-What/03-Measured-quantities/03-Daily-traffic-and-late-views.md#1-one-daily-observation) and [W-NAVIGATION](../../02-What/01-Observatory-boundary/03-Release-authority-and-disclosure.md#1-access-changes-during-or-after-observation) to their respective families. Use [H-SIGHTING](01-Observer-and-repository-resolution.md#2-accept-an-owned-entry) for the binding and [H-DISPATCH](../01-Run-control/04-Request-accounting-and-retry.md#1-one-invocation-allowance) for each authorized read. On a repository response require a match of the selected ID and qualified name. A separate response without its own binding needs the required opening and closing repository checks.

Bind the opening check to the intended request, grant and ID. Receive each data response under that scope and preserve its own time. Verify identity again after the last dependent response. Enforce any additional visibility test at both boundaries. Reject all results depending on a failed shared check. An individual request failure need not invalidate an independent sibling. Retain the identity and timing of successful checks under protection. Reuse an immediately preceding verified response as an opening check only while it governs the next acquisition under the same name, authority and visibility. After a conflict require a fresh selection before starting new dependent work.

**Check.** The opening reply confirms 11 under a. A closing reply for 12 under a, or for 11 under b, fails. A new selection of 11 under b may support a new acquisition. It cannot qualify the old one retroactively. A single final name match would cost fewer requests but cannot establish who was selected at the start. Even matching endpoints do not prove continuous identity between checks. Require a source-bound snapshot for that stronger claim.
