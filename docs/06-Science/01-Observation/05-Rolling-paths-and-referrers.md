# What an empty or changing popularity list can tell us

An empty list can be a complete observation. An absent item in that list still has no measured view count. This distinction matters whenever a dashboard tries to explain where traffic came from or which pages received it.

The Observatory's 31 December 2026 edition records two independently acquired selections. The archive comparison below covers 3,263 matched repository-dates through 30 December. Both the ranking limit and uncertainty about the source interval restrict what can be reconstructed.

1. Choose the list, item and rank.
2. Distinguish five ways to get an empty result.
3. Test whether window changes reveal daily views.
4. Separate the conditions for new detail from old evidence.

## 1. Origin and destination are different observations

**1.1.** A popular path describes a destination. A referrer describes an origin. Select one repository ID, reporting day and family. Each control covers a whole returned selection of at most ten distinct labels. An item adds its label to the key. Its view count and provider-distinct count belong together, with the same nonnegative integer and ordering limits as a [daily pair](04-Daily-traffic-and-late-views.md). The window and the unit of selection differ.

| Family | Whole-list control | Item quantities | Position |
| --- | --- | --- | --- |
| Destinations | `coverage.traffic_paths` | `path_views`, `path_unique_views` | `path_rank` |
| Origins | `coverage.traffic_referrers` | `referrer_views`, `referrer_unique_views` | `referrer_rank` |

**1.2.** Check the admitted size against distinct labels under a complete control. Repeated labels, an eleventh item, invalid counts and out-of-scope paths fail the normal input test. The current writer records the one-based source position. Older evidence may lack positions. Recorded ranks must be distinct and in the allowed range. A reader orders known positions first, then unranked items by label. The order used for display cannot restore a lost source position. Tied counts are an immediate counterexample to reconstructing rank from magnitude.

**1.3.** Two origins with five views each and two destinations with five views each fit several joint accounts. All five from the first origin could reach the first destination or all could reach the second. Even perfect agreement of the two totals would leave that assignment unknown. Here the lists can additionally have different effective windows and missing tails. A joint referral claim needs linked evidence.

## 2. Why an empty sequence needs a status

**2.1.** The following cases can return the same empty item sequence. Read the control for the selected family before deciding what the absence means.

| Status | Defensible reading with no items | Unwarranted inference |
| --- | --- | --- |
| `complete` | The admitted selection is empty. | Every destination received zero views. |
| `partial` | There are no retained items to show, but full observation is unproved. | The provider returned an empty selection. |
| `unavailable` | An applicable observation could not be obtained. | No visitors arrived. |
| `not_observed` | This selection lacks an observation. | A request failed or succeeded. |
| `not_applicable` | The list lies outside the admitted scope. | The repository has no aggregate audience. |

**2.2.** A complete list establishes the returned selection, including its size. Its top items do not exhaust the population of possible labels. A name missing from a complete list has neither an exact amount nor a known subtotal. A retained item with measured zero in a partial list can instead have subtotal zero. A query for ranks can have no values even for a nonempty complete unranked selection. A [complete provider language map](02-Provider-state-and-description.md#4-a-language-map-has-a-specific-kind-of-completeness) has a different rule for an absent language.

**2.3.** In the 2026 archive, older handling could treat several false-like response shapes as an empty sequence. A successful status and no surviving items cannot disambiguate them. The 475 zero-item partial path groups and 492 zero-item partial referral groups retain that limitation. More recent source-clock evidence includes 246 complete empty groups for each family. Treating every empty sequence as complete would upgrade the older uncertainty. Dropping every empty sequence would discard the newer observations.

**2.4.** Among the 3,263 matched ID-dates there were 740 complete pairs of lists, 475 partial pairs, 2,031 pairs outside scope and 17 complete path lists beside partial referral lists. These counts sum to 3,263. In 205 cases the recorded clocks differed. A request failure can affect one family. A lost identity check can affect subsequent requests as well. Neither status nor timestamp can be copied safely between families.

## 3. Adjacent windows do not reveal arrivals

**3.1.** A list is associated with a reporting day and has a separate acquisition clock. The nominal recent interval is 14 days. The two exact window endpoints remain unknown in the examined archive. Without those endpoints even a perfect subtraction of two displayed totals can use the wrong exposure. Summing overlapping windows counts some activity more than once.

**3.2.** Suppose instead that the endpoint dates are known, the interval rolls forward by one day, the item remains visible and the source never revises an event. A count increasing from 20 to 22 means entering views minus expiring views equal 2. Two entering and none expiring fit. Nine entering and seven expiring fit equally well. A daily count becomes identifiable only with further evidence such as the outgoing count, or separate daily buckets. If the item drops below the selection limit, even the difference of the two item counts may be unknown.

**3.3.** At least one label recurred in 487 of 488 adjacent nonempty path comparisons and all 471 corresponding referral comparisons for the same ID. This is strong evidence of recurring labels in the selected sample. It cannot identify recurring visits or returning people. Use the original snapshots for questions about observed prominence. Use independently measured daily events for a daily series.

## 4. A public observation has a time boundary

**4.1.** Newly acquired navigation detail requires verified public visibility and a matching repository identity. Private or internal visibility suppresses the items. Unresolved visibility cannot justify release. A path must belong to the qualified public repository, including after decoding. The title is omitted. Labels and counts have separate validation. A valid-looking string cannot prove authorization.

**4.2.** Identity is checked again after retrieval. A newly restricted result suppresses the detail. A path incompatible with the retained name for that date cannot be attached to it. Public observations on both sides of the request still leave the intervening instants unobserved. There was no descriptive visibility transition in the examined change records to test this empirically.

**4.3.** A completed public list can remain readable after a subsequent restriction. Normal acquisition skips a complete family. The archive reader can select retained evidence without a live permission check. This explains how an earlier observation can survive. It grants no fresh right to redistribute it. A new display requires applicable [disclosure authority](../04-Recovery-and-disclosure/05-Visibility-retention-and-disclosure.md). Permission to acquire aggregate counts for a restricted repository establishes no permission to expose its navigation.
