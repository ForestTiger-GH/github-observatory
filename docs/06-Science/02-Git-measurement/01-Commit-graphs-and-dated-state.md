# Which past does a Git count describe?

Two commits can belong to a reconstructed state and two can have occurred by its date, yet only one commit belongs to both sets. The difference comes from how the Observatory selects a state and how it assigns a date to an event. The number alone cannot tell which question was answered.

The model here applies to the Git rules of 31 December 2026. A retrospective result is conditional on a chosen history. It cannot establish which branch or tree an observer actually saw on a past day without a separate observation.

1. Establish one repository and an immutable starting point.
2. Check that the selected history has been traversed.
3. Count events and select states on their own terms.
4. Work through four commits, then change the parent order.

## 1. What fixes the population?

**1.1.** Start with the [repository ID](../01-Observation/01-Owner-discovery-and-membership.md). Resolve the default reference to one immutable commit, called the tip or head. Binding that object, its tree and the expected reachable count is called pinning the observation. Reference names locate a starting point and can move. They are outside the observation dimensions. An observation in another repository, including a fork, has a different perimeter even when it shares commits.

**1.2.** Three outcomes have different consequences.

| Outcome | Required evidence | Available interpretation |
| --- | --- | --- |
| Nonempty pin | Matching repository, commit identity, its tree and a positive reachable count | The observed head can support a stock measurement. A separate walk is needed for event membership. |
| Established empty | An explicit empty indication without a conflicting default reference in the authenticated route | The live population is empty. No historical tree has been selected. |
| Unresolved | Absent, inaccessible, inconsistent or unusable source evidence | No new population claim. A prior observation can survive. |

Public reconstruction uses advertised head and other reference evidence to distinguish absence of a default from an empty repository. A failed request can also occur for an existing repository. Treating every missing head as empty would allow loss of access to manufacture an exact zero.

**1.3.** Git object identity includes the object format. Native SHA-1 identifiers use 40 hexadecimal digits and SHA-256 identifiers use 64. Use the complete value in its own domain. The local object store for a new acquisition has to match that format. Using the machine default can make a correct remote pin unreadable. A matching tree shape, byte count or graph topology across the two formats gives comparable measurements under the same rules, without establishing identity of the objects. An already initialized store still needs its own compatibility check.

## 2. Establishing reachability

**2.1.** Write R(h) for the set containing the tip h and everything reached by following **all** parent edges, counting each commit identity once. Traversal continues through a later-dated parent and through both sides of a merge. Several routes to the same ancestor add one member. Two distinct commits with identical trees add two. A cherry-pick with a new identity counts separately if both identities are reachable. A squash can leave the original side commits outside R(h).

**2.2.** Asking for the live default on each page risks combining the start of one graph with the end of another. A pinned provider walk requests the fixed commit, reconciles the object and total, checks cursor progress and rejects duplicate members, invalid dates, a missing tip or an absent named parent. Do not stop at an old timestamp. A later event can still be reachable through that commit.

**2.3.** The strength of this proof depends on which edges can be checked. The provider route used here can expose a parent count of two and only the first parent's ID. Imagine a returned merge and its first parent, with a reported total of two, omitting a distinct second root. The named edges and total reconcile. A walk checking every parent would discover the missing member. This is a simulated response demonstrating a limit of the evidence. It does not show that the provider actually omitted a parent.

**2.4.** A complete native walk with a verified tip, matching tree and total, no shallow boundary and every named parent in the result supports the stronger closure test. It costs object acquisition, space and time. A provider walk can save that cost when the consumer accepts its enumeration guarantees. Otherwise require equivalent closure evidence or narrow the claim. Failure of the census need not invalidate an independently established tree. A complete graph alone does not establish that every blob was readable.

## 3. Three selections on the same pin

**3.1.** Let d be a [closed UTC day](../01-Observation/03-Closed-days-and-evidence-clocks.md). Convert the committer instant to UTC before taking its date. A commit at 00:15 on 2 January at UTC+03 belongs to 1 January UTC. Author time, push time and first discovery answer other questions.

| Quantity | Membership test | Reduction |
| --- | --- | --- |
| Observed `reachable_commits` | All of R(h) for the observed pin, including later-dated commits | Size of the set, selected once |
| Daily `commits` | Members of R(h) with committer day d | Count once per ID and channel, then add disjoint channels and dates for a comparable census |
| Reconstructed `reachable_commits` | R(s) for the first eligible state s found from h along first parents | Size of that set, selected once for the requested day |

**3.2.** The `non_merge` channel contains roots and commits with one parent. The `merge_first_parent` channel contains commits with two or more parents. A merge of three parents contributes one event. The integration comparison uses the first parent. A merge can have an empty first-parent difference and still count once. Side commits contribute on their own event dates. Adding the two event counts is valid. Combining the original file changes with integration changes can count the same work twice.

**3.3.** For a reconstructed state, start at h. If its day is after d, move to its first parent and repeat until finding the first commit dated on or before d. If none qualifies there is no state. Select that commit's tree. When counting its reachability use all parents again, even an ancestor with a later timestamp. Nearest to the tip wins a date tie. Choosing the largest eligible timestamp instead could reinstate an ancestor after its descendant. Choosing the latest commit anywhere in the graph could select an unintegrated side tree.

**3.4.** Full historical event coverage can start at the earlier of recorded repository creation and the earliest reachable event. Imported history can predate creation. Prior covered dates may need revisiting for correction. Reconstructed stock requires a reporting date at or after creation and a selectable state. An observed head and a retrospective state on that same date can legitimately differ. A recorded language distribution, audience or provider counter still needs [its own source evidence](../01-Observation/02-Provider-state-and-description.md).

## 4. Equal sizes, different members

**4.1.** Suppose a repository existed in December. Select M as the tip. Use January UTC dates and the ordered parent lists below. A parent can have a later recorded time than its child.

| Commit | Parents in order | Committer day | Meaning |
| --- | --- | --- | --- |
| A | None | 5 Jan | Root with a later clock |
| B | A | 1 Jan | First side of the merge |
| C | A | 1 Jan | Second side |
| M | B, C | 3 Jan | Merge |

**4.2.** Through 1 January, the event set is {B, C}. The first eligible state is B. Its reachable set is {B, A}. Both counts are two. On 3 January there are three events through the cutoff, B, C and M. The state at M already includes all four commits. On 5 January A becomes eligible as an event without a new tip. The nearest eligible state stays M, even though A has the later timestamp.

**4.3.** Change the merge order to C, B, keeping the example dates. This creates a different merge object. The daily event counts are unchanged. The earlier state is now C. If C's tree differs from B's, an earlier stock and the merge comparison can both change. Conversely, move only the side event to December in the initial construction, creating the corresponding new objects. It can supply a December event with no eligible December state on the first-parent chain.

**4.4.** Only for one complete common graph and all eligible event dates does the observed tip count minus the total event count through a cutoff equal the number of later-dated members. In a September comparison across 28 repositories, 6,550 reachable commits minus 6,272 included events gave 278. The stock and activity requests could resolve different heads. The difference is compatible with a cutoff effect. The available evidence cannot assign all 278 to it.

For the consequence of a different tip on an already measured day, see [replacing members and rechecking file changes](02-History-replacement-and-verification.md).
