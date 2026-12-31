# Which operational questions need additional evidence?

The December 2026 archive supports comparisons of selected Git history, repository state and audience observations. These facts alone cannot measure review delay, deployment performance, actual charges or authorship. Several distinct operational histories fit the same observations.

The following models describe what would make such a comparison meaningful. They are conditional alternatives. They grant no additional collection or release authority.

1. Distinguish purpose, activity and process evidence.
2. Identify the events needed to measure delivery.
3. Aggregate time without inventing precision.
4. Evaluate inventory, usage and collection health.

## 1. Purpose, content and activity

**1.1.** A repository purpose is a curated description. Possible purposes include product, library, registry, analysis, method, experiment, pilot, infrastructure, gateway, legacy and other. A purpose may change. A dated assignment answers a different question from restating earlier activity under today's purpose. A primary sector, a many-to-many project relation and a purpose can coexist without being interchangeable.

**1.2.** An alternative classification of material into code, tests, documentation and specification, research, data, automation, build, configuration, assets and unknown would be a different vocabulary from the [recorded roles](../02-Git-measurement/05-Material-roles-and-aggregation.md). Preserve rule order, overrides and unresolved mass to make comparisons meaningful. A name or language mix cannot reconstruct the original path-level classification once the underlying evidence is absent.

**1.3.** A commit, changed line, issue, pull request, build and deployment each has a different identity and clock. A later merge can introduce earlier events. A deployment can contain several changes. A repair can involve several attempts. Counting whichever event is most available would change the unit. A daily count also cannot identify the original links between those events.

## 2. A delivery claim needs transitions

**2.1.** For issues and pull requests distinguish identities and opened, ready, reopened, transferred, closed and merged transitions. Filter pull requests out of an issue count when the interface also returns them. Preserve draft eligibility and the date at which size was measured. Backlog of 10 plus two opens minus three closes predicts 9. One reopening and a transfer in could instead leave 11. Direct backlog observations and transition reconciliation answer complementary questions.

**2.2.** Three merges and one opening today can give a ratio of three. It is not a probability that a newly opened request will merge. Define the entry cohort and observation horizon. Use distinct eligible closures for a fraction of closed requests that were merged. Define treatment of items still open, reopened or never ready. Creation to first review, readiness to merge and creation to closure require different pairs of instants. Omitting unfinished cases can make a slow process appear fast.

**2.3.** For automation distinguish the definition inventory, logical runs, attempts and jobs. A failed attempt followed by success gives one successful final run and one failure among two attempts. Trigger and cancellation policy affect denominators. Two simultaneous 60-second jobs can consume 120 job-seconds within 60 elapsed seconds. Submission, start and finish give queue, execution and total elapsed times when ordered. A matched next success can suggest recovery of a particular automation stream. It cannot establish service restoration.

**2.4.** For a release distinguish drafts, prereleases, publication times, asset versions and counters. A drop in downloads can follow asset replacement. A valid increment needs the same assets, or separate matched contributions and explicit reset handling. A release tag alone does not establish a production deployment.

**2.5.** Identify the service, environment and deployment with its ordered status history. Earlier statuses can expire. Count completed production releases separately from attempted starts. The following comparisons require linkage unavailable in the present measurements.

| Comparison | Evidence that would distinguish it |
| --- | --- |
| Deployment frequency | Qualified production deliveries and an exposure interval |
| Change lead time | The change's selected origin and its actual production delivery |
| Failed deployment recovery | An identified failed deployment, service impact and restoration time |
| Change failure fraction | A defined failure condition linked to distinct eligible deployments |
| Deployment rework fraction | Defined remediation evidence and linkage to the relevant delivery population |

A failed test, new tag and successful release can all occur without a production transition. Distinguish product delivery from the Observatory's own publication of evidence.

## 3. What remains after aggregation?

**3.1.** Even exact medians and sample sizes cannot recover a combined median. Combine [1, 1, 1] with [9, 9, 9, 9, 9]. Replace the second sample by [1, 1, 9, 9, 9]. Both group sizes and both medians remain unchanged. The pooled median moves from 9 to 1.

**3.2.** One compact alternative keeps counts of durations in common, nonoverlapping bins. Use zero as the initial lower bound. Include the lower bound and exclude the upper bound. Leave the final tail open. The example boundaries below are choices for comparison, with no claim that these bins have been collected.

| Duration | Internal boundaries |
| --- | --- |
| Issue or pull-request duration in hours | 1, 6, 24, 72, 168, 720 |
| Runtime in seconds | 30, 120, 300, 900, 1,800, 3,600 |
| Queue in seconds | 10, 30, 60, 300, 900 |

**3.3.** With disjoint events and identical clocks and bins, pooling adds counts bin by bin. To locate a nearest-rank 90th percentile among n finished observations, find the first cumulative count reaching the ceiling of 0.9n. For ten runtimes, eight below 30 seconds, one at 30 and one above 3,600, the ninth belongs to [30,120). From the histogram alone its exact duration is lost. No percentile exists for an empty sample. Record invalid negative durations separately from unknown times and unfinished events. Exact event-level pooling preserves more options at a higher cost in access, retention and disclosure.

## 4. Inventory, use and freshness

**4.1.** A billed usage comparison needs the applicable account, period, product, priced unit, quantity and treatment of discounts and adjustments. Running time alone can mix different prices and parallel jobs. A cache inventory gives counts, bytes and possibly age. It cannot establish hit rate. Artifact count, size and expiry cannot prove downloads. An API-equivalent valuation under assumptions supplies no missing invoice.

**4.2.** Branch counts, protection and required-check settings depend on visible scope and observation time. Community metadata can show the presence of a file without evaluating its usefulness. Dependency inventories depend on manifest coverage, resolution method and scan edition. Distinguish direct and transitive only when the evidence supports it. Security findings remain outside the archive. A cached provider statistic can cross-check a matching cohort only after checking generation status, source revision and exclusions such as merges or empty commits.

**4.3.** For collection health distinguish attempts, logical operations, successful replies, admitted observations, branch changes and reader-visible releases. Quota, time spent and effective coverage have different denominators. A last check can be newer than the last successful measurement. Source lag and publication lag can move in opposite directions. A matching conditional response can avoid transfer only with a usable prior representation under compatible scope and visibility. The archive cannot reconstruct a complete request ledger.

**4.4.** Incremental traversal can reduce repeated work when an earlier proof remains valid. An unchanged head can still admit a previously future-dated event. An advance can introduce events with older dates. Divergence can remove them. A deliberate 24–48 hour overlap catches only bounded lateness. A weekly full comparison can expose later discrepancies if the source remains accessible. Deduplicating solely by object ID loses changes of status. A failed page cannot advance a complete prefix. A general event stream cannot establish completeness for every domain.

**4.5.** Additional observations would change the exposure boundary. Aggregating early reduces detail at the cost of later linking and exact recomputation. Fine-grained events can identify participants even without names. Separate the necessary analytical question, available measurement, authorized retention and [allowed delivery](../04-Recovery-and-disclosure/05-Visibility-retention-and-disclosure.md). Until the missing evidence and authority are established, retain the narrower answer or the specific unknown.
