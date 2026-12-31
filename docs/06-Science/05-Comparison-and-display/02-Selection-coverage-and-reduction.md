# Which observation answers the question?

An exact file count can coexist with an incomplete byte count for the very same selected states. Choosing a more convenient date for the missing field can produce two available figures that no longer describe one population.

The December 2026 reader first constrains the requested operation and selects evidence. Only then can coverage justify a number. The same distinctions apply when verifying a published result without running the reader.

1. Choose a valid measure and operation.
2. Select comparable states before examining the requested field.
3. Set a Git verification threshold.
4. Interpret classification and literal matches.
5. Check the returned type, amount and support.

## 1. Bind the operation before reducing

**1.1.** Choose a [statistical measure](../03-Evidence/02-Metrics-and-controls.md) and its unit. A coverage control or a compact storage marker cannot be requested as a scalar statistic. Select an ordered inclusive range of UTC dates. A shared read context can reuse validated partitions in its own root and interval while the archive is held fixed. This does not freeze separately loaded mappings.

| Requested quantity | Admissible reduction and grain |
| --- | --- |
| Membership | One presence per ID-day. A sum over dates counts ID-days. |
| Commits | Select one channel or combine the two disjoint channels. Keep the date and ID for each contribution. |
| Material change | Select one of `non_merge` and `merge_first_parent`. Add comparable operations or side amounts within that channel. |
| Distinct changed paths | Select one channel. Beyond one explicit ID-day use `path_days`. The same path on another day counts again. |
| Numeric stocks | Select at most one state per ID and family before summing comparable amounts. |
| Provider push time | One explicit ID, one date and no reduction. Preserve an instant. |
| Daily views and clones | Add totals over comparable nonoverlapping cells. A unique measure requires one explicit ID and date. |
| Rolling observations | Select one ID, one date and one item, or read the returned list. No aggregation of windows. |

**1.2.** An explicit set of IDs is deduplicated. A bare string cannot stand for a list of IDs. Channel-free measures reject a Git channel. Only supported axes take nonempty string filters. Material coordinates are file type, role and kind, with language, format group and role group available as projections. Provider language and rolling labels use their own item coordinate. A rolling rank does not become an amount when represented by an integer.

**1.3.** A list read presents available entries in recorded rank order, then by label where rank is absent or requires ordering. Missing ranks stay missing. A complete list may omit the requested item. The separate [top-list control](../01-Observation/05-Rolling-paths-and-referrers.md) determines the meaning of an empty result.

## 2. State source and selection

**2.1.** For a stock choose `observed` or `reconstructed` first. The default is observed. Reconstruction describes selected Git states. It cannot supply historical provider stars. Specify how the reporting day is selected within that source.

| Policy | Selection |
| --- | --- |
| `partition` | On a single date require confirmed evidence, including valid unchanged-state or reconstructed confirmation. |
| `as_of` | On a single date permit an earlier measured family if the present family is absent or wholly unmeasured. Keep the carry indication. |
| `first_per_repository` | For each ID choose the earliest reporting date in the selected interval with a measured confirmed family. |
| `latest_per_repository` | Choose the latest such date for each ID. |

**2.2.** A family is measured for this selection when it has a value, including recorded zero, or a complete row. A partially measured family can block fallback to an older complete vector. For an interval with no measured family, the reader keeps the corresponding extreme failure representative. An unconfirmed carried amount cannot be smuggled into an interval of confirmed states.

**2.3.** For the 39 IDs of December 30, select over November 1 through December 30, 2026. Preserve one selected reporting date per ID and distinguish it from the date of the stored state body. Counts of reporting dates below include failure representatives.

| Source and selection | Files | File bytes | Distinct reporting dates |
| --- | ---: | ---: | ---: |
| Observed first | 12,829 exact | 21,607,038 subtotal, 4 of 39 | 7 |
| Observed latest | 38,238 exact | 5,548,740,631 exact | 1 |
| Reconstructed first | 12,809 subtotal, 36 of 39 | 668,556,088 subtotal, 36 of 39 | 5 |
| Reconstructed latest | 26,739 subtotal, 36 of 39 | 1,650,345,276 subtotal, 36 of 39 | 2 |

The first observed row cannot yield average bytes per file across all 39. In the latest observed row one reporting date relies on ten distinct stored state dates. Unchanged-state confirmations explain how this is possible.

**2.4.** A common date controls calendar exposure. Independent first or latest selection maximizes usable subjects within an interval but can compare states from different dates. A separate extreme date for each field may suit explicitly asynchronous lookups. A joint claim such as mean size requires the numerator and denominator to refer to the same eligible files.

## 3. Freshness of a historical answer

**3.1.** Dated event counts (`commits`) and file-change flows require a complete dated census or a qualifying empty reconstruction range. File stocks and the head stock `reachable_commits` use their own state evidence under §2. For example, a failed history walk after head resolution can leave a directly measured tree usable without a commit count. The reader rejects a `history_after` condition on a stock. Direct evidence takes precedence over an inferred range. A flow range can support empty history. A history range alone cannot establish file changes. Inspect the channel membership proof and its connection to the amount. An earlier dated flow without a basis can be readable under its weaker historical conditions.

**3.2.** A `history_after` condition asks for verification **at or after** a timezone-aware instant. For eligible evidence use the applicable channel or census clock and any qualifying refresh ranges covering the event date. A later partition may hold the refresh. A flow with no comparable membership proof has no qualifying clock on that path. Where a scope fails the requested threshold its amount cannot contribute as verified.

**3.3.** A December 1 event verified on December 4 can pass a December 3 threshold. It remains a December 1 event. The answer cannot establish that the event was known on December 3. To reconstruct that information set, bind an archive revision that was available by then. A reporting cutoff on a later revision can include retrospective corrections.

## 4. How classification can change a zero

**4.1.** Distinguish a stored joint tuple, a read-time label and a provider language. A complete unfiltered scalar can lack the detail needed for a filter. A full tuple can have its own narrower control. Adding a group label implied by an already specified type or role should leave access to that control intact. The December reader removes a consistent redundant group constraint.

**4.2.** On December 30, the file-type language and format maps each covered 112 type keys. The [classification maps](../02-Git-measurement/05-Material-roles-and-aggregation.md#2-a-new-interpretation-or-a-new-measurement) return `unknown` for either missing key. Counting that bin once yields 43 language bins (41 named, `none` and `unknown`) and 18 format bins (17 named and `unknown`). Each partition reproduced 38,238 observed files, 5,548,740,631 observed bytes and 2,800 non-merge file operations. Only 16 language and 13 format bins had positive file counts. Conservation of a total does not verify each assignment.

**4.3.** The December reader compares labels literally. These selections use the same December 30 population.

| Filter | Observed file result |
| --- | ---: |
| Language `Python` | 7,784 |
| Language `python` | 0 |
| Role group `Data` | 3,759 |
| Role group `data` | 0 |
| Role `data` | 2,291 |
| Role `collected_data` | 1,468 |

Here 2,291 + 1,468 = 3,759. A separate provider language item `Python` yields 50,840,781 bytes. The two language measures have different units and classification methods. The lowercase results above describe literal matches. Check the vocabulary before interpreting an apparent absence. A controlled category allows spelling validation. An open source label may need exact literal lookup.

**4.4.** When `require_resolved` is requested, an unknown classification compatible with the selection can weaken the result if its amount is nonzero or unmeasured. The flag cannot recover the missing role. The Python file amount becomes a subtotal of 7,784 with 35 of 39 scopes supplying values. Documentation has a subtotal of 1,793 with 39 of 39 supplying values and still has partial support. Every scope supplying a number is a weaker condition than every scope being complete.

## 5. Check the answer as well as the request

**5.1.** Inspect the [outer and inner coverage](../03-Evidence/01-Amounts-and-coverage.md#2-two-denominators). For each returned scope keep the date, ID, channel, value, status, reason, acquisition clock and basis, verification time, covered and expected populations, state date, source and carry flag where applicable. A known complete set can give an exact answer. Mixed or incomplete support can leave only a subtotal. Uniformly carried complete contributions over a known population are last known. A carried partial contribution remains partial.

**5.2.** An explicit ID can pass the single-subject test and then be removed by a valid sector filter. In this case the examined reader returns complete integer 0 over zero scopes for a push time. There is no selected instant. With the same exclusion a unique views request gives inapplicable and an additive daily views request can give an empty sum of zero. A valid comparison checks the surviving subject and result type before consuming an amount. For a known nonempty population of exclusively inapplicable scopes there is no additive measurement either.

**5.3.** A request that passes all interface checks can still lack an exact answer. Keep failure reasons and the populations to which they apply. Reducing only successful rows before examining the denominator would remove the very evidence needed to detect selection bias.
