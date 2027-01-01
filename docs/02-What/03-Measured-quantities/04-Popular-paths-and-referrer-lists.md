# Popular paths and referrers as separate observations

A complete empty list is evidence about the selection the provider returned. A missing label has no measured amount, even in a complete list. A daily view count can be known without either list.

This candidate inherits the December 2026 [list fields](01-Measurement-keys-and-reductions.md#5-audience) and disclosure boundary. Proposed acceptance and repeat conditions are FIXED for the candidate.

1. Choose a list, a response and a time window.
2. Establish that each item can be retained.
3. Distinguish an empty list, missing rank and partial observation.
4. Predict what a second request or a release can change.

## 1. List identity and time

**1.1.** `W-ROLLING-UNIT` **Inherited.** Treat popular paths as destinations and referrers as origins. Each is a separate whole selection for one repository ID and normal reporting day, with its own status, receipt, item count where established and source window where known. Keep both UTC endpoints only for an ascertained interval whose start precedes its end. Otherwise retain unknown bounds. A nominal fourteen-day period alone establishes neither endpoint.

**Check.** The same reporting day can have a complete path observation and an unavailable referrer observation. Assigning the first receipt to the second gives no evidence that the two windows coincide. A path counted at 20 and then 22 can gain two visits while losing none, or gain nine while losing seven, even assuming a single-day shift with no revisions. Neither daily amount follows from subtraction.

**1.2.** `W-LIST-PAIR` **Inherited.** Keep the view and provider-unique counts paired for each admitted item, with nonnegative integers and unique no greater than total. Use the same ID, date, label, family, window and acquisition. Never add list totals to one another, to daily counts or across overlapping windows as though these were disjoint events.

**Check.** Two origins and two destinations each showing five views can describe ten shared visits. Every visit from the first origin could have gone to the first destination or to the second. Equal totals alone cannot identify even one particular origin to destination assignment.

## 2. Exposure and item eligibility

**2.1.** `W-LIST-RIGHTS` **Inherited.** Apply [navigation authority](../01-Observatory-boundary/03-Release-authority-and-disclosure.md#1-access-changes-during-or-after-observation) at selection and closing verification. Suppress new detail for restricted or unverified results. Require a public repository-owned path compatible with the retained name for that date. Exclude titles, query strings, fragments and private navigation. Authorization for the corresponding daily aggregates cannot supply list permission.

**Check.** A repository selected under an old name can supply a qualified observation under a new name only after identity is resolved again. A new-name destination cannot be attached to a calendar record under an incompatible name. A later restricted classification prevents the new item even if the spelling passes every test.

**2.2.** `W-LIST-LABEL` **Proposed.** Keep a referrer as an exact label of one to 253 ASCII characters, starting with a letter or digit and continuing with letters, digits, spaces, dots or hyphens. Keep a path as the original absolute path of at most 2,048 Unicode code points. Require exactly one leading slash and the owner and repository as its first two complete segments, compared without ASCII case. A further segment or a trailing slash is permitted. Preserve case elsewhere. A path is data and must confer no navigation authority.

Require the same boundary in the literal path and after one strict UTF-8 percent decoding. Reject malformed escapes, control characters, backslashes, dot or double-dot segments, query or fragment delimiters, encoded separators and any remaining percent sign followed by two hexadecimal digits after decoding. Control characters comprise the C0 and C1 ranges and DEL. No interpreted target outside the repository is eligible. A valid spelling still needs the applicable disclosure grant.

**Check.** For the invented label `sample/demo`, `/sample/demo/page` is in scope. `/sample/demo2/page`, a path with an encoded parent segment and a referrer containing a slash all fail. Decoding or shortening labels until they fit would preserve more entries while introducing collisions or a false attribution. A different grammar needs documented source semantics and a fresh disclosure assessment.

**2.3.** `W-LIST-ADMISSION` **Proposed.** Require a successful whole array with at most ten distinct original labels and a valid pair for each. A new normal observation records the source's one-based order. Count distinct admitted labels and require agreement with the complete control. Reject that response as a whole on a duplicate, an unsafe item, a count error or an eleventh entry. Never advertise a filtered remainder as a successful source selection. A failed shared identity check also disqualifies other dependent acquisitions until independently re-established.

**Check.** Two labels with identical counts can occupy positions one and two. Reversing them changes the observed rank. Repeating the same label twice disqualifies the response, even with matching counts. An explicitly authorized partial export could present a narrower selection only with its own coverage and disclosure conditions. It would leave the original acquisition test unchanged.

## 3. What an item lookup can prove

**3.1.** `W-LIST-COVERAGE` **Inherited.** Preserve list status even when a reader receives no items. A complete list establishes the returned selection only. An absent item in any list yields no amount. A retained measured item in a partial list contributes only a known subtotal for that item. Keep the two list families separate from the [provider language map](02-Provider-state-and-language-coverage.md#4-a-complete-map-can-be-empty).

| Empty result | Supported meaning |
| --- | --- |
| complete | Successfully observed empty selection |
| partial | No retained items and incomplete evidence of the selection |
| unavailable | An applicable observation could not be obtained |
| not_observed | No measurement in the declared scope |
| not_applicable | The selection lies outside the applicable scope |

**Check.** An omitted path gives no numerical answer under any of the five statuses. A partial selection containing a measured path with zero views instead gives a subtotal of zero for that path. An empty complete language map can support a corresponding reported byte zero.

**3.2.** `W-LIST-POSITION` **Inherited.** A recorded position is a distinct integer from one through ten within that one list. Keep a missing historical position unknown. A complete selection can lack historical rank evidence. Neither the file order nor a presentation order supplies a missing rank.

**Check.** Preserve two unranked entries with their known counts. A request for their ranks produces no positions. If both entries instead assert rank two in the same list, withhold the inconsistent selection.

## 4. A repeat is a new exposure decision

**4.1.** `W-LIST-REPEAT` **Proposed.** Keep the first complete result for a target day, including an empty selection. A failed or restricted attempt cannot erase earlier evidence. For an unresolved target without recorded items, an independently verified complete acquisition may settle it. Preserve a partial result with recorded items if a different receipt would supplant those observations. No union of responses, filling individual items from adjacent dates or normal rewriting of earlier lists. Assess a new release of retained observations under the distinct [redistribution rule](../01-Observatory-boundary/03-Release-authority-and-disclosure.md#1-access-changes-during-or-after-observation).

**Check.** An old three-item selection and a fresh ten-item selection with one shared label cannot become a twelve-item observation. Taking the latest full response would show a fresher top ten while silently moving the window and displacing earlier evidence. It could be justified for an explicitly separate current ranking with its own date and access grant.
