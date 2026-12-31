# When three numbers still leave a gap

Three repositories report 0, 9 and 4 inserted lines for a day. All three supplied numbers. The first covered only one of two eligible file endpoints. Even if the other two observations are complete, 13 is a subtotal. Changing the first result to a measured zero over **both** endpoints makes the same 13 exact for this population.

The distinction applies throughout the Observatory's 31 December 2026 edition. First identify what ought to contribute. Then determine what each contribution establishes.

1. Locate a measurement in one edition.
2. Keep the two coverage counts separate.
3. Derive a zero or withhold it.
4. Test compatibility before combining evidence.

## 1. What identifies a measurement?

**1.1.** Bind the archive revision, reporting day in UTC, stable repository ID and metric. Include the channel, item and joint file coordinates wherever the [field register](02-Metrics-and-controls.md) requires them. For state choose observed or reconstructed evidence and one family acquisition before selecting any part. Retain the reporting day alongside the date of the stored vector. Interpret a group proof using its own membership. A label, retrieval date or position in a file cannot identify the observation.

**1.2.** An observation records an amount or a limitation. A control describes the work covered. For a common count of ten measured files and 500 measured text lines the contribution is 500 lines. Adding ten would mix files with lines. A clock dates acquisition, a later check may establish continued validity and a reason can explain missing support. None increases the amount.

**1.3.** For events, ask which repository, day and channel combinations were expected. Counting both commit channels for two IDs over three days can yield twelve expected observations. For a stock chosen once per ID it can yield only two. Apply membership, allowed selection, applicability and the required standard of proof before computing coverage. Without a verified [daily roster](../01-Observation/01-Owner-discovery-and-membership.md) the default portfolio size can be unknown. An explicit set of IDs makes a different, bounded question possible.

## 2. Two denominators

**2.1.** For each observation keep the status, any amount, measured count and expected count together. A count is meaningful in the control's own unit. Where both counts exist, the measured count cannot exceed the expected count and they agree under complete coverage. A blank denominator remains unknown. Some controls carry only status.

| Recorded status | Meaning for this population | Possible contribution |
| --- | --- | --- |
| `complete` | All that the defined observation covers is established. | The supported amount, including zero, or a confirmed list, possibly empty. |
| `partial` | Some part remains unresolved. | A known subtotal, including zero, or no number. |
| `unavailable` | An applicable observation was attempted without obtaining it. | No amount. Keep the scope in the denominator. |
| `not_observed` | Work or verification is missing, for example deferred replay. | No amount. Keep the scope in the denominator. |
| `not_applicable` | Outside the defined population. | No amount. Remove this scope from the applicable count. |

**2.2.** For inserted lines the inner population comprises eligible destination endpoints, counted once per participating change. With two expected endpoints, measuring none gives 0/2 with no subtotal. Measuring one with zero inserted lines gives 1/2 with subtotal 0. Measuring one with nine gives 1/2 with subtotal 9. Both 1/2 cases can supply numbers. Neither determines the proportion of lines measured. A single missing endpoint could carry most of them.

**2.3.** The outer count `measured_scopes` includes every applicable scope with a value, including partial and carried values. `expected_scopes` counts all applicable scopes if the population is known. A result can have a subtotal and an unknown denominator. Dropping failed observations before counting makes the apparent coverage of that selected sample useless for diagnosing the whole. Report a percentage only with a known positive denominator and the unit of both counts.

**2.4.** For a permitted numerical sum, add each supplied value once. A known, fully covered population gives `exact`. Otherwise use `subtotal` if any values exist. The subtotal has status `last_known` only for a known population in which every applicable scope supplies a carried, originally complete value. A carried partial value stays partial, even as the only contribution. A mixture of carried and fresh contributions is partial. An unchanged value from an earlier date alone cannot confirm today's state. For a selected instant keep its type even when carried.

**2.5.** With no supplied numbers, consult the individual scopes. All inapplicable gives no amount and 0/0 applicable coverage. Otherwise a single shared unresolved status survives. Mixed unresolved states can appear as `not_observed` at the outer level. A known selection with no members at all can have additive sum zero and 0/0. Neither 0/0 admits a coverage percentage. An unverified empty discovery supplies no such zero.

## 3. What can prove zero?

**3.1.** A direct measured zero survives at its own grain. An omitted number requires evidence that the measured population exhausts the question and that this encoding represents zero by omission. Test three conditions separately. Is the requested quantity applicable? Is the population established at that grain? Can anything other than zero have been legitimately omitted?

| Evidence | Inference | Change that defeats it |
| --- | --- | --- |
| Complete daily views control, both amounts omitted | Zero visits and zero unique viewers for this ID and day. | One amount present alone is invalid. An explicit missing bucket has no pair. |
| Complete zero-item provider language map | Zero reported bytes for a named language in the map's scope. | A partial response cannot establish the complement. It may still supply a particular value. |
| Complete returned top list with zero items | A successful empty list. | Even a complete top ten leaves an absent item's traffic unknown. |
| Complete material vector without a matching assigned category | Zero assigned to that valid filter. | An unresolved true role can prevent the corresponding inference about purpose. |
| Verified empty history range with no intervening direct census | Zero commits. | File occurrences need their own flow evidence. A superseding direct census can leave flow unknown. |

**3.2.** Zero is also a possible symptom of a wrong question. An exact label filter for `python` can miss every file assigned to `Python`. An explicit single-ID request for a push instant can pass the initial type check and then lose its only ID to a sector filter. The December reader can return integer zero for that empty selection. There is no selected timestamp. Check the surviving subject, vocabulary and result type before interpreting the number.

**3.3.** Consider three operations within one joint category. One type change and two unknown operations explain the total. If only the total three survives with a complete operations control, the December reader can return seven exact component zeros. They cannot explain three. This is a constructed, accepted input shape. The examined archive stored components and had no explicit occurrence total. A complete split including unknown makes one control sufficient. If the total comes from an independent source, it can remain usable with separately unresolved components. Never allocate the three without that additional evidence.

## 4. Which answer is better supported?

**4.1.** There is no universal ordering by size, recency or status. A complete repository file total of 100 with only 60 classified files answers the overall count. An exact joint exception for a category containing 15 of those 60 can answer that specific category. Its parent remains partial. Adding 100 to 60 double-counts detail. The other 40 cannot be assigned proportionally from these facts. Under the December rules an independent scalar needs its own status. To coexist with numeric detail it must be complete, at least the subtotal, and the common vector must be incomplete.

**4.2.** A later 1/4 sample and an earlier 3/4 sample need not measure nested sets. Even a larger known amount could be less informative about a particular file type. To compare the same items requires either proof of equal membership or a defined common subset. To combine different items requires compatible units, a known relationship between their populations and a valid operation. A subtotal of nonnegative contributions bounds their total below. A balance of partial additions and removals need not bound the net change in either direction.

**4.3.** A complete result answers only the stated question. A recorded zero in a newly published edition need not have appeared in a previous chart. A producer's successful exit, a branch update and a successful display supply different evidence. None establishes how many people worked, how many model calls occurred or what was billed. Those claims require additional observations even when every archive control is complete.
