# Repository identity and discovery coverage

A complete scan identifies the distinct owned repositories returned to a particular observer. Another observer can get another answer. A repeated scan can differ before the next reporting date. Neither a name nor a count tells the reader which repositories contributed.

This is the candidate definition for owner-scoped discovery. Inherited rules retain the December 2026 contract. Proposed rules resolve selection, incomplete scans and repeats. All are FIXED for the candidate.

1. Select the repository independently of its name.
2. Qualify an owned sighting and a complete traversal.
3. Preserve the population through failure and repetition.
4. Distinguish membership from an analytical cohort.

## 1. Stable identity and mutable lookup

**1.1.** `W-REPOSITORY-ID` **Inherited.** Use the positive decimal GitHub repository identifier, `repository_id`, as the persistent subject. Its canonical digits have no sign, leading zero, separator or fractional part. Preserve the exact integer across publication, import, profile selection and grouping. The qualified `repository` label belongs to its observation. A change of owner, name, fork status, archived flag or access cannot reassign existing evidence to a different ID.

**Check.** ID 11 moves from a to b. ID 12 acquires the vacated name a. Only 11's history crosses the move. A reader also has to distinguish 9007199254740992 from 9007199254740993 even when its usual numeric representation rounds them to the same value.

**1.2.** `W-SELECTOR` **Proposed.** A selection by ID, qualified name or repository name is valid only when it resolves to one eligible ID for its stated scope and edition. Compare names without regard to ASCII letter case. Distinguish the kind of selector. For an untyped input with several possible readings require one ID across all matching readings. Otherwise report an ambiguous, absent or unresolved selection, as appropriate. A set of requested items must resolve in full before a claim about that set. Repeating an ID does not increase its weight.

**Check.** ID 1 has the name `2` and ID 2 has another name. An untyped `2` is ambiguous. Explicit ID 2 selects 2. A qualified reference to the name under the first owner's scope selects 1. An ID-first default would shorten the request but could silently switch the planned subject between selection and verification. It is safe only where the input contract reserves the spelling solely for identifiers.

**1.3.** `W-SOURCE-IDENTITY` **Proposed.** A name-addressed observation must establish the same selected repository ID and the selected qualified name under the same comparison. A changed target invalidates the dependent response until a new authorized selection. A correction from an admissible response for the same stable ID need not rewrite the older label. A label change by itself grants no new permission.

**Check.** If the response for a returns ID 12 after ID 11 moved, it cannot update 11. If 11 returns under b while the request still relies on a, withhold the disputed observation as well. Following the ID through every rename saves a fresh request, but the name may also determine a public path. A genuinely ID-bound observation with independently established rights and no name-dependent meaning could drop the name test.

## 2. The population an observer saw

**2.1.** `W-OWNER-SCOPE` **Inherited.** Apply [the portfolio boundary](../01-Observatory-boundary/01-Observatory-purpose-and-evidence-products.md#1-portfolio-and-users) to the account and observation being reported. The normal population includes every returned owned repository visible under that authority, including eligible archived, forked and restricted entries. Public-only historical selection narrows the source scope. A public-only set cannot settle the normal denominator. An account's collaborations under other owners lie outside this population.

**Check.** The observer sees one public archived fork and one owned restricted project. A third entry belongs to another account. The owned population has two and the public-only selection one. Failure of an audience endpoint for the second member cannot remove it from either the original roster or the expected count of an applicable measure.

**2.2.** `W-SIGHTING` **Proposed.** Require the configured owner's login and positive account ID. An owned entry must match both, have a valid repository ID, a name consistent with its qualified label and uncontradicted visibility. For normal discovery accept public, private or internal classification. Where classification is absent, a true private flag alone establishes restricted handling. A false private flag alone leaves visibility unresolved. Require an explicit public classification and a false private flag for public-only results. A supplied private flag must be Boolean and consistent with public or restricted handling. A different known login is outside scope unless its asserted account ID contradicts the login difference. Treat that contradiction as unresolved ownership. A matching login with a different owner ID, a malformed entry with unresolved ownership, conflicting visibility or duplicate ID defeats a complete result.

**Check.** Returning ID 11 twice and omitting 12 still gives two rows. It supplies no right to report two distinct members. Removing duplicates and accepting the rest would rescue a denominator at the price of hiding a possible moving page. Reconsider only if the source can independently certify complete membership, including the duplicate's cause.

**2.3.** `W-TRAVERSAL` **Proposed.** Completion requires success through the end indicated by the source, including every advertised continuation, with no cycle, invalid response or empty continuation page. An empty first page with no continuation can establish an empty set. A short page with a continuation cannot terminate the traversal. Report completeness for the observed traversal only. A single instantaneous inventory requires additional consistency evidence.

**Check.** The first page returns a and b from a, b, c, d. After a is removed, a positional second page starting at position three may return only d. The valid traversal then describes a, b, d. A repeated matching traversal would improve confidence but still fail to rule out short-lived changes. Require a common snapshot instead if the question is membership at an instant.

## 3. What survives another attempt

**3.1.** `W-PRESENCE` **Inherited.** A complete `coverage.discovery` count equals the number of distinct positive `repository_present` IDs for the reporting date. A value of 1 asserts a sighting. A value of 0 requires evidence of absence within a complete defined scope. Absence from the recorded complete set is a statement about that traversal. An explicit measurement lookup without a row supplies no recorded value. An incomplete traversal establishes neither a negative sighting nor a complete count.

**Check.** Failure before the first page leaves an unknown denominator. A successful empty traversal has a known denominator of zero. Neither proves deletion of the repository last seen yesterday. Transfer away, access loss and listing movement can all change the result.

**3.2.** `W-REPEAT-ROSTER` **Proposed.** The first admitted complete normal traversal fixes the recorded membership for that day. A later successful normal traversal reports any change and permits further normal work for the intersection only, subject to each source's authority. Preserve the original count, clock and membership labels. A failed traversal supplies no new work set. An acquisition in a different observer scope cannot substitute for the original traversal. A later day has its own membership.

**Check.** If the recorded set is 11 and 12 and a repeat returns 12 and 13, only 12 can continue. Retain the old sighting and independent facts for 11. Do not silently add 13 or erase 11. Taking the latest complete roster instead would reflect more recent access but would change the denominator behind previously released results. Reconsider for a separately identified inventory of current access.

**3.3.** `W-PARTIAL-ROSTER` **Proposed.** With no prior complete traversal, an interrupted normal attempt records its limitation without admitting a new partial roster as complete. No new normal measurements depend on a prefix. Preserve any independently admitted sightings. A later complete traversal can settle the day only if all prior positive IDs are included, no prior recorded negative conflicts, and identity, exposure and dependent evidence remain consistent. Otherwise keep the prior state, report the conflict and withhold the replacement and work dependent on it. A negative under an incomplete control is itself invalid and needs correction.

**Check.** Earlier partial evidence for 11 and a new complete traversal of 12 alone cannot yield a complete count of one beside two positives. The alternative of replacing all sightings could settle more days at the cost of destroying evidence. Allow replacement only under a separately authorized correction that accounts for displaced claims and dependent confirmations.

## 4. A question may select another set

**4.1.** `W-MEMBERSHIP-SCOPE` **Inherited.** Report discovery membership independently of latest description, historic Git reachability, eligible measurement scopes and reader-selected groups. Earlier independent evidence may exist without a recorded owner traversal. A claim about the full discovered population requires the applicable completed scan.

**Check.** Two projects both include ID 11. This does not create two discoveries. An observed value for 11 can answer a question about 11 even where a missing page leaves the owner total unresolved. A current profile entry cannot supply that page.

For dates and names see [descriptive evidence](02-Descriptive-state-and-order.md) and [reporting clocks](03-Reporting-days-and-evidence-time.md).
