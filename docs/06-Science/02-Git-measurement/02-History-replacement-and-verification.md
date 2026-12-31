# When an unchanged commit count invalidates file measurements

One commit on 3 January can replace another on the same day. The count remains one. A file addition measured on the old commit may now have no admissible value. If membership cannot be compared, the same old addition can remain readable while a request for fresh verification fails.

The examples explain the Observatory's 31 December 2026 treatment of graph changes. They distinguish evidence about a commit population from evidence about the files measured on that population. An interrupted or unsuccessful walk by itself establishes no removal.

1. Find the affected days, including days that became empty.
2. Distinguish equivalent, replaced and unproved membership.
3. Apply a minimum verification time.
4. Decide which historical comparisons remain valid.

## 1. Find the change in both directions

**1.1.** Compare two [pinned graphs](01-Commit-graphs-and-dated-state.md) of the same repository. The newly reachable set contains members of the new graph absent from the old. The removed set contains members of the old absent from the new. For each member of either difference, mark its UTC committer day. A merge can add old side events. A rewrite or changed default can remove events long after their dates closed. Equal tip trees do not exclude either change.

**1.2.** On each affected closed day recompute the full surviving groups by channel, including members common to both graphs. If a day falls from {a, b} to {b, c}, the new count is two, the addition is c and the removal is a. A calculation over c alone loses b. If the day falls to the empty set, explicitly account for that disappearance. Walking only dates present in the new graph would preserve stale work. Other dates can reuse compatible evidence. Previously unresolved measurements and newly eligible dates still need consideration.

**1.3.** Suppose a tip observed through 3 January already contains an ancestor dated 5 January. The next eligible date is 5 January even if the tip never moves. Reusing the earlier answer on the 5th solely because commit, tree and count agree misses that event. Reuse requires the right archive and observer, comparison context, covered interval, state information, next eligible date and outstanding measurements. If an earlier pin is unusable, a full walk of a new admissible pin can re-establish its own population. It cannot prove the identity of every discarded member.

## 2. A file quantity has a membership condition

**2.1.** The daily `coverage.history` total combines two channel counts. For each repository, UTC day and channel, membership evidence in `coverage.history_channel` can bind the census to file measurements through a common `basis`. The basis is an opaque comparison value. It is separate from the count, the acquisition clock, a classifier version and the identity of a stock tree. A fresh comparison uses compatible protected membership evidence. A changed token from a different comparison context may say nothing about a changed population.

**2.2.** With evidence of identical membership, file facts remain attributable to that population subject to their own measurement conditions. With a proved substitution, retain the new census and withdraw incompatible file quantities. Deferred work is explicitly pending. An unchanged total can retain its original observation clock while the proof of a channel changes. Preserve unaffected channels and independent [daily audience evidence](../01-Observation/04-Daily-traffic-and-late-views.md).

**2.3.** If the old private comparison evidence is unavailable and the same nonzero count had measured file work, a prior result can survive pending a qualified replacement. Substituting a different basis in this case requires complete core measurements of operations, distinct paths, bytes before and bytes after, with checks against weakening existing controls. A specific unsupported-encoding exception during remeasurement can affect that check. Equality of coverage labels alone does not establish an equal measured subset.

**2.4.** A request to reconstruct the census alone has a different limit. The count-only path can leave equal counts untouched. With different counts and retained file evidence it can require file processing instead of replacing that population in isolation. This cheaper path can answer a cardinality question. It cannot certify file attribution after an equal-count substitution.

## 3. Reproduce the three answers

**3.1.** Take one ordinary event on 3 January, no merge, one classified addition and a confirmed zero views pair. Original observation is 4 January at 02:03 UTC. Recheck on 5 January at 02:03 UTC with the ordinary count still one. Defer file measurement and assume no earlier covering verification reaches that second instant. Ask for the ordinary channel both without a time condition and with `history_after` set to the recheck instant.

| Information available to the comparison | Addition without time condition | Addition at recheck | Commits at recheck |
| --- | --- | --- | --- |
| Same member proved | 1 | 1 | 1 |
| Substitution proved | No amount, replacement pending | No amount | 1 |
| Different member in the example, comparison evidence missing | Earlier 1 retained | No amount | No amount |

**3.2.** The ordinary count without the time condition remains one in all three cases. Views remain zero. In the last case the reader lacks a fact supplied to the example's designer. Loss of comparison context could also explain a changed token. Calling that case a confirmed rewrite would overstate the evidence. Treating the retained 1 as freshly verified would overstate it in the other direction.

**3.3.** A minimum verification time is inclusive. A direct unqualified failure cannot provide it. With an admitted census and applicable basis, compare the direct clock with verification clocks from covering `coverage.history_refresh` intervals and take the latest applicable one. These intervals include both endpoints. A refresh can cover a new census with file work pending. It cannot create a missing count, restore a withdrawn addition or move the original acquisition instant.

**3.4.** In normal processing an unresolved basis comparison limits a new refresh to the portion after the last unresolved day. A previous wider refresh can survive a repeated target. Check its actual timestamp before crediting it. On one observed three-commit channel a direct 7 December 2026 check sufficed for an ordinary read. Requiring 12 December still returned three with 31 December verification. Requiring 1 January 2027 yielded no verified answer. The later proof dates the reconciliation. The events stay on their original day.

## 4. Limits of historical agreement

**4.1.** A file measurement with a supplied basis conflicting with the census cannot be used even in an ordinary read. Some historical file evidence lacks a basis entirely. With an adequate census and its own acquisition evidence it can support an ordinary measurement under its historical scope. It cannot establish the verification time required for a fresh file query. An explicit empty census without supporting file controls likewise cannot by itself answer a file question. A recorded range proving empty file work would change that result.

**4.2.** In the examined archive all 709 comparable legacy repository-day counts agreed with the newer counts, totaling 14,684 on each side. The legacy evidence does not expose all member identities. Its numerical agreement is useful for detecting gross discrepancies. It cannot rule out equal-count replacement or align older provider file counts with later endpoint measurements.

**4.3.** For the direct census across all dates through 30 December 2026, 2,197 repository-days have two channel proofs each. The 18,647 ordinary and 94 merge events give 18,741 repository-relative occurrences. All 4,394 operation controls match their channel bases. This checks an attribution condition. It leaves text coverage, byte coverage and classification accuracy to their own evidence. A calendar-year display, a different selected portfolio or a later graph need not have this total.
