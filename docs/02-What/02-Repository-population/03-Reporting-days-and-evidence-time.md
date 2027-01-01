# Reporting days and the clocks behind an observation

An audience bucket can expire during a job whose target date stays fixed. A commit can be counted on an earlier date after a new merge. A corrected chart can appear days after either change. To explain a difference, identify the clock relevant to the question.

The candidate inherits the December 2026 closed-day rule. Proposed choices concern admissible clock evidence and the boundary of a new historical plan. The rules here are FIXED for the candidate.

1. Distinguish a scheduled opportunity from an actual start.
2. Select the dates for normal work and reconstruction.
3. Identify the time asserted by each measurement.
4. Test what a reader could have known at a particular instant.

## 1. Opportunity, attempt and start

**1.1.** `W-SCHEDULE` **Inherited.** Normal collection has a daily scheduled opportunity at 02:17 UTC and a manual entry on the main branch. Scheduled Git reconstruction is separately optional, at 08:17, 14:17 and 20:17 UTC when enabled. Its manual entry remains distinct. These times are scheduling commitments. They supply no guarantee of punctual execution, source availability, publication or chart refresh.

**Check.** A scheduled opportunity with no matching execution record supplies no observation and does not establish a cause. Two attempts for one recorded run can target different days. A failed result can coexist with published partial evidence.

**1.2.** `W-START` **Proposed.** Bind the actual start of the attempt once. For a hosted job use its recorded start before checkout. For a standalone invocation use collector startup. An explicitly supplied zoned instant may represent that boundary in a controlled invocation. Do not substitute a nominal slot, run creation, first request or an operator-selected historical date. On a missing required start, conflicting authoritative starts or unknown zone, withhold normal work for which the cutoff cannot be established.

**Check.** A hosted attempt starts at 23:59 UTC and finishes checkout at 00:01. The first instant governs. Restarting the process inside that attempt retains the cutoff. A new attempt after midnight has a new cutoff. Taking first contact would simplify the clock evidence but let checkout duration choose the day. Reconsider only if the governing start boundary changes.

## 2. Closed date selection

**2.1.** `W-CLOSED-DAY` **Inherited.** Convert actual start to UTC. The preceding Gregorian calendar day is the normal reporting date D. Each day includes its starting midnight and excludes the next. Fix D throughout the attempt, including waits, continuations and retries. No normal date interval override is permitted. Exclude event dates and daily Traffic buckets after D, even if they close during processing. Earlier dates require their own admission grounds. Discovery and observed stocks are assigned to D even when acquired later.

| Start | D |
| --- | --- |
| 1 January 2027 at 00:01, UTC+03 | 30 December 2026 |
| 1 January 2027 at 00:00 UTC | 31 December 2026 |
| 1 March 2028 at 00:00 UTC | 29 February 2028 |

**Check.** A 15 January start at 23:59 UTC selects 14 January. A receipt at midnight on 16 January still cannot supply a normal 15 January bucket. The age of a 1 January bucket at that receipt is fifteen calendar days. It has passed a fourteen-closed-day limit even though the attempt originally included it. Delaying the start itself to that midnight selects 15 January instead.

**2.2.** `W-HISTORY-DATES` **Inherited.** Historical Git work covers the full accessible history of the selected graph or ordered inclusive closed UTC dates. Use the same verified head or evidenced empty state throughout a repository's plan. Keep an existing plan's dates on a genuine resume. Preserve the difference between reconstructing past Git evidence and a normal observation for an earlier reporting day.

**Check.** A request from 31 December through 1 January contains two calendar days if both have closed. Reject an inverted range and a range ending on an open day. Replaying a closed range supplies no substitute for an unobserved daily audience pair.

**2.3.** `W-PLAN-CUTOFF` **Proposed.** Explicit bounds must already be closed when accepted for planning. For a new full-history plan with no explicit upper bound use the last closed UTC date at plan creation following discovery. Apply that date across the plan. A held plan does not advance merely because today's eligible history is longer.

**Check.** Discovery starts at 23:59 on 1 January and the new plan is established at 00:01 on 2 January UTC. It may end on 1 January. Normal collection started at the first instant would target 31 December. Using the earlier instant for both would simplify comparison but omit a closed date from a fresh historical request. Prefer an explicit common bound for a comparison that requires alignment.

## 3. Acquisition, event and verification

**3.1.** `W-EVIDENCE-CLOCK` **Inherited.** Preserve `observed_at` as a UTC instant with its `time_basis` wherever the observation is dated. A `source_observation` dates source acquisition. A `run_start_proxy` stands in for an unknown acquisition using the start of the historical run. A `git_reconstruction` dates historical Git measurement. Keep the clock of the evidence separate from any later verification of that evidence. A confirmation of an unchanged state can be newer than the state it supports.

**Check.** An unchanged tree measured on Monday and checked on Thursday can have both a Monday measurement and a Thursday check. Displaying Thursday as a new measurement would overstate what was done. A common conservative clock for several members cannot establish the exact receipt time of each member.

**3.2.** `W-RECEIPT` **Proposed.** Require the actual end of a new acquisition whenever a source result depends on receipt. Use the final successful receipt for a completed scan and the corresponding response for each separate family. Validate instants with known offsets at their available precision before expressing new receipt clocks as whole UTC seconds, dropping the fractional part. Require a receipt at or after the attempt start and any supplied acquisition start. Reject a reversed interval, including a reversal hidden by rounding. Preserve tied seconds as ties for subsequent ordering. Without a usable end, withhold the dependent observation and keep the reason. No new proxy may satisfy a freshness test.

**Check.** A request beginning at 00:00:02.800 and ending at 00:00:02.100 UTC fails. Two valid responses ending at those times in separate acquisitions can both have a stored second of 02. An inferred fallback would salvage more replies but could admit an expired bucket or stale replacement. A separately attested receipt with sufficient precision and the same scope could restore eligibility.

**3.3.** `W-TIME-SUBJECT` **Inherited.** Keep the following dates and instants distinct even if their values coincide.

| Subject | Governing date or instant | Limit |
| --- | --- | --- |
| Reachable event | UTC day of the Git committer instant | Neither author time nor the date the commit became reachable |
| Observed stock | D with the acquisition of the selected state | Can already include a commit dated after D |
| Reconstructed stock | Selected state for the requested historical date | Gives no proof of the head actually visible then |
| Provider push | Reported push instant | Independent of the response, event and verification clocks |
| Dated audience | UTC midnight identifying the exact returned day | A later valid receipt can preserve the original bucket date |
| Rolling audience | Source interval when both bounds are established | D is the reporting association. Unknown bounds stay unknown. |

**Check.** A commit dated 2 January can already be in the tree observed for 1 January. A commit dated 31 December can first become reachable in the same tree. Neither event belongs to the 1 January count. The provider's push time cannot decide either event day.

## 4. Information available to a reader

**4.1.** `W-INFORMATION-CUTOFF` **Proposed.** A claim about what was available by an instant requires an accessible edition established by that instant and evidence of the relevant publication or delivery. State the audience and cutoff. A reconstruction or later correction cannot move the availability of the corrected result into the past. Distinguish the requested range, last eligible reporting day, excluded end of the displayed period and release time.

**Check.** A correction published on Friday for Monday can change an offline result on Friday while Thursday's image remains unchanged. To answer what the image showed on Thursday, use that release or withhold the claim. Recomputing Monday with the latest archive is simpler and useful for a revised history. It answers the historical availability question only with separate proof of equivalent content and delivery.
