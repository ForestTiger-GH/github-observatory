# Daily Traffic and earlier views eligibility

A valid daily answer may support one earlier views correction even when the target bucket itself is omitted. Eligibility depends on the actual receipt and the admitted target.

Candidate design · GHO / A01 · L100 · [L100 dependencies](05-Dependencies-for-L80-to-L110.md#3-l100) at this Git edition.

1. Apply the decision and its distinguishing checks.
2. Handle the exchanges and their limits.
3. Test the invariant and the alternative.

## 1. LLD-GHO-A01-000100 Daily Traffic and earlier views eligibility

**1.1.** `#R01` **FIXED.** For each released ID and D expand existing controls separately for views and full clones. Skip a complete pair, including a confirmed zero. A known creation day after D skips both. Earlier holes alone never trigger requests. For each due family require its own authorized daily response with matching identity interval and receipt. Preserve failures, deferred work and unrequested work separately.

Index every array entry by UTC date before selecting quantities. Preserve all occurrences and fractional precision. A missing or ambiguous timestamp defeats the array. For each selected day no entries means a verified omission, multiple entries mean defective evidence, and one entry requires exact UTC midnight and nonnegative integer count and uniques with uniques at most count. Reject Booleans. A defect isolated to one known date need not affect another. Test actual admission of the pair or direct target omission on the bound base.

Only for qualifying views, let a be the UTC receipt date with a later than D. Visit each earlier date from the latest of D minus 13 days, a minus 14 days and known creation day through D minus one inclusive. Require a strictly older direct omitted-bucket control, no earlier pair and exactly one valid returned pair on that date. Keep its old label. Propose the two values and complete control at the new common receipt. Compare the entire relevant response, including dates, and its bindings for replay. A tied clock alone proves nothing. Withhold affected proposals when comparison proof expires.

`#V01` **Check.** With D on 14 January and receipt on the 15th at 23:59:59 UTC, a valid target omission can anchor 4/3 for an older direct gap on the 1st. Leave an absent bucket on the 2nd and clones 7/2 untouched. At midnight on the 16th the 1st is too old. Replacing the earlier gap by a confirmed 0/0 blocks the fill at either time.

## 2. Exchanges and failure

**2.1.** `#P01` **Target.** Take controls, creation evidence and grant by family. Return the pair, direct omission or supported limitation with a scoped comparison handle. A failed close supplies no omission. No control is manufactured by a creation skip.

**2.2.** `#P02` **Earlier views.** Require that handle, actual target acceptance and exact earlier controls. Return only eligible proposals with neighbor proof. Reassess on a new base, with no new send through this path. Preserve the protected comparison result within the authorized lifetime.

## 3. Invariant and alternative

**3.1.** `#I01` The observer enforces a single response and stable ID across the target and its fills. Rejection of the anchor excludes its new dependent effects. Each observation remains provisional until independent comparison and publication.

**3.2.** Checking only the start date would save a clock comparison but admits the 1st after midnight. A separate rolling survey might fill more holes. It would require explicit new acquisition and correction authority, including independent treatment of confirmed zeros.
