# State queries, carry and verification thresholds

A tree can have a confirmed file count and no measured byte total. Selecting the first available value for each field can silently combine two trees. A second ambiguity arises when an earlier stored tree was confirmed again yesterday.

The candidate inherits the state policies and event threshold. The selection, limits and result attribution below are FIXED for the candidate.

1. Choose one supported state source.
2. Select a whole family on one date.
3. Identify the first or last observation in an interval.
4. Distinguish event verification from state freshness.

## 1. Supported timelines

**1.1.** `W-QUERY-SOURCE` **Inherited.** The default snapshot_source is observed. Reconstructed is an explicit choice for the Git stock_tree and stock_reachable families. Use the same source throughout a state selection. Select the [family vector](../04-Evidence-preservation/04-State-vectors-and-dated-confirmations.md#1-one-timeline-per-subject) before filtering its members. Provider counters, reported push, provider languages, earlier reachability, current Git reachability and tree evidence have separate family selections. A profile can expose both Git sources with distinct qualifications. Never fill gaps across them.

**Check.** At the end of one date the observed state can have 12 files and the first-parent reconstruction 10. Either is usable under its own question. Reporting 22 files or reporting 10 as the observed head is invalid.

**1.2.** `W-QUERY-SOURCE-ERROR` **Proposed.** Refuse an unsupported source or mode, including reconstructed stars, reconstructed provider languages and a nondefault snapshot policy on event or audience metrics. Require exactly one explicit ID and one reporting date for the push instant, with no numerical reducer. Permit a carried instant only under the explicit last-known policy. Keep it as an instant with its source and qualification. A valid query for a supported source with no evidence remains a missing measurement.

**Check.** A request for reconstructed stars is unsupported even on a day when observed stars exist. Returning a missing observation would suggest Git could supply it tomorrow. A current provider response cannot validate historical stars.

## 2. One date

**2.1.** `W-CONFIRMED-READ` **Inherited.** The default snapshot policy, `partition`, requires the selected date's own evidence. Accept a direct block, valid applicable individual or cohort confirmation or an applicable [reconstructed interval](../04-Evidence-preservation/05-Reconstruction-ranges-and-tree-evidence.md#1-inclusive-coverage). Preserve the vector's completeness, recorded limitations and source. An unchanged value with a new confirmation counts on the confirmed date. An unconfirmed earlier block alone gives no current amount.

**Check.** A 30 December vector confirmed on 31 December supports that date even without a new body. With the same body and no confirmation on 1 January the default query gives no 1 January value. A complete confirmation can still confirm a partial byte measurement.

**2.2.** `W-LAST-KNOWN-READ` **Inherited.** For a single date, `as_of` allows use of the last measured state when the current family is absent or wholly unmeasured. Use a valid confirmation where available. Preserve partial measurement on the current vector in preference to any earlier vector. Do not mix fields, even if an earlier state can answer the missing field. Mark carry and preserve evidence of the intervening failure where established.

**Check.** Yesterday the counter family has 7 stars and 5 forks. Today it has a measured zero stars and no measured forks. Report zero stars and no known current forks. A wholly failed acquisition instead permits a last-known 5, with the older support visible.

**2.3.** `W-STATE-ORIGIN` **Proposed.** Apply [the last measured date rule](../04-Evidence-preservation/04-State-vectors-and-dated-confirmations.md#4-a-gap-after-confirmation) before testing the requested field. Preserve requested date, selected reporting date, body date, effective evidence date, clock and its precision, source, applicable check and actual carry. In the Python scope use `state_day` for the dated body supporting the selected family, `provenance` for observed or reconstructed origin and `state_carried` for actual last-known selection. An older body confirmed on the selected date alone does not imply carry. Leave absent origins unasserted. Never bridge defective confirmation evidence as an ordinary gap. A carried complete reading has last_known status. A carried partial stays partial with carry true. A carried family lacking the requested amount cannot supply a value. Show an unresolved absence without inventing a date.

**Check.** A 30 December body confirmed on 31 December supports the same last-known measurement on 1 and 2 January. In all three readings from 31 December to 2 January, `state_day` is 30 December. Carry is false on the confirmation date and true for the two last-known selections. Neither read can regress to a 30 December acquisition solely because the second gap is longer. Showing only the original body would simplify attribution but lose the date through which the state was confirmed.

## 3. One selection per repository

**3.1.** `W-INTERVAL-STOCK` **Inherited.** For multiple dates require `first_per_repository` or `latest_per_repository` for one numerical stock per ID. Consider only confirmed states from eligible dates in the interval. Use the selected source and family independently for each ID. Show which dates were chosen. Do not substitute carry, sum a repository's repeated stock or imply one common observation date without evidence.

**Check.** In an interval of three days, one ID first has a confirmed tree on day 1 and another on day 3. The first selection can include both trees with those dates. A common day 1 portfolio cannot use the day 3 observation.

**3.2.** `W-INTERVAL-CHOICE` **Proposed.** Include an ID once if it enters the [selected population](01-Repository-profiles-and-selection.md#2-expected-subjects) on any requested date. Choose the earliest or latest of its eligible dates with a measured family, including a complete measured scope, empty map or evidenced zero. Use reporting date order even if acquisition times differ. If none qualifies, show the limitation at the corresponding extreme eligible date and retain the other reasons. Discard no owed ID because its selected field is missing. A defective date that could alter the choice blocks that choice.

For an unverified dated roster, preserve the unknown denominator. Treat any ID whose extreme could change on an unresolved date as having an unresolved choice. Expose a provisional observation separately, outside the selected subtotal. The fixed explicit population avoids this roster dependency.

**Check.** The first tree reports 100 files but lacks bytes. The next reports 110 files and 220 bytes. For first state, retain 100 files and no byte amount. A first-available-field policy could give both numbers but the 220 cannot be divided by 100 as a mean for either state. If only later eligibility is uncertain it cannot displace an already established earliest selection.

## 4. Freshness of Git events

**4.1.** `W-READ-WATERMARK` **Inherited.** Apply `history_after` only to canonical dated commits and file flow. Require a timezone-aware instant. Use the [inclusive channel threshold](../04-Evidence-preservation/06-Git-census-replacement-and-verification.md#4-verification-threshold), including an eligible check in a later partition. Require the complete census or applicable empty proof even without a threshold. Preserve any stricter flow basis requirement. A historical flow lacking a basis can contribute under the ordinary historical exception but cannot pass a verification threshold. A confirmed zero failing the threshold contributes no qualifying amount.

**Check.** A 1 December event verified at 10:00 UTC on 4 December qualifies at exactly that threshold. It fails at 10:00:01 absent another check. It belongs to 1 December in both requests. Asking for stock reachable_commits with this threshold is invalid.

**4.2.** `W-VERIFICATION-DISCLOSURE` **Proposed.** State the requested instant, the best supported applicable check or direct acquisition, the comparison basis and the reason a scope fails. Include qualifying evidence in the bound edition even if the request has no threshold. Show absence of verification explicitly. Passing the test cannot admit unmeasured amounts, change event dates or establish prior availability.

**Check.** Reconciliation today can verify an older census while replay remains pending. The count can pass today's threshold and the added lines still lack a subtotal. Using only direct clocks costs less but would discard verified renewals. It answers a separate question about original acquisition.
