# Why a December correction can change a January file

On 31 December a repository reports 256 language bytes. On 1 January a new acquisition confirms the same value. The archive can store the vector once and record the second confirmation separately. If the December value is corrected to 1,024, following the original reference would now report 1,024 for January too. The January observation is still 256. The correction has to preserve it.

This example isolates the effect of replacing already authorized evidence. Eligibility to change a fact depends on its source and publication rules.

1. Separate a stored vector from confirmation and carry.
2. Follow a correction through a shared confirmation.
3. Read a range from its end and preserve both sides.
4. Compare the quality of replacement evidence.

## 1. Three dates behind a number

**1.1.** A state block is an anchor for one ID, family and source. Its path gives the date of the stored vector. A reporting date can use that block directly, confirm unchanged content at a new acquisition time, or leave the vector as last known. A confirmed-only question accepts the first two. A last-known policy can also use the third, visibly qualified. Observed acquisition and reconstructed state have independent timelines.

**1.2.** An unchanged vector requires equality of the ordered facts, including ID, metric, joint coordinates, item, amount, status, expected population and presence of clock fields. Compare the content before replacing its clock. A new measurement of 100 files can be a new vector if the breakdown or status changed. Conversely the same vector with one new consistent clock needs only a confirmation when no same-date block already exists. The confirmation can be complete even when the underlying measurement remains partial.

**1.3.** For a confirmed date find the direct block, the explicit or expanded confirmation, or the applicable reconstructed range. A confirmation looks back to the latest block of that family and source on or before that date. Require a consistent underlying clock and basis. Replacing the present clock fields with the confirmation clock preserves blank fields. A same-date confirmation and direct block must agree on acquisition. Missing required anchors invalidate the claim.

**1.4.** In the December reader, last-known selection can bypass an absent or entirely failed family. A family with a recorded amount or complete evidence can take precedence even when the particular requested field is missing. Taking an older field to fill that gap would construct a mixed acquisition. There is also a clock limitation. Suppose an observed language vector has 8 bytes. The table gives UTC acquisition times for a single ID.

| Reporting date | Evidence on this date | Anchor | Returned observation clock | Answer |
| --- | --- | --- | --- | --- |
| 30 Dec | Direct | 30 Dec | 31 Dec 02:05 | Exact 8 |
| 31 Dec | Unchanged confirmation | 30 Dec | 1 Jan 02:05 | Exact 8 |
| 1 Jan | None | 30 Dec | 1 Jan 02:05 | Last known 8 |
| 2 Jan | None | 30 Dec | 31 Dec 02:05 | Last known 8 |

**1.5.** The first gap looks back to the immediately preceding confirmation. On the second gap the lookup can jump from an unconfirmed date to the block and miss the intervening confirmation. The returned clock recedes. In 30 such gaps following 30 November 2026 the measured push instant stayed fixed and the second returned acquisition was earlier in all 30 cases. To estimate age since last confirmation, resolve the latest valid confirmation independently of the block. The archive supports a different question about age since the stored vector was acquired.

## 2. A correction at a year boundary

**2.1.** Suppose 1 January has complete discovery of IDs 1, 2, 3 and 4. For one observed family the first two have 256 bytes each from 31 December, confirmed unchanged on 1 January at 01:00 and 02:00 UTC on 2 January. ID 3 has its own new block of 512 acquired at 03:00. ID 4 has no qualifying observation. Independent storage can keep both individual confirmation instants. The compact alternative records that everyone in the shared group was checked at or after 01:00. The exact 02:00 for ID 2 cannot be recovered from it.

**2.2.** The December writer groups unchanged confirmations matching their discovery labels and lacking a same-date family block. It needs complete, count-consistent discovery, a common family and time basis, at least two confirmations and a shorter representation. It considers the largest qualifying group for the family, retaining the first qualifying basis in sorted order on a size tie. The group stores the earliest acquisition and numerically sorted exclusions, here `3,4`. Expansion takes the set difference. Unknown, unsorted or duplicate exclusions, an empty result, another group for that family or an overlapping individual confirmation invalidate the interpretation.

**2.3.** After expansion ID 1 and ID 2 each have 256 at the recorded common bound. ID 3 still has 512. ID 4 is unconfirmed. Exclusion from this shared confirmation does not mean exclusion from the portfolio. Correct only ID 2's December amount to 1,024. To preserve the confirmed answer for 1 January, materialize ID 2's former 256 at 01:00 in its January state file. The January calendar can remain byte-identical. An individual freshness threshold of 01:30 cannot be certified for ID 2 from the group. Individual storage would be preferable if that threshold governs use.

**2.4.** In general find the first later confirmation that would resolve to changed content. If another block of the same family and source already intervenes through that date, it protects the confirmation. Otherwise reinstate the former vector there at its recorded clock. Later confirmations can then follow that anchor. Check neighboring dates, unchanged IDs, other families, stored controls and repeat behavior. A gap without confirmation has no independent value to protect. Its carried answer may legitimately change.

**2.5.** In a four-day test from 30 December through 2 January each date had no acquisition, one byte or two bytes for one language. Replace any one date with three bytes at the same designated acquisition clock. In each of two lookup modes, 84 of 324 cases needed two changed state files, including 16 of 108 insertions at gaps. All confirmed answers on the other dates survived. Repeating the same edit changed no bytes. This tests single edits in sequence. It cannot establish atomic visibility across two files or arbitrate competing submissions.

## 3. Intervals can reach backwards

**3.1.** A reconstruction record covers inclusive UTC dates and lives at the **end**. For 1 January a range ending later can supply evidence even with no calendar file on 1 January. Search by repository and item for starts on or before the requested date and ends on or after it. An earlier state anchor can still be necessary. A history refresh has a separate role. It can renew verification for eligible evidence without measuring a new quantity.

| Range item | What it can support | Limit |
| --- | --- | --- |
| `history` | Empty commit census | File activity needs separate support. |
| `flow` | Empty commit census and empty file flow | Direct census evidence takes precedence. |
| `stock_reachable` | Reconstructed reachability on those dates | Resolve the applicable reachability block. |
| `stock_tree` | Reconstructed tree measurements | Resolve the tree block, proof and any text limitation. |

**3.2.** Without a direct census, empty flow can supply both event answers. A history-only range is sufficient for the commit answer alone. With a direct census the reader stops using the empty-range shortcut, even when no file control accompanies that census. Consider empty flow on days 1–3 and 2–4, history only on day 5 and a direct ordinary commit on day 2 with no measured operations. The two rows below use explicit membership and no later verification threshold.

| Ordinary measure | Day 1 | Day 2 | Day 3 | Day 4 | Day 5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Commits | 0 | 1 | 0 | 0 | 0 |
| Operations | 0 | Unknown | 0 | 0 | Unknown |

**3.3.** For overlapping records of the same item, lookup selects the latest reconstruction instant. Equal clocks with conflicting proofs can make the helper depend on the input order. That supplies no scientific reason to choose either proof. Reconcile the conflict before relying on it. No within-ID, within-item overlap appeared in the examined archive. For a state block on an earlier day, an individual confirmation supplies its own clock. In its absence a later range clock can update the earlier block's evidence clock. A direct block keeps its own time.

**3.4.** Across 1,546 dates without calendar files the archive supplies 3,547 ID-date combinations with matching empty flow, reconstructed tree and reachability coverage. Explicit queries found exact zero commits and positive reconstructed file counts in all of them. Observed files and daily views remained unobserved, and none of those dates established a discovery-based commit total. Missing calendar files are compatible with useful, narrowly supported answers.

**3.5.** A replacement on 29 February inside a 27 February–2 March stock range leaves 27–28 February and 1–2 March under their old evidence. A withdrawal leaves a hole on the 29th. Preserve each old fragment's clock, limitations and proof, and restore an anchor at the first unaffected covered date if the edited vector would propagate. Checking only the previously occupied file paths misses shorter prefixes, later anchors and newly covered gaps.

**3.6.** The reverse mistake is to trust every range that touches an authorized date. For a scope limited to 2 March, a history range starting on 1 March instead of 2 March can still give zero on the 2nd and pass checks restricted to that day. It changes the 1st from unknown to zero. This constructed verification case does not demonstrate that the ordinary producer issued such a range. Compare the effective domains and values on both sides of each changed boundary.

## 4. Does the new evidence supersede the old?

**4.1.** Distinguish membership, measurement method, content, status and time. A proved change of tree within the same comparison namespace can invalidate stronger-looking older measurements. In the December tree proof the first 16 characters identify the namespace and the remaining 48 distinguish the tree within it. A changed namespace alone cannot establish changed content. A reachability count has a separate update.

**4.2.** For a retained tree the December comparison can protect against a weaker status, a smaller comparable partial count or a smaller known coverage fraction. In that guard complete and inapplicable rank equally, above partial, unavailable and unobserved. That ranking is specific to replacement. It cannot justify treating inapplicable as a measured value. From 2/3 covered files to 1/3 on the same tree is a decline. A new 1 with missing denominator can escape the count comparison when tree identity is unresolved. A deliberate remeasurement can also admit an intrinsic encoding limit.

**4.3.** For file changes on a matched membership basis a partial inserted-text result of 3/4 with six known lines can be replaced locally by 1/4 with two. Both have the same status. This outcome was reproduced in isolation. Neither covered set can be inferred from its count. Preferring the larger subtotal would also fail if the sources measure different populations. A defensible improvement claim requires comparable input and method plus evidence about the covered units.

**4.4.** Apply the source's own replacement rule. A newly eligible [older views bucket](../01-Observation/04-Daily-traffic-and-late-views.md) can close an omission without reopening confirmed zeros. [Changed graph membership](../02-Git-measurement/02-History-replacement-and-verification.md) can withdraw a formerly usable flow. A new reading group can change the displayed subtotal with no evidence edit. Compare both interpretations against one identified edition each. Equal monthly totals alone cannot exclude a moved date, a lost control or a changed source.
