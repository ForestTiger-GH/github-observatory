# Git graph, event membership and dated state

An event count asks which commits in the selected history carry a date. An observed stock asks which commits the observer could reach from the selected head. A reconstructed stock asks which commits follow from a particular retrospective choice of state. Equal counts can conceal different sets.

This candidate inherits the December 2026 [Git fields](01-Measurement-keys-and-reductions.md#3-git-event-and-stock-fields) and [time rules](../02-Repository-population/03-Reporting-days-and-evidence-time.md). The acquisition and proof choices below are FIXED for the candidate.

1. Establish the selected source and object identities.
2. Determine whether the reachable set is proved.
3. Attribute events to a day and channel.
4. Distinguish observed and reconstructed stock.
5. Identify which earlier answers a new graph can change.

## 1. Pinning one source

**1.1.** `W-GIT-PIN` **Inherited.** For a repository acquisition or a repository within a reconstruction plan, bind one immutable default-head commit with its tree or establish the empty state. A moving reference is only a way of locating the commit. Retain the identity needed to check the acquisition within the authorized working boundary. Never use a branch or reference name as a stored observation dimension. Independent repositories have independent populations even when their objects overlap.

**Check.** The default head changes during traversal. A later page drawn from the new tip cannot complete the old graph merely because both tips have the same tree. The old pin can still support a result if the evidence for that pin is complete.

**1.2.** `W-GIT-IDENTITY` **Proposed.** Require the source repository ID and a consistent Git object format. Identify each object by format and complete value within the selected object population. Support SHA-1 with 40 hexadecimal digits and SHA-256 with 64. Use the same format for the pin, commit objects, tree and entries in that repository. Treat case variants of hexadecimal digits as the same value. An absent endpoint sentinel is never a present object. Reject ambiguous, abbreviated or incompatible identities for the dependent measurement.

**Check.** The first 40 digits of a 64-digit identifier cannot identify it as a 40-digit object. A local store initialized for another format cannot confirm the pin. A translation between formats could preserve access to equivalent content, but comparing identities across formats would require an independently verified correspondence covering all affected objects.

**1.3.** `W-GIT-RESOLUTION` **Proposed.** Require the matching repository, an unambiguous default commit, its verified tree and a positive compatible reachable count for a nonempty pin. A source-reported total must reconcile before claiming full membership. An authenticated explicit empty result must have no contradictory reference evidence. In public-only reconstruction a successful, complete, empty reference advertisement with no default qualifies only for the public advertised scope. A missing default with other references, access failure, inconsistent identity or conflicting empty indication leaves the affected population unresolved.

**Check.** An existing tag beside an absent default defeats the public empty test. A denied lookup cannot produce a new zero or erase old observations. Treating every missing head as empty would close more gaps while conflating access failure with absence. Reconsider only for an interface that explicitly proves emptiness in the required scope.

## 2. Reachability evidence

**2.1.** `W-GIT-CLOSURE` **Proposed.** The reachable population of a commit contains that commit and the full ancestry through every parent, each identity once. For an exact new census require matching pin, root tree and total, all ordered parent identities, a valid acyclic graph closed under every parent and no extraneous members. Exclude missing pages, inconsistent duplicate nodes, shallow boundaries, substituted ancestry and unusable committer instants. A shared ancestor legitimately reached several ways remains a single member. A separately verified tree can support tree measurements when event membership fails.

**Check.** A response returns a two-parent merge and its first parent, a root. It reports two commits but omits the second parent's identity. Even the existence of another root cannot be tested. Withhold the exact census. A less costly service enumeration would suffice with an independently established equivalent completeness guarantee covering those edges. A reported total and a progressing cursor alone do not satisfy it.

**2.2.** `W-GIT-EMPTY` **Proposed.** A proved empty repository has zero observed reachable commits and no tracked paths at that acquisition. It can support an empty event population within its verified interval. It supplies no historical tree selection. A selected commit with an empty tree instead contributes one reachable member plus its ancestors and supports an actual tree measurement.

**Check.** A root commit with an empty tree has one reachable commit and zero files. A proved empty repository has zero of each. An inaccessible repository has neither new answer. Combining both empty forms in a universal empty snapshot would simplify storage but invent a selectable historical state. An independently evidenced empty-tree commit would supply the missing distinction.

## 3. Closed-day membership

**3.1.** `W-GIT-DAY` **Inherited.** Attribute every reachable commit to its UTC committer day. Count it once for this repository on that day if the day falls within the selected closed bounds. Traverse beyond future-dated parents. Count a reachable new object separately even if its tree or patch repeats another's. Unreachable objects contribute nothing to this graph.

**Check.** A commit at 00:15 on 2 January at UTC+03 belongs to 1 January UTC. A squash can leave side commits unreachable while preserving their content. Two reachable commits with identical trees are still two events.

**3.2.** `W-GIT-CHANNEL` **Inherited.** The `non_merge` channel includes roots and one-parent commits. The `merge_first_parent` channel includes every commit with two or more parents. A complete daily census reports both. Sum those disjoint counts for the same graph, date and repository. For file activity the integration comparison and the original changes have different interpretations and require separate answers.

**Check.** A three-parent merge counts once even if its tree equals its first parent's tree and the integration difference has zero operations. A commit reachable along all three routes counts once on its own date.

**3.3.** `W-GIT-HORIZON` **Inherited.** Full accessible history for census and flow begins at the earlier of repository creation and the earliest reachable event. Retain earlier affected coverage for reconciliation even if the new earliest event is later. Historical stock requires both a date on or after creation and an eligible state. Preserve the [plan cutoff](../02-Repository-population/03-Reporting-days-and-evidence-time.md#2-closed-date-selection) and coverage of the actual requested interval.

**Check.** With creation on 4 January and imported history beginning on 1 January, the first three dates can have events. A stock claim for those same dates cannot follow. A controlled interval can ask for fewer dates without establishing full history.

**3.4.** `W-GIT-UNKNOWN-BIRTH` **Proposed.** If the creation bound is missing, preserve directly established event membership in a bounded query, including the earliest reachable event where known. Withhold the claim of a fully established start under the creation rule and any historical stock dependent on that missing lower bound. If a valid birth is available and the graph is empty, begin full event coverage at birth. A start after the upper bound gives no eligible dates under that start.

**Check.** A selected commit on 1 January with no known creation date can establish an event on 1 January. Using it as proof of repository creation would permit fictitious pre-creation stock after an import. Independent evidence establishing a sufficient creation bound could restore eligibility.

## 4. Two stock populations

**4.1.** `W-GIT-STATE` **Inherited.** Observed reachability covers the selected head's entire ancestry, including members whose event days are still open or in the future. For a retrospective date select the nearest commit to the pinned tip on its first-parent chain whose committer day is on or before that date. If none qualifies there is no state. Select its tree and count its entire ancestry through all parents. Keep the two sources separate. Neither an equal size nor an equal tree proves historical visibility of the selected head.

**Check.** Assume creation in December. Root A is dated 5 January. Its children B and C both have 1 January. The 3 January merge M has ordered parents B then C. With M pinned, 1 January events are B and C. Its reconstructed stock selects B with ancestry B and A. Observed M contains all four. A merge with reversed parent order selects C for the earlier state, with no change to the event counts. On 5 January the selected state is still M.

## 5. Changed membership

**5.1.** `W-GIT-DIFFERENCE` **Proposed.** A replacement graph can both introduce and withdraw older events. Account for each affected closed date and channel, including unchanged members on a changed day and days that become empty. Include newly closed dates and outstanding evidence gaps even when the head stays fixed. A current complete graph can establish its own population without reconstructing the exact identities lost from an earlier incomplete one. Require separate proof before retaining dependent file measurements as valid for the new population.

**Check.** Replacing {a, b} with {b, c} retains two events but substitutes c for a. A count-only test loses that difference. Rechecking just c loses b. Taking only dates still present misses a day emptied by a rewrite. In the four-commit example, A becomes eligible as an event on 5 January even without another push. A simple append would be sufficient only with proved monotone membership and coverage of future-dated members, deferred work and the full affected interval.
