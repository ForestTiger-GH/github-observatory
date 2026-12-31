# What has actually been recovered?

A saved graph, a count of completed files and a successful verification can all be true while the answer sought by the reader remains unknown. Each describes a different population. To interpret a resumed job, identify the requested interval, what stayed fixed, which work was credited and which claims survived verification.

1. Establish whether the job is the same.
2. Bound the evidence obtainable with the available resources.
3. Reconstruct the surviving work after interruption.
4. Distinguish correction from loss of support.
5. Read verification and package outcomes.

## 1. Identity across a restart

**1.1.** A request to cover 1–30 December and a request to cover all history through the latest closed day may refer to the same dates at one instant. After midnight only the latter request has a moving end. Under the December 2026 reconstruction rules, an unfinished matching plan retains its original target. A completed plan with an implicit end has to match the new closed day for reuse. An explicit end can remain eligible. Asking for fresh measurement requires a new job unless the matching unfinished job already requested it.

**1.2.** Matching compares version, normalized owner, public-only selection, normalized selectors, bounds, data and output locations, membership key identity, family set, method and measurement rules. Reusing the result of a match also depends on the physical candidate. If the completion flag is set and its output directory exists, the early success path can return without a fresh discovery or archive comparison. The flag describes local output. A later branch state, continuing visibility and the contents of that directory are separate questions.

**1.3.** A selector and an ID are different evidence. Suppose ID 1 has the name `2` and ID 2 has a nonnumeric name. With both IDs in ascending order, resolving `2` while selecting a new job can choose ID 2. In a verifier with both entries in its plan, adding names after IDs can instead select ID 1. This constructed collision was absent from the December catalog and its dated descriptions. A qualified name can disambiguate at one instant. Comparing resolved ID sets at selection and verification also detects a later rename or transfer.

**1.4.** A saved head can survive an interrupted enumeration. A later lookup can refresh names while retaining that head. A missing repository can prevent unfinished work. An already completed item bypasses that inventory check. The plan's optional count of extensions on the pinned default tree estimates work on one tree. It supplies no proof of historical tree coverage.

**1.5.** Under full-history selection, the earlier of creation and the earliest reachable event can open activity. Stock starts with an applicable first-parent state and respects creation. Previously covered dates may pull the interval earlier to check for stale evidence. No reachable events, no applicable stock and failure to acquire the graph have distinct consequences. See [events and selected states](../02-Git-measurement/01-Commit-graphs-and-dated-state.md).

## 2. Resource limits change what can be known

**2.1.** Knowing a blob's identity, knowing its size and being able to inspect its text are three steps. Size may survive a failed content read. Two identical byte strings with different applicable decoding rules can support different text counts. Reusing the bytes saves retrieval. Reusing the decoded result requires compatible interpretation too.

**2.2.** The following bounds distinguish the main December paths. The units MiB and GiB mean powers of two, respectively 2²⁰ and 2³⁰ bytes. Limits on bytes inspected, working disk, process memory, elapsed time and source attempts are separate.

| Path | Example configured or default bounds | Consequence |
| --- | --- | --- |
| Ordinary material helpers | 100 MiB per blob, 1 GiB and 100,000 objects for the shared read budget | A known file can still lack a measured text side. |
| Local historical job | 1,024 MiB per blob and 32 GiB per repository for each of stock and flow. Two workers, 50 GiB disk allowance and 10 GiB reserve. | A larger read ceiling can change coverage. A concurrent worker can still encounter disk pressure. |
| Hosted historical package | 1,024 MiB per blob and 8 GiB content budget. At most 10 GiB working disk after reserving 2 GiB. | Smaller intervals can separate a difficult day from days that fit. They cannot split one indivisible blob. |

The historical difference calculation can itself reach a 300-second or 1 GiB bound. These values do not measure actual utilization.

**2.3.** Native reads can target batches of 64 objects and 32 MiB. A single larger eligible object can travel alone. A bounded fallback can use up to 500 requests for eligible objects no larger than 9 MiB each. A repeated path may reuse content while still counting another file. Neither the number of paths nor the number of batched reads gives the number of physical bytes transferred.

**2.4.** The local plan's method calculation uses the stock fingerprint with a 100 MiB fallback. It omits the per-run override. A 150 MiB text blob can therefore exceed one run's inspection limit and fit another's 1,024 MiB limit while the plan method matches. The measurement cache can distinguish these settings. A rule digest in a manifest alone cannot establish equal budgets. Changing a recorded method can prompt remeasurement with a fresh cache namespace. Without the previous plan there may be no such comparison. Reproducibility requires the effective inputs that can affect the particular answer.

## 3. Three kinds of progress

**3.1.** Consider six positions numbered 0 through 5 in a fixed order. Suppose 0, 1, 3 and 5 succeeded, 2 and 4 need retry. A count of four successes cannot determine where to resume.

| Work | What can survive in this example | What can invalidate reuse |
| --- | --- | --- |
| Stock with a retryable hole | Aggregates for positions 0 and 1, resume at 2 | A different tree, classifier, implementation, blob ceiling, text or pointer setting, or an invalid position |
| Closed flow with text enabled | Completed operation ranges [0,2), [3,4), [5,6) with grouped amounts | Different membership proof, size of the operation sequence, relevant measurement inputs or order |
| Verification of six successive dates | At most the first two consecutive successes, and only through the last saved date | A different manifest, pin context, verifier, classifier, level or scope |

**3.2.** For a complete tree listing with an identified tree, the stock prefix ends before the first unknown size or retryable read gap. A hole at zero leaves no prefix. Later entries can still contribute to a partial measurement. Flow retains a nonempty proper subset of completed operation indices. The right end of each saved range is excluded. Empty and complete sets need no such progress record. Applying those same indices to a reordered sequence of six changes would credit different work. Stable ordering is part of the proof even if the length matches. A bounded prepared difference for a second pass can avoid recomputation. Its head and basis must match. The December limits include 256 changes and 128 KiB of path bytes per eligible entry.

**3.3.** When no compatible progress survives, recomputing from a preserved pin avoids importing the wrong result. The cost is repeated work and possible loss of the remaining [source opportunity](01-Source-opportunities-and-budgets.md). When the source itself has disappeared, a cold read cannot repair the loss. A new head answers a new question unless equivalence can be proved for the affected scope.

**3.4.** A protected plan identifies the starting revision. Initial seed capture checks it separately from job matching. A writer lock coordinates participating local threads. It cannot atomically commit the plan, all archive files and a remote update together. A working copy that fails validation after interruption can be rebuilt from the seed. Formerly completed or limited items then need processing again, even if some measured values can be reused. A structurally valid working copy still needs semantic checks. On the normal finishing path an existing output is compared with the expected manifest. The early directory shortcut in §1.2 supplies weaker evidence.

## 4. A changed answer or a weaker one?

**4.1.** For reconstructed stock the first 16 characters of a 64-character proof identify the comparison namespace. The remaining 48 distinguish tree evidence within it. A proved different tree makes the old tree's amounts inapplicable to the new question, even when the new measurement is partial. A missing proof or a different namespace can leave the relation unknown. Reachability is checked separately. For activity, an equal-count history-only repeat can miss [substituted members](../02-Git-measurement/02-History-replacement-and-verification.md).

**4.2.** On the same tree a decline in grade or comparable coverage can protect the earlier measurement. In a controlled stock comparison with two out of three files measured, a later one out of three or one without a known denominator loses to the earlier evidence. With identity unresolved, the latter can replace it. A deliberate remeasurement can also admit an intrinsic decoding limitation. The meaning of the grade depends on the reason and the evidence compared.

**4.3.** An ordinary flow example has four eligible inserted sides, three measured and six known lines. With the same membership proof, a fresh partial control with one measured side and two lines can replace it. The resulting exact total is still unknown. Neither the grade nor the two subtotals reveal which sides overlap. Even two counts of two may concern disjoint halves.

**4.4.** Preserving the largest subtotal would hide valid corrections. Always taking the latest partial result can discard better evidence on the same basis. If the same units, measurement and supporting sets can be established, containment permits a comparison of support. Combining disjoint measurements additionally requires compatible rules and a check against double counting. Where these conditions fail, distinct limited observations explain the evidence better than a single ranking by amount or arrival time.

## 5. What verification establishes

**5.1.** A second graph traversal and first-parent calculation can challenge the census, measured amounts, tree transitions and controls. In standard verification every applicable date is visited. Detailed treatment includes both boundaries and interior dates whose deterministic selection byte falls below 16 out of 256. The byte is the first of the SHA-256 digest of the ASCII repository ID, family and ISO date joined in that order by colons. This rule gives no fixed sample size on a given interval. Coarser comparisons can combine kinds. Full verification applies detailed comparisons throughout. Both levels share the pin, Git behavior and parts of the classification, decoding and measurement conventions. Agreement cannot rule out a common error.

**5.2.** Before the source start, absence of a census can be acceptable. On an applicable day a bare discovery placeholder fails to establish zero. A more subtle case is an explicit complete zero census in both channels with no flow controls. Even a full flow check can find no mismatch while a reader obtains zero commits and **unknown files added**. In the December archive all 3,484 examined complete zero channels with a complete direct census had six flow controls. The constructed omission demonstrates a logical limit of the check. It was absent in that population.

**5.3.** A verification mismatch stops advance of the saved prefix even if later dates succeed. A slice establishes only the checks actually performed. A full receipt requires full level, the complete ordered manifest scope, no issues and final checks of both manifest and digest. An interval beginning too early can change a day outside the comparison while matching every requested day. The ordinary empty-activity builder limits new spans to visited days. That construction rule supplies protection beyond the tested day comparisons. See [interval effects](../03-Evidence/04-Confirmations-ranges-and-corrections.md).

**5.4.** Hosted recovery can rotate the starting repository by the run number modulo the discovered population. It chooses the closed target after discovery. Its 210-minute job has an explicit deadline 180 minutes from setup and a separate publication reserve. The repository and package ceilings are 35 and 12 minutes under the enclosing cutoffs. With 30 seconds or less remaining at the package gate, work is deferred.

**5.5.** A 31-day pending flow span can produce a 30-day package and a one-day remainder. A still-pending package can split with time remaining. An inclusive five-day interval divides into its first three and last two days, keeping the family. Each changed part needs its own verification. A difficult single flow day can trigger a history-only attempt. A verified census can improve while the flow stays pending. Publication failure has a separate abort path.

**5.6.** A package with unchanged files can return before a fresh source comparison. The final pending test includes unchanged intervals alongside unavailable repositories, deferrals and unfinished measurement or verification. A final pending state returns 1. Both completion and an early run-budget return can give 0. To determine what remains, inspect admitted scope and outstanding intervals independently of exit status. A count of packages gives neither the domain nor its completeness.
