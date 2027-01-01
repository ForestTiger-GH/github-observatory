# Collection limits, retries and deferred work

An operator needs to know which requests can still run, which observations might expire and which work remains outstanding. An unused local allowance cannot grant access. Reaching a bound changes the available evidence.

The candidate inherits the bounded operating modes. The proposed envelopes and precedence rules are FIXED for the candidate. A ceiling limits authorized work. It gives no guarantee of throughput, termination of a remote operation or eventual completeness.

1. Select the operating scope.
2. Bound source attempts and retries.
3. Identify the applicable time and material budgets.
4. Distinguish delayed work from a successful observation.

## 1. Operating scopes

**1.1.** `W-REGULAR-SCOPE` **Inherited.** Normal collection covers [the fixed reporting date](../02-Repository-population/03-Reporting-days-and-evidence-time.md#2-closed-date-selection), with automatic discovery, daily Traffic, applicable rolling lists, provider observations, Git state, closed activity and bounded reconciliation. Preserve the [narrow exception for earlier views](../03-Measured-quantities/03-Daily-traffic-and-late-views.md#3-correcting-a-past-date). Text measurement is enabled by default. LFS pointer inspection is optional. A local command can write to a separate existing evidence archive with its sibling metadata. Local completion alone causes no remote update.

**Check.** With a settled views pair and missing clones, the earlier views gaps do not independently require another views request. A normal repeat cannot select yesterday's target after today's actual start has advanced the cutoff.

**1.2.** `W-RECOVERY-MODES` **Inherited.** Local Git reconstruction can retain protected work between attempts. Hosted reconstruction on main recovers bounded intervals from published coverage. Recovery of preserved observations has a distinct source and scope. No historical mode acquires a fresh daily audience or provider observation about a past date. Keep [access and isolation](../01-Observatory-boundary/02-Source-access-and-retention.md) in force in every mode.

**Check.** A lost worker and a preserved public archive permit a new historical Git attempt against authorized sources. A missing prior popularity list remains missing unless eligible retained observations support the repair.

## 2. Source attempts

**2.1.** `W-REQUEST-BUDGET` **Proposed.** Allow at most 5,000 dispatched REST and GraphQL attempts together per normal or historical Git invocation, including discovery, continuation, identity rechecks, fallbacks and retries. A local operator can lower the positive integer bound. Allow up to three retries per logical request. Bound one response at 16 MiB and its read timeout at the smaller of 60 seconds and remaining authorized time. Require remaining time and capacity at dispatch. A refusal before dispatch consumes no attempt. Charge a dispatched request even if no reply is readable. Distinguish provider resource charges, native Git transfers and these local attempts.

**Check.** A fresh fully successful pass with one account lookup, L discovery pages, six requests per ID and four additional requests per public ID costs 218 attempts for L = 1, 28 IDs, 12 public. With 217 slots at least one of those calls cannot be made. A cheaper pass after a failed lookup need not have accomplished the same work.

**2.2.** `W-REQUEST-OUTCOME` **Proposed.** Allow a bounded repeat of an authorized read after transport failure, HTTP 500, 502, 503 or 504, or a recognized throttle. Recognize 429, a 403 with a usable rate indication and an explicit GraphQL rate error. Hold other 401 or 403 denials for an access decision. A 404 establishes no deletion. Reject a GraphQL reply with any errors even if it supplies data. Reject oversized or malformed responses and unresolved continuation under [the traversal rule](../02-Repository-population/01-Repository-identity-and-discovery.md#2-the-population-an-observer-saw). An operation with an uncertain external write outcome is outside this retry permission.

**Check.** HTTP 200 carrying one repository and an error cannot close a scan. A denied list need not invalidate an independently acquired daily pair. Taking a partial response can save calls only where the provider defines a separable result and the target admits that qualification.

**2.3.** `W-RETRY-BOUND` **Proposed.** Respect every applicable source restriction, including on an otherwise successful or unusable reply. Treat an explicit retry delay or UTC retry date as a lower bound of at least zero. For zero remaining capacity require a usable reset, allowing max(0, seconds to reset) + 1 second. Use the latest applicable bound. Without any explicit bound use delays of 1, 2 and 4 seconds for successive ordinary retries or 60, 120 and 240 for throttling. Defer a retry if its required wait exceeds 60 seconds or reaches the governing deadline. Reassess after waking. Release no affected resource early, even for another request.

Keep independent core and GraphQL restrictions separate. Apply shared or uncertain restrictions to every potentially affected resource. If the applicable permission or its time cannot be established, suspend the affected calls pending clarification. Do not ignore a restriction because the immediate request has no retry left.

**Check.** A two-second hint with exhausted capacity and a reset 45 seconds away requires 46 seconds. With exactly 46 seconds left, defer. A failed GraphQL reply carrying the same exhausted capacity still prevents another affected query. Using only the shorter hint would be justified if it expressly superseded the reset restriction.

## 3. Execution envelopes

**3.1.** `W-TIME-ENVELOPE` **Proposed.** Apply these hosted limits from [the attempt start](../02-Repository-population/03-Reporting-days-and-evidence-time.md#1-opportunity-attempt-and-start). Charge elapsed setup, waiting and earlier work to the enclosing time. An inner allowance cannot extend an outer one.

| Scope | Authorized envelope |
| --- | --- |
| Normal | 240 minutes overall. With e seconds spent before source work, allow S = min(12,600, max(0, 13,200 − e)) seconds for that work. Heavy Git work ends by S − min(900, S/10) seconds from the same origin. |
| Hosted historical | 210 minutes overall. Use a 180-minute working deadline from start with the last 20 minutes reserved for publication and finalization. Within source time allow at most 35 minutes per repository and 12 per package. Defer a new package at 30 seconds remaining or less. |
| Standalone normal or historical Git | Default 12,600 seconds for source work, reducible to any positive whole second. Apply any shorter external grant with its own reserves. |

**Check.** Starting normal source work after 12,600 seconds leaves 600 seconds including only 540 for heavy work. A graph started after another 500 has at most 40 of those seconds. Restarting a timer per repository would defeat the reserve. Separate envelopes would require genuinely separate grants.

**3.2.** `W-MATERIAL-ENVELOPE` **Proposed.** Use powers of two for MiB and GiB. Keep an effective positive budget for content inspection, object count, temporary disk, concurrent workers, native work and text comparison. The following limits apply to new source content admitted for inspection in the stated scope. Charge each fresh read by its full logical size and one object, including a repeat read. Reuse of a proved compatible result does not charge a new read. Count the measured paths and operations independently of reuse. Keep the same proof requirements with automatic native Git, explicitly required native Git or native access disabled. If a necessary operation is unavailable in the selected mode, retain the gap.

| Scope | One blob | Logical content and objects | Workspace |
| --- | ---: | --- | --- |
| Normal, per ID across stock and flow | 100 MiB | 1 GiB and 100,000 objects | At most 4 GiB with 2 GiB left free across the job |
| Local historical, per ID separately for stock and flow | 1,024 MiB | 32 GiB and 1,048,576 objects | 50 GiB with 10 GiB left free, two workers |
| Hosted historical, per package | 1,024 MiB | 8 GiB and 262,144 objects | At most 10 GiB with 2 GiB left free, one repository at a time |

For historical work limit an individual difference calculation to 300 seconds and 1 GiB of working memory. An authorized local historical configuration may vary material, worker and workspace limits explicitly, with 32,768 objects per configured GiB of content. Retain the effective settings. Refuse work exceeding a bound or eroding a reserve. Never infer unmeasured text from size alone.

**Check.** One 150 MiB text candidate exceeds the regular ceiling even with 1 GiB free. It can fit a historical read. The resulting difference in coverage must remain explainable. A single uniform small limit would simplify comparisons at the cost of permanent gaps for large objects. Reconsider if all eligible sources fit or resource limits change.

## 4. Deferral and priority

**4.1.** `W-WORK-PRIORITY` **Proposed.** Protect expiring daily opportunities across eligible repositories before optional detail or repeatable historical replay. Protect core current measurements before extra text or pointer work. When older flow awaits recovery, reserve at least 15% of the time remaining at the optional material pass for that recovery. Count at most 30 distinct nonempty flow dates per ID per normal invocation by default. Permit a local positive limit through 366. Charge on attempt even if work is unfinished. Report a missing historical state as a stock recovery proposal with ID and bounded closed dates.

**Check.** With 1,000 seconds left and recovery outstanding, optional detail can use at most another 850 seconds. Two nonempty channels on one date cost one date. Empty channels and a proposed stock interval do not consume additional flow dates. Equal shares from startup could bound monopolization but risk losing expiring evidence. Reassess if recovery starvation persists.

**4.2.** `W-PENDING-AGE` **Proposed.** Track unresolved required flow per ID, event date, channel and compatible population. Preserve the first pending reporting target, last attempt and later distinct reporting targets with a resolved head while the obligation remains. At seven such later targets or more require a degraded result for outstanding core flow. Core covers operations, distinct paths and both byte sides. Exclude limitations confined to optional text from this escalation. Do not infer the count from elapsed days or silently reset it after a failed attempt. When prior progress cannot be established, report unknown age and unresolved core separately. A verified population change closes the superseded obligation and opens any new pending work on its own basis.

**Check.** A day pending on 30 December with a resolved head on each new target through 6 January reaches seven. Seven repeats on 30 December add nothing. Losing the comparison record cannot prove either zero or seven. A calendar deadline would be easier to audit but would count days without a recovery opportunity. Reconsider it if elapsed staleness itself becomes the governing requirement.
