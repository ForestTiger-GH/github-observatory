# Which check can detect the wrong date?

**Integration challenge at H for S02–S05 and S11.** Compare an expected result specified from the authoritative dated-bucket conditions with the actual isolated input handler, compact encoding, date-scope gate, query and dashboard data selection. Then alter the proposed result after selection. The gate can check that a transition has an eligible omitted day and matching clock. Those fields cannot prove which day and amounts were present in the transient source reply. The positive handler and the altered-candidate tests have different subjects.

## 1. Controlled comparison

Python 3.12.16 and the source at H. Use a disposable three-partition fixture for one neutral ID 11. Use a fake object returning dictionaries only, temporary local files, simulated blob records and a fixed clock. No source requests, collection command, repository recovery, real credential, renderer, publication, checkpoint operation or external effect. The affected implementation boundaries are scripts/observatory.py 386–460, sources.traffic_bucket, daily.write_day and read_day, publish.py 575–652, analytics.query and readme_data.read_dashboard. The checker and producer share daily decoding and the omission predicate. This is an author test with a separately specified expectation.

Use January 2027 throughout. Set the normal target to day 14. Put prior evidence on days 1 and 2 at day 3 00:31 UTC. Both have a settled clone pair 7/2. Day 2 has an explicit view omission. Day 1 varies. Preserve both older labels across a rename. On day 14 set a complete singleton discovery and a new label. The fixture varies creation independently of old rows to challenge the effect of a later conflicting bound. The source offers a historical clone replacement 99/4 as an unrelated negative control.

Cross all seven dimensions.

| Dimension | Cases |
| --- | --- |
| First day's views | Explicit source omission, confirmed 0/0, confirmed 6/2, absent |
| Response receipt UTC | 15 at 23:59:59, 16 at 00:00:00 |
| Target prior views | Absent or previously complete zero |
| Final identity | Matches or resolves to ID 12 |
| Creation bound | Day 1 or 2 |
| View reply | 4/3 for day 1, 4/3 for day 2, invalid 2/3 for day 1, failed reply |
| Target in a usable response | Present 5/1 or omitted |

For each case use the existing dates as historical candidates. Invoke only the dated selection helper with this fixture, persist its changed days inside the temporary root, and present before/after byte maps for actual changed paths to the transition predicate. Check both pairs on both earlier dates through the reader. Compare labels, the changed source clock, the state of the corresponding target control and byte equality of untouched earlier partitions. Repeat the exact synthetic response with the same clock, comparing all three files. The experiment isolates date selection. A replay with a later acquisition could legitimately change a still-omitted target clock.

**Independent arithmetic.** Only a matching identity with an unresolved target can supply a historical update. For day 1 additionally require the matching reply, creation on day 1, prior omission and the earlier receipt. Either target response shape is admissible. This leaves 2 combinations. For day 2 fix identity, unresolved target and day 2 reply. All four day 1 priors, two clocks, two creation choices and two target shapes are eligible, giving 32. The two sets are disjoint. The remaining 478 cases preserve both earlier partitions. This is a count of cases with symmetric inputs in some branches, without probability weights.

**Outcome.** All 512 transitions passed the dated gate and matched those expectations. In all 512 the immediate identical replay produced the same bytes. In 12 cases with day 1 control present, earliest creation, matching identity, unresolved target and day 1 reply, inspect the daily viewer series as of day 14 by substituting the neutral reference ID and fixing the reading clock on day 16. The omission gives 3 before expiry or no value at expiry. Settled 0 and 2 retain their respective values. Day 2 has no point for these 12 cases. No drawing or publication is implied.

## 2. Challenge the checker on the same pair

For both admitted day 1 results preserve the original reply and construct six alternatives separately. Recompute the compact files after each alteration. Evaluate the scope predicate against the same prior partitions. Compare each alternative with the known correct result before restoring the fixture.

| Alteration | Dated predicate | Deciding witness |
| --- | --- | --- |
| Move the pair to the other eligible omission, restoring day 1 | Accepts | Reader and daily series move the unique 3 from day 1 to day 2. The sum of observed views stays four over the two days. The source had no day 2 pair. |
| Change 4/3 to compact 0/0 at the eligible key | Accepts | Both the day and control remain eligible. Only comparison with the admitted quantities distinguishes the changed payload. |
| Replace the old clone pair with 8/2 | Rejects | Non-views evidence changed. |
| Substitute a new historical label on that day | Rejects | The previous day label is protected. |
| Give the repaired bucket a different admissible clock | Rejects | No changed target control matches it. |
| Restore the original target bytes | Rejects | There is no new anchor. |

These twelve gate outcomes establish an information limit. They do not establish that the normal writer produced incorrect data, that all other gates accept these variants or that any bad result reached a branch. A current or later reader lacking the original reply cannot re-derive the exact source pairing merely by repeating the same date predicate. A scoped comparison while both representations exist can establish fidelity without retaining the raw response. At publication after a lost reply compare the typed candidate and affected neighbors against the sampled state, using the separate inference limits in RESE-001. A new accepted date, permission rule, clock, protected scope or independent witness changes the relevant comparison.
