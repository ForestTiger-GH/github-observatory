# Which observation can still be recovered?

A missing views bucket and an unmeasured Git change can both appear as gaps. Their recovery opportunities differ. The exact bucket may disappear from the provider's window while the pinned Git objects remain available. Running the same steps tomorrow can therefore close one gap and leave the other permanent.

The following model separates source limitations, local budgets and measured outcomes. Numerical limits describe the 31 December 2026 configurations or the explicitly identified historical examples. They do not predict the resources a particular run will receive.

1. Choose a recovery question.
2. Count the work at each source.
3. Account for throttling, deadlines and ambiguous responses.
4. Predict which work gets deferred.

## 1. Four different recovery questions

**1.1.** Identify the lost evidence before choosing a substitute.

| Question | Required witness | What would change the answer |
| --- | --- | --- |
| Can I read the original result? | An admitted edition, its definitions, coverage and selection | A surviving checkpoint alone cannot supply an observation. A prior published result can remain readable without a checkpoint. |
| Can I finish this attempt? | Compatible saved scope, identity, progress and still-valid inputs | A new target, owner, authorization or conflicting base can invalidate that continuation. |
| Can I measure the same population again? | A preserved pin, accessible objects and equivalent interpretation | A changed head can give a new history. An unreachable side commit may be lost. |
| Can I obtain a fresh observation about the old date? | A source still able to identify that exact date and an applicable admission rule | A current language map or a current head cannot reconstruct a former provider reply. An expired opportunity stays open as a gap. |

**1.2.** A repeat while the date is still the target can supply a missing family. An older [views omission](../01-Observation/04-Daily-traffic-and-late-views.md) has a narrower opportunity. It can reuse a newly required daily views response. No additional call is necessary for every older eligible date. A settled target can eliminate the request. Confirmed zeros and independent clone pairs survive this exception.

**1.3.** A different route uses preserved observations from an identified archive revision. The December rules distinguish dated descriptive changes, provider counters, push, languages and the four audience families. Check date, stable ID, provenance, source format and admission. Skip a provider family already confirmed for that date. Keep a complete, partial or inapplicable audience control in preference to restoration. An older item needs its own parent evidence. Introducing a historical state record does not establish a discovery cohort. This route can restore only retained eligible facts.

**1.4.** For example, 2,643 pairs per daily family in an earlier preserved archive matched the corresponding December archive values by ID and day. For each family 441 differed on the acquisition clock or its basis. Restating all 2,643 as freshly observed would invent a time claim. Agreement is expected for transferred evidence and provides no second independent source.

**1.5.** A failed request can have different downstream consequences depending on its position. A failed initial identity lookup can leave a later metadata lookup possible. Failure of the final identity check after daily replies prevents their admission, yet the initial valid response may support a provider snapshot. A malformed individual list and a failed visibility recheck have different effects on remaining work. A failed history walk after head resolution can still leave stock measurable. No failed traversal establishes absence from an owner set.

**1.6.** In September 2026 a manual historical operation could refresh the registry, rebuild activity on the then reachable graph and update both recent daily traffic families. It skipped repository and language snapshots and both rolling lists. Its September 22 start targeted September 21 and reported 23 successes out of 23. A success under that scope supplied no missing snapshot or popularity list. Compare [what the older status could retain](03-Competing-writes-and-publication.md) before treating a repeat as evidence for one particular attempt.

## 2. Count work by request and population

**2.1.** For a fresh, successful authenticated target let L count discovery pages, N the repositories already eligible and P the public subset. Assume every daily pair, language map and applicable list is needed, every recheck succeeds, metadata can use the initial identity response, and there are no retries. The request count before graph and material work is

**1 + L + 6N + 4P.**

| Term | Work |
| --- | --- |
| 1 + L | Authenticated account and owner traversal |
| 4N | Identity lookup, two dated audience requests and identity recheck |
| 2N | Language request and identity recheck |
| 4P | Two independent public lists, each followed by a recheck |

At N = 28, P = 12 and L = 1 this gives 218 attempts. A prior complete family can skip work. An earlier failure can reduce work or require another lookup. A measured total below 218 on such a population would not establish better efficiency without the same required work and outcome.

**2.2.** A September 2026 configuration counted differently. Under successful numbered discovery with exactly N entries, a final short or empty page gave L = floor(N/100) + 1. With T tree requests its normal REST model was L + 4N + T + 2P. The historical mode needed L + 2N. For the later 28-ID sample with all trees and 12 public repositories these give 165 and 57. The recorded historical run had 23 IDs, giving 47 under the same one-page assumptions.

**2.3.** For the September graph path add one head request per ID and at least one history page per ID. With full pages of 100 until the last, the page count for ID i is the larger of one and the ceiling of its reachable count divided by 100. The 28-ID population had 6,550 reachable commits, requiring 83 modeled history pages plus 28 head requests. Pooling first gives 66 pages and misses 17 boundaries. The 6,272 closed events refer to another population. An unchanged number of newly eligible events can coexist with a growing graph.

**2.4.** The eight earlier normal elapsed intervals in seconds were 219, 231, 212, 204, 208, 241, 224 and 275. Their sum is 1,814 and their mean is 226.75. The one historical interval was 178 seconds. These observations exclude queue delay and subsequent publication. They cannot convert a current request count into runtime. Even one hypothetical sequence of four 60-second stalls with sleeps of 1, 2 and 4 seconds would take 247 seconds. Treat that as arithmetic on the stated assumptions, without a hard bound on transport duration.

## 3. What a retry consumes

**3.1.** The normal December client counts at most 5,000 attempted requests across REST and GraphQL, including retries. It treats core and GraphQL blocks separately but shares the attempt allowance and deadline. Provider accounting can instead charge requests, query points and coupled secondary limits. An allowance of 5,000 REST calls per hour and 5,000 GraphQL points per hour in a common authenticated context gives no guarantee of either allowance for this job. Other actors and the actual credential matter. Diagnostic subdivisions do not create new allowances.

**3.2.** A default request has a 60-second timeout, at most three retries and a 16 MiB response limit. The earlier of the request and remaining run deadlines bounds the attempted read. A new attempt at the deadline is refused. Distinguish the following transitions.

| Observation | December client behavior | Limit on interpretation |
| --- | --- | --- |
| Transport failure or HTTP 500, 502, 503, 504 | Bounded retry, normally after 1, 2, 4 seconds in the absence of other instructions | A transient error does not imply the resource is missing. |
| 401 or unqualified 403 | Permission failure | An unrecognized rate indication can lead to this classification. |
| 404 | Resource not found for this request | The observer may lack access. Deletion is unproved. |
| 429 or recognizable rate evidence on 403 | Throttle the corresponding resource and consider retry | Only a bounded prefix of an error reply is inspected. |
| HTTP 200 with GraphQL errors | Reject even with partial data. A recognized rate error can retry. | Success of transport cannot establish a full result. |
| Malformed, oversized or stalled traversal | Stop the affected read | A missing or unreadable continuation can still look final. |

**3.3.** A usable retry delay in seconds or as an HTTP date takes precedence. Otherwise, when remaining capacity is zero and a usable reset exists, the delay is the nonnegative time until reset plus one second. Otherwise the exponential delay starts at 60 seconds for throttling and one second for ordinary retry. The delay may equal the timeout but may not exceed it. The proposed wake time must precede the deadline. Separately, a retry needs both an unused retry for this request and another attempt in the shared budget. With one of each left, a two-second delay and a 60-second timeout, three seconds until the deadline allow the wait. Two seconds until the deadline do not. Dispatch checks the budgets again on waking. A recognized throttle can still block later calls. A blocked request rejected before dispatch consumes no attempt.

**3.4.** Let wall time be second 1,000, remaining capacity zero and reset second 1,045. The reset rule gives 46 seconds. Add a two-second retry hint and the tested client waits only two. A generic GraphQL error can also reject the partial data and leave a new query immediately possible despite the exhaustion header. These constructed cases distinguish local willingness to send from source permission. The historical ledger cannot establish how often throttling occurred or how a live service would respond to these retries. If both limits bind, waiting for the later one respects both at a cost in remaining work. If applicability is uncertain, suspending the resource avoids an unjustified retry. Reliable evidence that one signal supersedes the other would change that inference.

**3.5.** Serial requests limit overlap but can consume a shared deadline. A successful response exhausting core can leave GraphQL locally available. After a later attempt consumes the last shared slot both stop. A last failed attempt can return its triggering error while the next request reports budget exhaustion. Count the attempt, retry, reply, admission and recovered amount separately.

## 4. Which work fits?

**4.1.** The normal hosted job records its start before setup and has a 240-minute allowance. From source work start, with e seconds already spent, its source duration S in seconds is the smaller of 12,600 and the positive remainder of 14,400 − e − 1,200, using zero if exhausted. Without an enclosing job deadline only the configured source timeout supplies that bound. The heavy phase cutoff measured from the **same origin** is S minus the smaller of 900 and S/10.

| Already spent | Source duration | Heavy cutoff |
| ---: | ---: | ---: |
| 0 s | 12,600 s | 11,700 s |
| 1,800 s | 11,400 s | 10,500 s |
| 12,600 s | 600 s | 540 s |
| 13,200 s | 0 s | 0 s |

Discovery and earlier provider reads consume those durations. The reserves leave an opportunity to finalize and publish. They cannot guarantee success.

**4.2.** Work proceeds across the portfolio through dated audience, provider snapshots, graph evidence and material work. Core stock and current flow precede expensive text or optional pointer inspection. With older flow waiting, the second pass leaves 15% of then-remaining time for recovery. With 1,000 seconds left, that pass can use at most another 850 before this cutoff. Earlier work can already have consumed the budget. Equal time per repository would limit monopolization but can lose expiring daily observations while repeatable work runs. A permanently strict priority for current work can starve recovery.

**4.3.** The normal limit of 30 charged flow dates applies per repository to the nonempty work it counts. A second channel on the same day does not cost another date. An empty channel, a planned stock repair and a graph enumeration are different work. Deferred jobs are ordered by last attempt, pending start, age of the event, ID and channel. The order and reservation provide no bound on time to completion.

**4.4.** A pending day and channel retains a first target, last attempt and last counted target. On a later target with a resolved head it can accrue one count even without a new successful measurement. A repeated target accrues no second count. For a first pending target of 30 December, seven qualifying subsequent targets through 6 January can elevate missing core flow to a required issue. Seven retries on 30 December cannot. Text-only limitations and already settled work differ. Calendar age alone cannot tell which occurred.

**4.5.** When time runs out, distinguish the work that remains reproducible from evidence set to expire. A scheduled repair is a proposed interval. A [completed measurement and verified interval](02-Pins-progress-and-verification.md) require their own evidence. A display can also lag after both succeed.
