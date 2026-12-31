# Which day does a late observation measure?

A job starting at 23:59 UTC on 1 January targets 31 December. A response at 00:01 on 2 January still belongs to that job. The extra two minutes can close an opportunity to recover an older audience bucket without advancing the target. A new job starting at 00:01 would instead target 1 January.

The following model explains the normal collection and reporting rules of 31 December 2026. A closed day has elapsed. How much of it was measured, what was already known and which results a reader saw require separate evidence.

1. Derive the target and test the midnight boundary.
2. Interpret the schedule and observed delays.
3. Identify the clocks behind an amount.
4. Calculate the periods that actually reach the reader.

## 1. Deriving the upper bound

**1.1.** Convert the actual start instant S to UTC, take its calendar date and subtract one calendar day. Call the result D. For any event day d, include instants from 00:00 UTC on d up to, but excluding, 00:00 UTC the following day. Midnight belongs only to the later day. A date extracted before converting the time zone can select the wrong month and year.

| Start with offset | UTC start | Normal D |
| --- | --- | --- |
| 1 Jan 2027, 00:01 at UTC+03 | 31 Dec 2026, 21:01 | 30 Dec 2026 |
| 1 Jan 2027, 00:00 UTC | 1 Jan 2027, 00:00 | 31 Dec 2026 |
| 14 Jan 2027, 23:59:59 at UTC−01 | 15 Jan 2027, 00:59:59 | 14 Jan 2027 |

**1.2.** Normal collection uses an explicitly supplied time with zone, otherwise the recorded job start if available, otherwise the collector's UTC startup clock. The scheduled job records its epoch before checkout. A normal caller cannot substitute an interval. D remains fixed across pagination, retries and later midnights. The UTC date open at startup stays excluded from daily event and Traffic selection even if it closes during the job. A delayed *start* can advance D. Delayed *processing* can change what is visible and how old a bucket is.

**1.3.** A new full-history Git plan without an explicit upper bound can determine its last closed day after discovery. A discovery spanning the January midnight in the opening example can therefore give it 1 January as an upper bound. An explicit historical interval uses ordered, inclusive closed dates. A replay has its own measurement time and selected graph. The ability to reconstruct an event for a day says nothing about whether a normal job ran then.

**1.4.** A uniform extra day of lag would leave a larger buffer for late sources. It also delays fresh results and consumes an opportunity in a finite recovery window. The present boundary maximizes recency subject to using elapsed UTC days. A stronger reason to wait would be evidence of a source-specific settlement interval and a consumer needing the settled value. Day closure alone cannot supply either premise.

## 2. A schedule is a request for an opportunity

**2.1.** The normal schedule in this edition is 02:17 UTC. The schedule, run creation, recorded run start, job start and first source contact are separate events. Default-branch scheduling can be delayed or omit work. Compare actual records to the schedule in force for each record before inferring timeliness.

**2.2.** In 99 scheduled collection records through 31 December 2026, subtracting the nominal UTC time on each record's creation date from its creation timestamp gives the following offsets. They describe the visible records. The subtraction assumes no knowledge of the intended scheduler slot.

| Schedule | Creation dates | Records | Median offset | Mean offset | Recorded successes |
| --- | --- | ---: | --- | --- | ---: |
| 02:00 UTC | 23 Sep–5 Dec | 73 | 6 h 09 min 13 s | 6 h 30 min 40 s | 70 |
| 02:17 UTC | 6–31 Dec | 26 | 7 h 07 min 48 s | 9 h 19 min 17 s | 26 |

**2.3.** Creation and recorded start coincide to a second in 98 records. The remaining difference is 692 seconds. Runtime after creation cannot explain the earlier offset. Different periods, changing workload, changed software and missing slots preclude isolating the effect of shifting the minute. No record was created on 3 December in this selection. The cause remains unknown. The three recorded failures each coexist with saved evidence for their respective previous dates. A run identifier can cover another attempt. Count actual attempts, dates, durable results and refreshed graphics separately.

## 3. Place each timestamp next to its claim

**3.1.** One daily label aligns several populations. They do not form one simultaneous observation.

| Clock or date | What it places | What can differ |
| --- | --- | --- |
| Reporting day D | Normal discovery and the day's observed stocks | A scan or a head observed after midnight can already contain later changes. |
| Source receipt A | End of a particular acquisition, where supported | A fallback, an older run-start proxy or a conservative common clock can be less specific. |
| Committer date | UTC event day for a commit reachable from the selected head | Author date, reported push, first discovery and later entry to the graph can all differ. |
| Bucket day d | Exact UTC date in a daily views or clones result | A later receipt can supply an earlier missing views pair. |
| Rolling window | Interval summarized by a list when both endpoints are known | A list attached to D can overlap adjacent lists. D alone cannot supply either endpoint. |
| Reconstruction time | When a historical Git state or event was measured | Which default head was actually visible in the past can remain unknown. |
| Verification time | When a declared set or interval was checked | A new check can support old amounts without replacing their measurement clocks. |
| Publication and display | Which evidence and presentation editions were available | A saved correction can precede any chart showing it. |

**3.2.** For a source response the recorded end is converted to UTC seconds. A missing end can use a supplied fallback. A reversed interval after conversion fails validation. Two different requests within the same second can have equal clocks. `observed_at` therefore needs its `time_basis`. A `source_observation` belongs to source acquisition, a `run_start_proxy` stands in for an unknown acquisition and `git_reconstruction` dates a reconstruction. A group clock can be the earliest member clock. None identifies a visitor, measures the provider's finality or proves that two amounts came from one response.

**3.3.** Consider a stock of 8 bytes measured for 30 December at 02:05 UTC on 31 December. The unchanged value is confirmed for 31 December at 02:05 UTC on 1 January. With no further observation, the as-of reader can return 8 for 1 January with the confirmation clock, then 8 for 2 January with the **earlier** block clock. The first fallback can see the previous day's confirmation. A later search for stored changes can skip it. Both carried amounts remain last known. A reader computing time since last verification needs the sequence of confirmations. A resolved value alone is insufficient.

**3.4.** Dating each stock by its acquisition day helps answer when it arrived. Dating all stocks by the start day fails even that test if two families straddle midnight. A common reporting date with separate source clocks instead supports comparison against the closed day. Neither convention recovers every intraday attempt from a final vector. To answer what was known at a particular instant requires evidence available by then, with the corresponding edition and ordering. Applying today's corrected archive retrospectively answers a different question.

**3.5.** The September 2026 collector used one startup instant for multiple families. A normal repeat could replace the repository row, language and public list partitions for its reporting day, and rewrite reachable activity with fresh timestamps even at identical totals. Those timestamps cannot order individual requests. Equal values, unchanged bytes and preservation of each attempt are three different tests.

## 4. A figure has a separate cutoff

**4.1.** For the dashboard, bound the reading by UTC yesterday at reading time and by the requested upper date if earlier. From 1 January 2026 onward, select the last day at or before that bound with a [complete owner scan](01-Owner-discovery-and-membership.md). Without one there is no such reporting date. Call the date R. Its selection establishes the portfolio, leaving coverage of particular measures open.

**4.2.** The last included date is R. Let E be the exclusive end, R plus one day. Monthly periods start in January 2026. Weekly periods restart on 1 January of R's year and then at each Monday. Daily periods begin six calendar months before E, clipping the day number to the end of the destination month if necessary. Truncate the final period at E.

| R | Monthly extent | Weekly start and ending cells | First daily date |
| --- | --- | --- | --- |
| 30 Dec 2026 | Jan–30 Dec 2026 | Starts 1 Jan. Last cell 28–30 Dec. | 30 Jun 2026, since June has no 31st |
| 5 Jan 2027 | Jan 2026–5 Jan 2027 | Only 1–3 Jan and 4–5 Jan 2027 | 6 Jul 2026 |

**4.3.** In the December example, shifting to 1 July would discard 14 measured commits. In the January example, carrying in the Monday of the previous year would add days from the wrong reporting year. Neither bar width nor horizontal padding measures exposure. To compare rates, use actual included days and their coverage. A period split at a non-UTC midnight generally cannot be reconstructed from UTC day totals. Event attribution, pricing dates and actual service usage likewise require their own clock evidence.
