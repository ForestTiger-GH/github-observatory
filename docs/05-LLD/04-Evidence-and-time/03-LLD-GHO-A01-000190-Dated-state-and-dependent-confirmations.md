# Dated state and dependent confirmations

Correcting an old body can silently alter a later confirmation. Resolve the old timeline before changing its anchors.

Candidate design · GHO / A01 · L190 · [L190 dependencies](05-Dependencies-for-L170-to-L200.md#3-l190) at this Git edition.

1. Apply the decision and its distinguishing checks.
2. Handle the exchanges and their limits.
3. Test the invariant and the alternative.

## 1. LLD-GHO-A01-000190 Dated state and dependent confirmations

**1.1.** `#R01` **FIXED.** For one ID, source and family sort explicit blocks across years. Compare absolute vectors by all logical keys, status, presence, amounts, units, exceptions, support and occupied clock positions under a compatible interpretation. Compare actual clock values separately. Resolve a dated confirmation against the latest explicit block at or before its day. Require agreement with a same-day body. Otherwise project the authorized confirmation clock only into occupied positions. A missing anchor or contradictory confirmation blocks dependent selection until an independently sufficient body.

Expand a group from the complete same-day positive roster minus strictly increasing numeric member exclusions. Reject an empty inclusion or overlapping individual. Preserve the earliest included instant as a shared bound where applicable. When encoding new unchanged confirmations group only equal instants and bases with matching labels, no same-day body and at least two eligible members. Require an available slot, exact recovery and strictly fewer bytes for the whole calendar. In family order prefer larger groups then earlier time then lexical basis. Recheck all savings with other choices fixed. Remove the first failing group and repeat without reinstatement.

On correction freeze every dependent reading through the next independent body, including group and range effects. Apply just the authorized edits. Walk forward. At the first unaffected confirmation that would change, materialize its old vector there at its original effective time and precision. Preserve any shared witness. Continue from that body. Reopen the whole dependency set and reject any unexplained alteration. Never create a confirmation on a gap.

For an explicit single-date last-known selection move backward only across admissible missing or wholly failed families. Stop at a supported family even if partial and the requested member is missing. Report prior evidence at its own date, retaining failures, breaks and actual carry. A confirmed old body alone implies no carry.

`#V01` **Check.** An observed 4 on 31 December is confirmed on 2 January after a gap. Correct December to 5. The 1st remains a gap, with 5 only on an authorized earlier-evidence reading. The 2nd must still resolve to 4 at its own witness, now with a body there. A second identical edit must create no new confirmation. A group bound never becomes a personal exact receipt.

## 2. Exchanges and failure

**2.1.** `#P01` **Timeline.** Accept the exact source, family, subject, dates, selection mode and any authorized change. Return body and evidence dates, actual precision, limitations and dependents or the full proposed preservation set. A changed basis reopens the chain. No direct installation.

## 3. Invariant and alternative

**3.1.** `#I01` The resolver preserves confirmed content outside the authorized change even when its physical anchor moves. Recomputed last-known answers are tested independently of confirmed ones.

**3.2.** Overwriting the anchor alone saves a block but rewrites later evidence. Full daily bodies simplify reading only where every clock and group qualification survives. Prefer selective materialization while the independent expansion can prove preservation.
