# Which state and check apply on a date?

The candidate reader selects one family at a time. A later check can support a dated event without supplying a new measurement of its files.

1. Choose a source and a family.
2. Resolve a date or an interval.
3. Apply an event threshold.

## 1. Bind the available histories

**1.1.** `H-STATE-QUESTION` **FIXED.** Realize [W-QUERY-SOURCE](../../02-What/06-Reader-results/02-State-selection-and-freshness.md#1-supported-timelines) and [W-QUERY-SOURCE-ERROR](../../02-What/06-Reader-results/02-State-selection-and-freshness.md#1-supported-timelines). Set snapshot_source to observed by default. Allow an explicit reconstructed source only for stock_tree and stock_reachable. Keep provider counters, push instant, language map, legacy reachability, current Git reachability and Git tree distinct under [H-VECTOR](../04-Evidence-reconciliation/06-State-selection-and-correction-survival.md#1-identify-the-whole-state). For an event or audience request reject any nondefault snapshot or source option. For a push instant require one explicit ID, one day and no reducer. Reject unsupported modes before looking for a value.

Use one source throughout the selection. Compare two sources only as separately qualified readings. A valid missing family remains missing. Combining sources could increase coverage but would change the selected population or time basis. Revisit only with proof that they establish the same requested property.

**Check.** Twelve files observed and ten reconstructed can yield two answers. A missing observed tree does not become ten. Reconstructed provider languages are an invalid request even on a date with no observations.

## 2. Choose before filtering

**2.1.** `H-POINT-SELECTION` **FIXED.** Realize [W-CONFIRMED-READ](../../02-What/06-Reader-results/02-State-selection-and-freshness.md#2-one-date), [W-LAST-KNOWN-READ](../../02-What/06-Reader-results/02-State-selection-and-freshness.md#2-one-date) and [W-STATE-ORIGIN](../../02-What/06-Reader-results/02-State-selection-and-freshness.md#2-one-date) for one day under [H-STATE-QUESTION](04-State-selection-and-history-thresholds.md#1-bind-the-available-histories). Apply [H-LAST-EVIDENCE](../04-Evidence-reconciliation/06-State-selection-and-correction-survival.md#4-resolve-missing-dates). Use partition by default. Require direct evidence, a valid confirmation or applicable interval. For explicit as_of only, look back through a gap or wholly unmeasured family. Stop at the most recent measured family even if it supplies only a partial result or a measured sibling zero. Withhold on a relevant broken proof. Extract the requested field from the selected family alone.

Keep requested date, selected reporting date, body date in state_day, effective evidence date, clock and precision, source in provenance, independent check and actual carry in state_carried. Mark a carried complete reading last_known and a carried partial reading partial. Preserve relevant failed attempts. Leave unknown dates absent. An older body confirmed on the requested date is current for that question.

**Check.** A 30 December body confirmed on 31 December supplies the same prior state on 1 and 2 January through two gaps. Only the latter two carry. A measured zero stars with unknown forks on 1 January prevents use of five older forks on both days. A per-field lookback would import a different state.

**2.2.** `H-INTERVAL-SELECTION` **FIXED.** Realize [W-INTERVAL-STOCK](../../02-What/06-Reader-results/02-State-selection-and-freshness.md#3-one-selection-per-repository) and [W-INTERVAL-CHOICE](../../02-What/06-Reader-results/02-State-selection-and-freshness.md#3-one-selection-per-repository). For numeric stocks over multiple dates require first_per_repository or latest_per_repository. These policies on one date use that date alone. Take the union of eligible IDs over [H-PORTFOLIO-FILTER](02-Repository-selection-and-overlapping-groups.md#2-intersect-the-declared-axes). Keep an unresolved population separate. For each known ID visit dates in reporting order for first, reverse order for latest. Use the same [H-STATE-QUESTION](04-State-selection-and-history-thresholds.md#1-bind-the-available-histories) and resolve [H-STATE-WITNESS](../04-Evidence-reconciliation/06-State-selection-and-correction-survival.md#2-locate-a-dated-witness) without carry.

- Choose the first eligible measured family encountered. Include measured completeness, an empty complete map or evidenced zero. Stop even if the required member is missing. When none qualifies use the first eligible date visited to show its limitation and retain the other reasons.
- Check every uncertain eligibility that could precede this choice. If membership there could admit a measured family before the chosen one, or supply the only measurement, mark the choice unresolved. Keep any provisional observation outside the subtotal. If only the date for reporting a failure could move, mark that limitation's date unsettled too. A defect capable of changing the choice blocks it. A known absence of measurement cannot displace an established measurement.
- Supply one selected scope per established ID with its actual date and support. An unestablished population keeps the denominator unknown even if several choices are secure. An explicit fixed set can remove the discovery uncertainty for a different question. Do not equate selected dates across IDs.

**Check.** The first eligible measured tree on day two has 100 files and no bytes. Day three has 110 files and 220 bytes. For first, return 100 and no byte amount. An unresolved roster on day three cannot move that choice. Move that uncertainty to day one with a measured tree of 90. Now 100 is provisional. Ignoring the earlier possibility inflates confidence. Suppressing every choice on any gap loses established values.

## 3. Establish applicable verification

**3.1.** `H-READ-VERIFICATION` **FIXED.** Realize [W-READ-WATERMARK](../../02-What/06-Reader-results/02-State-selection-and-freshness.md#4-freshness-of-git-events) and [W-VERIFICATION-DISCLOSURE](../../02-What/06-Reader-results/02-State-selection-and-freshness.md#4-freshness-of-git-events) for dated commits and flow. Reject history_after elsewhere and reject an unzoned instant. Before combining channels apply [H-HISTORY-FILTER](../04-Evidence-reconciliation/10-Membership-verification-and-freshness.md#3-decide-eligibility) independently to each ID, date and channel in [H-READ-ROOT](01-Offline-inputs-and-information-cutoffs.md#1-establish-the-reading). Require its complete membership support or the applicable empty proof. For file work require the corresponding population and flow evidence. An admitted historical amount lacking a basis has no qualifying verification. Keep the requested threshold, actual acquisition, basis, best admissible check or its absence and reason for withholding. Show that verification even with no threshold.

**Check.** A 1 December event checked on 4 December at 10:00 UTC passes at equality, including a supported zero. At 10:00:01 that same proof fails. The later file acquisition alone cannot rescue the flow. A check in January can change an answer in a later edition without changing what was available in December. Reading only December files would miss that renewal.
