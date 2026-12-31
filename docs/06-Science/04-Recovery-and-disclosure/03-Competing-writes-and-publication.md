# Which changes reached the archive?

A failed job can leave a valid new observation on the branch. A successful job can leave a missing bucket or an old chart. The evidence needed to settle a dispute depends on the claim being made.

This article explains the 31 December 2026 publication rules, where they differ from earlier approaches and what remains unknowable from each signal alone.

1. Interpret the acquisition result.
2. Identify one proposed update and its protected neighbors.
3. Compare two ordinary writers.
4. Reconcile historical corrections with intervening evidence.
5. Establish the edition seen by the reader.

## 1. Acquisition, publication and reporting

**1.1.** The normal acquisition process records issues by family. Its result governs whether a validated candidate may proceed to publication. A successful final report additionally requires a publication outcome of committed, already published or unchanged. The table assumes the report actually runs and receives one of those three outcomes in the last column.

| Exit and class | Evidence at the decision point | Publication eligible | Successful report |
| --- | --- | --- | --- |
| 0 · Complete | No recorded issue or only a calendar note | Yes | Yes |
| 1 · Degraded required coverage | At least one required issue in discovery, history, stock, flow, views or clones on the final path | Yes | No |
| 2 · Fatal | Handled failure preventing valid completion | No | No |
| 3 · Source unavailable | Initial discovery failure reaching finalization | Yes | No |
| 4 · Complete with limits | Other issues beyond calendar, without a required issue | Yes | Yes |

**1.2.** An omitted bucket can be recorded without a required issue. A failed acquisition can leave an earlier complete control untouched. The initial discovery failure can leave evidence of a gap. A failure during finalization can override a provisional class. A missing process result, cancellation or unexpected interruption needs its own evidence. A failed submission cannot be counted as a successful report merely because acquisition returned 0.

**1.3.** In an earlier September design a successful views request followed by a failed clones request could leave neither new daily result. A failure while reading the public lists could instead leave aggregates. Both availability labels and intentional exclusion of detail could count as repository success. Caught failures could still permit a successful process exit. An uncaught failure before the final run ledger could leave no row. Counts of successful repositories then and family coverage now answer different questions.

**1.4.** Three scheduled runs created on 2, 4 and 5 December 2026 had failure labels. The preceding dates all have ordinary collection commits. The pairing shows why a failure label alone cannot settle data availability. It does not establish which attempt produced each commit or why the process failed.

**1.5.** The September run ledger kept one summary per reporting date and mode. Its repository status table instead kept one row per date and ID. For one date, suppose a normal run measured languages for ID 11 and a later historical run skipped them for that ID. Two summaries could survive alongside one status saying skipped. Reversing the runs would leave one measured status instead. Neither order gives a status for each attempt. The nine surviving summaries for September 21–29 cover nine different dates. They show no such collision. Repeating one mode could also replace its own summary.

**1.6.** Both earlier jobs serialized participating writers and staged the observation directory. They could finish successfully without a change. Otherwise the commit label used the UTC date of writing, which could differ from the reporting date. A competing writer outside that group could still prevent the ordinary push. Even an unambiguous local summary did not establish remote publication.

## 2. What binds the proposed effect?

**2.1.** An ordinary attempt has one fixed closed target, even when it updates several prior dates. A protected manifest binds mode, attempt and publication IDs, outcome, equal start and end dates, captured base, optional prepared commit, bounded diagnostics and a changed-file map with positive lengths and content digests. The writer uses the same ID in both roles. The syntax check accepts two individually valid IDs. Hosted attempt, mode and exit have further comparisons. The interpretation also needs the applicable rules because this manifest has no independent schema version.

**2.2.** Separate the following interruption points.

| Last known state | What remains to establish |
| --- | --- |
| Local file changes, no manifest | Whether a complete candidate exists. A dirty checkout can block a fresh start. |
| Progress staged, complete manifest, journal still running | Verify actual files and match attempt, mode, dates and the expected local revision. The journal alone cannot select a result. |
| Commit created before its identity was saved | Reconcile ancestry and exact bytes with the manifest. The local head can already disagree with the recorded base. |
| Recorded prepared child | Recheck its direct parent, changed files, contents and permitted transitions. Sample the remote before another effect. |
| Submission attempted, reply missing | Establish [what the later read proves](04-Lost-replies-and-checkpoints.md) before relying on success or failure. |

A fresh hosted attempt normally has a different identity and disposable working storage. Retrying for the same date alone cannot establish continuity.

**2.3.** The ordinary publication path checks the designated branch, disjoint protected roots, empty staging area, allowed pending paths, size, digest, content and Git blob identity in either object format. It checks the following scope distinctions as well.

- A target state body cannot lose an existing family or change independently reconstructed data.
- Dated descriptions can change only on the target, with an acquisition clock and no historical source revision. An existing dated entry requires an advancing clock and protection of a previously transferred description.
- A complete target audience family is protected. A historical [views repair](../01-Observation/04-Daily-traffic-and-late-views.md) needs the same ID, the old label, an eligible omission and the clock of the new target views control. The latter can itself record an omission. Other dated audience families stay fixed.
- New history and flow range markers through the target have separate treatment. The dated audience comparison alone cannot establish the validity of all Git measures.

A manifest preserves the proposed bytes across publication. It cannot prove that the correct source observations were selected before those bytes were recorded.

**2.4.** Consider two eligible views omissions on January 1 and 2, with a January 14 target. A response on January 15 contains 4 total and 3 unique views on January 1 alone. Keeping the clock and all unrelated evidence, a constructed proposal can put the pair on January 2 instead. It can also put a compact 0/0 on January 1. Both alternatives passed the isolated date-scope test. Changing the earlier label, clone pair or clock, or removing the target change failed it. The correct daily reader distinguishes all three proposed amounts or dates. The two positive variants can even give the same total for the month.

Compare the exact date, ID, family and decoded pair while the transient source and candidate are both available. Repeating the date-scope check later cannot recover an unrecorded source pairing. These examples challenge the information available to one check. They establish no incorrect ordinary acquisition or actual branch change.

## 3. A competing branch update

**3.1.** The ordinary writer intends one direct child for the admitted changes across dates. With no change to submit it can confirm the sampled compatible remote. If the branch has advanced, both ancestry and the net difference from the captured base matter.

| Other change since capture | December ordinary compatibility test | Residual risk |
| --- | --- | --- |
| Documentation or chart only | Outside the compared dependency paths | A schema-only edit can still change a governing interpretation. |
| Read-time languages, format groups or repository groups only | Explicit exceptions among classification rules | A new chart can group identical observations differently. |
| Observations, metadata, measurement classifications, runtime, workflows or Git attributes | A remaining difference blocks ordinary reapplication | Different dates or files can share scopes, rules and anchors. |
| No adequate parent proof | Compatibility unproved | A failed traversal also requires investigation. |

**3.2.** A compatible advance permits one reapplication and verification against the new base. It can occur before submission or after a refused attempt. No further reapplication follows a second conflict. A changed proposal must be a direct child with the checked effects. The update requires the expected tip at the decision point. A writer can lose that race even after validation. A shared queue for participating jobs leaves other writers possible.

**3.3.** Requiring exact base equality even for unrelated changes gives an easy-to-audit refusal rule. It can also forfeit an expiring observation after a documentation edit. Admitting every disjoint path would miss shared dependencies. Reapplication has an evidentiary advantage only where compatibility can be demonstrated. A changed definition outside the path filter calls for renewed judgment even when the mechanical comparison succeeds.

## 4. Historical corrections use different evidence

**4.1.** For a changed historical Git package, bind repository ID, pin, inclusive dates and family, starting revision, measurement-rule digest and exact changed files including explicit absence for deletion. Require the [full verification receipt](02-Pins-progress-and-verification.md#5-what-verification-establishes) on the same ordered scope and manifest. At a descendant remote revision the measurement rules must still match. Compare three versions of each affected logical group, including absence and clocks.

| Base, proposal and remote | Consequence for an authorized group |
| --- | --- |
| Proposal equals base | Preserve the remote group. |
| Proposal differs and remote equals base | Apply the proposal. |
| Remote equals the changed proposal | Retain agreement without adding another copy. |
| All three differ | Refuse the conflict. A newer clock alone cannot select the winner. |

**4.2.** The grouping matters. Explicit history and flow for one ID-day are coupled. Flow can require a census change. A history-only scope cannot change explicit flow. A concurrent views pair can survive a new history interval on the same date. A missing-discovery placeholder is unnecessary when real discovery exists. A competing clock on the same history interval is a competing value. Identical counts in that interval do not resolve it.

**4.3.** For selected stock IDs even other changed files can carry competing reconstructed evidence. A remote stock change must already be represented consistently in the proposal. An additional anchor outside the interval can preserve an already confirmed state. It cannot manufacture a new one. State bodies precede calendar encoding so confirmations resolve against merged anchors. Check the resulting archive and the allowed path set.

For example, replacing a March 2 range with March 1–2 can preserve the March 2 zero while turning March 1 from unknown into zero. Testing intersection with March 2 cannot detect that new answer. Compare the [expanded evidence on both sides](../03-Evidence/04-Confirmations-ranges-and-corrections.md), including dates with no file, preserved fragments and independent siblings.

**4.4.** Restoring preserved provider evidence instead derives changes from the sealed observations against the fetched tree. Existing confirmed observed state and settled audience families limit the possible changes. A changed latest catalog or missing proposed content fails this route. Git replay cannot substitute for that provider evidence.

**4.5.** Both historical routes check the direct child and sample the tip again before ordinary fast-forward submission of changed data. If a rewind from the sampled base to an ancestor were possible in the intervening gap, the child could still be a fast-forward from that ancestor. A guard requiring the exact expected base would reject it. Neither guard establishes an absence of intervening changes that returned to the expected tip. Actual branch policy determines which movements are possible.

**4.6.** A verified historical interval can be counted as published before local synchronization. A concurrent compatible advance can yield an admitted remote child whose parent differs from the original local base. Local synchronization can then report failure. A later interval can fail independently. Neither retracts the admitted change. Recompute the outstanding scopes against the observed branch.

## 5. What a chart release adds

**5.1.** In the normal hosted path, successful publication can permit a chart refresh even with degraded required coverage. Rendering fetches the branch again. Its observation tree or grouping rules can already differ. A refusal with a changed base can trigger a second rendering attempt. Failure can leave the previous images in place. Historical data publication has no corresponding guarantee of a chart refresh.

**5.2.** Bind the chart bytes, rendering rules, reference date, observation tree and the evidence selected for the figure. An unchanged data publication can coexist with a changed drawing. A new measurement can also leave the drawing unchanged. Rebuilding an image from a new branch reconstructs the new reading, even if the filename and caption survive. Reproducing an earlier reading requires its own edition and permission to show it.
