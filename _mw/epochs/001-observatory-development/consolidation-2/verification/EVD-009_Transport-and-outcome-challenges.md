# Acquisition costs and outcome challenges

**Scope.** S and H resolve through coverage/SRC-001. Criterion for RSL-009 is the ability to predict attempted work, retained evidence, quality and publication eligibility separately. Collector, reconstruction, publication and rendering commands were excluded. No credentials, protected checkpoints, production response bodies or monitored repositories entered these checks.

## Recalculate the September claims

At S parse the nine records under the former owner root in `_collection/runs.csv`. Subtract second-precision UTC starts from finishes within each mode. The normal durations in date order are 219, 231, 212, 204, 208, 241, 224 and 275 seconds. Sum 1,814, mean **226.75 s**. Replace the CS11 value 226.6 for this ledger. Retain the endpoints and 178 s for the single backfill. EVD-002 measures a distinct clock. Neither queue delay nor Git push time belongs in this subtraction.

Cross-check `repository-status.csv` with run counts. All 236 rows have full-history activity status, 213 have both normal snapshot statuses ok, 23 skip both. Traffic returns 96 ok, 117 aggregate-only and 23 closed-days-only. No recorded error-prefixed status. The membership of the last run is 28. Select its per-ID latest snapshot using the registry at S. Sum commit counts before date filtering. Result 6,550 with individual counts 3 to 1,751. Every file count is exact in that sample, from 2 to 1,966. This is the population in EVD-005. Do not substitute the 6,272 closed-event sum.

Let n be admitted repositories, p those receiving public detail, t those with a tree request, l the pages fetched by discovery including any empty terminator, cᵢ the declared reachable count. Assume success, full pages until the last, no identity movement, extra sources or retries. S uses numbered owner pages, a separate head query, then an unconditional history iterator even with a missing head. A missing head suppresses its tree call. With exactly n entries returned by discovery before filtering, l = floor(n/100) + 1.

| S path | Model under those assumptions | Result for last population |
| --- | --- | ---: |
| Normal REST | l + 4n + t + 2p, detail, languages, both daily series, available trees and both public lists | 1 + 112 + 28 + 24 = 165 |
| Backfill REST | l + 2n | 57 |
| GraphQL either mode | n + sum of max(1, ceil(cᵢ/100)) by ID | 28 + 83 = 111 |

The largest individual contribution is 18 history pages. The normal total of 276 and backfill total of 168 are conditional call counts for the **same later** sample. The September backfill actually reports 23 IDs. With one discovery page this yields 47 REST calls under the same success assumptions. It has no matching contemporary snapshot bound here for a GraphQL recount. Dividing the pooled 6,550 by 100 and rounding up gives 66, missing 17 per-repository page boundaries. A retry or metadata fallback can increase work. An earlier failure can also reduce it.

## External constraints

Consulted on 2026-12-31 for the provider rules, separately from any claim about observed operation. The [REST primary and secondary limits](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api) and [GraphQL limits](https://docs.github.com/en/graphql/overview/rate-limits-and-query-limits-for-the-graphql-api) distinguish a common authenticated user allowance of 5,000 REST requests per hour and 5,000 GraphQL points per hour from other authorization contexts and secondary controls. The latter can couple services. An HTTP 200 GraphQL reply can contain failure. The [REST operating guidance](https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api) favors serialized calls, honoring retry instructions, waiting for reset on exhaustion, otherwise waiting at least a minute for secondary limits and backing off with a stop. A changing documentation page supplies no historical header trace. No inference of actual allowance, competing usage, resolution of conflicting headers by the server, or GraphQL point charges.

## Deterministic transport trials

Use H `scripts/github_api.py` with an injected queue of in-memory replies or exceptions, a monotonic clock starting at 0, wall seconds 1,000 plus elapsed and sleep advancing both. Use defaults except the stated bound. Each trace compares result or code, exact sleeps, attempt counter and queue consumption. Bound the printed exception to exclude the test marker. Network access is replaced. Body acquisition timestamps remain outside the virtual-clock oracle.

| Trials | Cases and expected H behavior |
| ---: | --- |
| 7 | Repeat 500, 502, 503, 504, timeout, connection or URL error four times. Sleep 1, 2, 4 seconds. End in server or transport error. |
| 5 | 401 and bare 403 yield permission denied. 404 yields not found, 408 unexpected status and 501 server error. One call each. |
| 6 | 403, 429 and 503 with retry delay 7 then success. Two 403 messages with rate hints sleep 60, then succeed. A hint beyond the bounded 8,192-byte prefix yields permission denied. |
| 5 | Two unqualified 429s sleep only 60. Next delay 120 exceeds timeout. A delay 61 stops immediately. Zero remaining with reset 1,045 sleeps 46. Add retry delay 2 to the same reply and H sleeps 2. A valid HTTP-date at 1,015 yields 15. |
| 4 | 500 at one second of remaining budget and 429 at a single allowed attempt end with the triggering code, without sleep. A broken JSON object and two bytes at a one-byte limit fail separately. |
| 4 | Non-object or null data in GraphQL fails. HTTP 200 partial data with an error identified by type or message as throttling waits 46 under the reset fixture and returns only the subsequent successful payload. |
| 6 | Empty continued page and repeated URL stall. A next page beyond the shared cap fails. A short continued page proceeds. Non-list fails. Unparseable continuation on an otherwise valid page can terminate with a prefix. |

Eight more comparisons inspect subsequent transitions. A generic GraphQL error alongside zero remaining and partial data rejects that result yet a second query can go out immediately. A successful REST reply with the same zero/reset blocks the next REST call without spending a request while GraphQL continues. REST is still blocked at 45, allowed at 46, then the combined three-attempt cap binds. A two-second deadline bounds the opener and refuses a new call at equality. A 75-second throttle stops retry, refuses another call immediately and permits one at 75. These are client decisions. Neither continued permission from the provider nor a strict wall-time bound on all underlying I/O follows.

## Decision surface

Parse H with Python 3.12.16. Isolate only the last three statements of `observatory.run_collection` after the stock plan, replacing finish by the identity function. Enumerate the power set of discovery, history, stock, flow, views, clones, calendar, stock_text, languages, paths, referrers, metadata and replay. Use one issue per selected family. The expected classes derive from the six required families, calendar neutrality and any other recorded limit. Results for **8,192** combinations are 8,064 degraded, 126 limited and two complete. This tests precedence including impossible combinations. Discovery exceptions and fatal exits precede this expression.

Compare the outcome dictionary to `publish.ADMITTED` and the four exit numbers in the normal workflow. Both match. Evaluate only the last expression of `publish._report` for six states (0 through 4 plus absent) crossed with committed, already_published, unchanged, unknown, failed and not_started. Six of 36 pairs succeed. Missing or fatal remains unsuccessful. All 8,275 comparisons passed including the transport, clock and binding cases. Twelve local tests in test_github_api also passed. This is author verification of bounded branches, using the implementation under examination. The workflow shell, provider, durable effects, operational recovery and charts were not exercised.
