# Which date changes when acquisition runs late?

**Theme · Time** — Bounded synthesis at 888d0c6a for the documentation candidate. For the analyst, a closed UTC day places an upper limit on events. It does not fix a midnight stock, a provider response window, the observation clock or the latest edition of a result. Shifting every field to the same date loses at least one of these meanings.

- 1. Derive the normal and historical cutoffs.
- 2. Separate event clocks from evidence and knowledge clocks.
- 3. Apply display and valuation calendars to the same evidence.
- 4. Evidence and scope of reuse.

## 1. Which clock supplies the upper bound?

**1.1.** A scheduled time, a hosted run's creation and recorded start, job startup, and the start of an individual request describe different events. At H, 02:17 UTC is the nominal normal schedule. The job establishes its epoch before checkout. The normal calculation uses the supplied aware start, the recorded job time when available, otherwise the applicable UTC startup clock. Let D be its UTC calendar date minus one day. The canonical event day d covers midnight inclusive through the next UTC midnight exclusive. Normal processing keeps D fixed, including after a retry crossing midnight. The collector does not accept a replacement normal interval chosen by the caller.

A job starting just before midnight UTC on January 1 closes December 31. Processing after midnight January 2 does not extend that run's bound. A new January 2 job closes January 1. Historical planning that establishes the cutoff after discovery can already select January 1 even if the historical job began on January 1. This is path-dependent. A manual interval needs its own closed-day bounds. A reconstructed date says nothing about whether a particular scheduled run happened.

**1.2.** In 99 scheduled collection records, 73 belonged to the earlier 02:00 setting and 26 to 02:17. Their mean creation offsets measured against the nominal time on the same UTC creation date were 6:30:40 and 9:19:17. They are descriptive offsets. They cannot assign a missed time slot, identify scheduler internals or isolate the effect of moving off the hour. Three recorded failures have durable previous-date partitions. The older September sample shares this run history. Counting it twice would not help establish causality. A guaranteed time of availability would need a separate service guarantee and evidence.

## 2. Evidence has more than one time coordinate

| Quantity | Logical attribution | Evidence and correction |
| --- | --- | --- |
| Membership and observed provider state | D for normal observation | Traversal or family response can occur later. Contacts can differ within one date. An unchanged description can retain an earlier clock. |
| Reachable Git event | UTC committer day under the chosen graph | A new head can introduce or withdraw old events. Author time, push time and acquisition do not date the event. An observed head may contain later work excluded from the closed event series. |
| Reconstructed stock | Selected first-parent state at an event cutoff | A replay clock says when reconstruction was done. It cannot establish the historically observed default head. |
| Daily Traffic | Exact returned UTC bucket day | Dated evidence can arrive late. Age for the views exception uses the UTC receipt date, not just D. |
| Rolling list | Observation associated with D | A list's effective interval needs its own evidence. A heading on D cannot delimit its window. |
| Verification and publication | Scope of a check and edition of the result | A later check can support a prior measurement without changing its original clock. Remote admission and chart generation can occur later still. |

**2.1.** At the earlier product cut a single launch stamp served multiple uses. The H request path records a response-end clock in UTC seconds or a qualified fallback. Rounding can collapse distinct events. A last stamp or a migrated start proxy cannot be turned into an exact acquisition. The stable number on two successive dates can even carry an earlier returned evidence clock on the second date when the reader falls back to a different anchor. An as-of selection and a confirmation on the requested date have different warrants.

**2.2.** The alternative of indexing samples by acquisition day makes late arrivals directly visible. If a single T from startup supplies every sample date, a run crossing midnight still misdates at least one family. One closed reporting day with explicit acquisition, event, window and verification coordinates better serves the aligned daily comparison. The strongest reason to change would be a need to reconstruct all within-day attempts or values available at a particular instant. That requires an actual event history. Retaining only a final daily vector and relabeling it cannot answer the stronger question. An old edition is evidence of what was published then, conditional on which intervening publications are observable.

## 3. Display and valuation clocks

**3.1.** H selects the latest complete discovery no later than UTC yesterday and any narrower requested bound, starting in 2026. A monthly row begins in January 2026 even in later years. A weekly row begins January 1 of the reporting calendar year, then uses Mondays. The first and last cells can be short. Daily coverage begins six calendar months before the day after the reporting date, with day-of-month clipping. For January 5, 2027 the two weeks are January 1–3 and 4–5. The displayed week beginning December 28 does not include December activity here. Daily starts July 6. For December 30, 2026 it starts June 30. Starting at July 1 instead drops 14 measured commits in this cut. Horizontal padding or bar width cannot supply elapsed exposure for a rate.

**3.2.** Changing a price on a UTC committer date reprices the reference activity, without dating a real model call. The API event, account rollout and valuation boundary can differ. The same applies to a release versus authoring day, or to a clock used to group review or operation events proposed outside H. Use a day boundary only for a quantity defined on it. Even fully measured UTC days cannot recover a month divided at a non-UTC midnight without finer events.

Carry D and receipt to Audience, the independent event cut to Reachability, acquisition and confirmation to Conservation, publication sampling to Recovery and displayed periods to Display. Reopen with a clock-source change, offset conversion, provider horizon, workflow start rule or new consumer needing an earlier information cutoff. Historical schedule cause and unavailable intraday facts remain unknown.

## 4. Evidence and scope of reuse

Use [RSL-005](../coverage/RSL-005_Theme-contracts.md) at 888d0c6a. A suffix selects the occurrence of a source key there. [SRC-001](../coverage/SRC-001_Research-lineage.md) binds H and older cuts. Each row assigns the indicated aspect. Shared origins count once.

| Claim | Assigned units | Disposition and discriminating grounds |
| --- | --- | --- |
| TM1 | CS03, CS08, CS11, PUBLISH.2, TECH.2, CS14.4, CS14.7 | §1. Former attribution, delay and resource assumptions tested by RSL-002 T1–5, RSL-009 F2–4, RSL-010 J7 and EVD-002. |
| TM2 | CS05, CS10, TIME, PUBLISH, PAIR, FUNCTION, CS14.2, CS14.3 | §2. Preserve separate event, observation, recovery and sealing clocks. RSL-003 A1–5, RSL-006 G2, RSL-008 C5 and EVD-008 qualify the common-date proposal. |
| TM3 | CS13, VIEWS, DAILY, DAILY.2, RENDER, PAGES, CS14.6 | §3.1–3.2. Proposed timelines and analytical extensions remain conditional. RSL-013 V1 and EVD-014 bind actual windows. |
| TM4 | STRESS, VALUE.3, RATE, PRICE | §3.2. Attribute counterfactual work independently of provider events. See RSL-016 V4–5 and EVD-017–018. |
