# What does a Git change establish about the work?

An accepted change can come from a short script or many failed attempts followed by a single edit. Git can establish parts of the transformation. It cannot identify labor hours, consumption of a model, payment or asset value from that transformation alone.

The examples use the Observatory's evidence available on December 31, 2026, through the last reporting day of December 30. The cost and workload models in this section are conditional analytical alternatives. They add no measurements to the archive.

1. Choose the quantity to be explained.
2. Recover comparable events and material.
3. Reproduce the two-sided text selection.
4. Test origin, attribution and the limits on inference.

## 1. Seven questions behind one cost label

**1.1.** Each question has its own unit and evidence. A dollar sign alone cannot distinguish the answers.

| Question | Unit and sufficient basis for the stated use |
| --- | --- |
| Observed activity | Events or measured material in an identified Git population under its controls |
| API-equivalent value | Currency for a specified representation of that activity at specified rates |
| Workload sensitivity | Assumed tokens and conditional price under an explicit model of unseen activity |
| Actual consumption | Metered requests, tokens by charge class and separately metered tools with reconciled scope |
| Incurred expense | Applicable contract, payer, funded usage, credits, adjustments and settlement or other recognized charge evidence |
| Labor | Attributed work time with a rule for overlap and waiting, and a labor rate for monetary use |
| Asset value | A separate economic model with a use, benefits, horizon, alternatives and valuation basis |

**1.2.** A reference calculation can be exact for its convention even if no model ran. A workload model can include drafts and retries that the reference calculation omits. It already prices the represented production under different assumptions. Adding the two charges would generally count production twice. Purchased credits, included service and an invoice describe yet other populations.

## 2. Start from the selected graph

**2.1.** Fix the stable repository ID, [graph edition and object format](../02-Git-measurement/01-Commit-graphs-and-dated-state.md), closed UTC committer day and channel. Count each reachable commit once within that repository. A rename retains identity. Another branch observation need not add a commit. The same object in another repository can count again for per-repository output. A global measure of distinct work would require a separate equivalence rule even for identical bytes.

**2.2.** A root or one-parent event belongs to the ordinary population. A merge compared with its first parent can include material already counted on another path. A separate integration calculation can measure that effect. Adding both payloads as new production can duplicate work. A [rewritten graph](../02-Git-measurement/02-History-replacement-and-verification.md) can retain the count while invalidating the old text amount. Recompute affected dependent estimates against the new evidence and keep the previous edition for as-issued comparisons.

**2.3.** Identify the unit before choosing an estimate.

| Unit | What it preserves | What it can lose |
| --- | --- | --- |
| Commits | Recorded packages, including a package with no file change | Multiple tasks in one commit or many commits for one task |
| Operations and path-days | Repetition by operation, breadth by daily primary path | Work on the same path across dates and identities of individual paths |
| Full endpoint bytes | Whole files involved in each comparison | Amount actually inspected and amount changed |
| Inserted and removed LF segments, code points and encoded bytes | Gross text change in the [chosen comparison](../02-Git-measurement/04-Text-segments-and-encoded-bytes.md) | Minimal keystrokes, token boundaries, discarded drafts |
| Dated text stock or net change | Material present or difference between supported endpoints | Work subsequently removed, including complete reversals |
| Clones | Separate observed replication activity | Who used a result, its usefulness and any causal connection to the cost |

**2.4.** Counting complete changed segments can replace a full old line and a full new line for one changed character. A provider patch alternative needs complete file pagination, intact lines and separators, removal of patch framing and exact endpoints for omitted or truncated material. A page beyond 300 files need not be the last. A 3,000-file service limit can defeat completeness. A missing patch does not prove a zero-sized change. The December native comparison supplies aggregates without retaining those patches.

## 3. How much text is comparable?

**3.1.** Across 581 calendar partitions, history controls and their two channels identify 18,741 recorded commits on 384 dates, including 18,647 ordinary and 94 integration events. Positive ordinary counts occur on 858 ID-days and positive integration counts on 52, possibly overlapping. The [annual display](../05-Comparison-and-display/05-Sector-bars-and-portfolio-totals.md#2-three-measures-on-three-calendars) begins in January 2026. Its 18,393 differs by 348 earlier events. Neither count certifies evidence for every inaccessible historical event.

**3.2.** For each positive ordinary ID-day evaluate `characters_added` and `characters_deleted` independently against their text controls. Every selected day has complete operation coverage. Text coverage is different.

| Insertion | Removal | ID-days |
| --- | --- | ---: |
| Complete | Complete | 725 |
| Complete | Inapplicable | 117 |
| Inapplicable | Complete | 1 |
| Inapplicable | Inapplicable | 1 |
| Partial | Partial | 12 |
| Partial | Inapplicable | 2 |

**3.3.** Requiring both sides complete keeps 18,247 ordinary commits, 2,461,472,606 inserted and 1,022,137,595 removed code points. All reported contributions across the 858 yield 2,526,968,183 and 1,022,138,703. Subtracting these totals cannot estimate missing text. It mixes the selection of complete pairs with known contributions on excluded days.

**3.4.** The strict selection is useful for comparing two models on identical evidence. It drops some legitimate creations and deletions. A procedure specific to the operation can admit a creation without an old text side if absence of that side is established. It needs a different treatment for an unreadable old side of a modification. Keep binary content, large-file pointers, copied files, formatting, vendor and generated material, undecodable changes and exclusions visible. A pointer's text cannot measure its referenced payload.

## 4. Origin and effort require additional evidence

**4.1.** Distinguish demonstrated direct model output, automated collection, deterministic generation or transformation, copying and unknown origin. A JSON research note and a JSON export can have the same type and different origins. A [measured role](../02-Git-measurement/05-Material-roles-and-aggregation.md) describes the classifier's decision. A repository sector describes an analytical grouping. Neither identifies a producer.

**4.2.** Among reported ordinary character contributions, CSV and TSV account for 408,476,196 inserted and 164,344,022 removed. Collected data account for 58,875,914 and 47,753,509, all CSV in this sample. Unknown role accounts for 1,636,463,273 and 746,962,456. These classifications intersect. Excluding CSV and TSV is a reproducible sensitivity test, with no assurance that remaining material is authored. The Observatory also observes its own exports. Counting repeated exports as fresh model output can dominate a small manual change.

**4.3.** An assumption of complete attribution to AI for the selected commits is a scenario. A different attributed fraction needs an allocation rule for both events and material. A commit can mix origins. Neither a large edit nor a long elapsed interval identifies Chat, Work, a model or its reasoning effort. Git event dates support an attribution convention. They do not recover push, inference or billing times. Even an exact committer hour would only place a Git event. Dividing a daily count by 24 cannot reconstruct hourly bursts.

**4.4.** Hold the change fixed. A manual version needs zero model tokens. A second version permits any number of unsuccessful requests before the same accepted edit. A third investigation produces no commit. Consequently Git supplies neither a positive usage floor nor a finite upper bound. Parallel work can also make two elapsed hours correspond to four person-hours or to a few minutes of supervision. A rate times elapsed time cannot resolve this.

Calibration would require a separately permitted sample of matched tasks, evidence of model and surface, attempts including failures, charge classes, quality and accepted results. Labor additionally requires evidence of active effort. A measured high percentile would still be conditional on the sampled population. Use matched metering for actual usage when available. Keep raw source, paths, prompts, identities and private traces outside the observation archive.
