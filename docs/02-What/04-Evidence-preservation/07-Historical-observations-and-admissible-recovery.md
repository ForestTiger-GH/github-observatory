# Historical observations, recovery eligibility and alternate representations

A preserved provider observation can restore an old answer that a fresh Git traversal can never recover. Even when two editions report the same amount, the earlier one may record only the start of the collection that obtained it.

This candidate inherits the December 2026 archive boundaries. The admission tests for retained families and the limits on alternative layouts are FIXED for the candidate. A qualified source gives no authority to run a repair or publish its contents.

1. Distinguish an old measurement from a new graph result.
2. Identify an admissible preserved source.
3. Check what each archived family can contribute.
4. Decide whether an existing observation can change.
5. Distinguish an extract from a substitute archive.

## 1. Historical scope

**1.1.** `W-LEGACY-GRAIN` **Inherited.** Keep [earlier activity and reachability](../03-Measured-quantities/01-Measurement-keys-and-reductions.md#3-git-event-and-stock-fields) in their original populations and statuses. An observed commit count belongs to its earlier selection. A count of commits lacking changed-file evidence concerns a subset of that population. An earlier occurrence amount covers only its reported changes. Neither absence of a retained event row nor equality with a later count supplies current membership evidence. Use an independently established historical file total only for its own grain.

**Check.** The original series and a later traversal each total 40 over the same dates. A rewrite replacing one reachable event by another can preserve that total. The earlier series adds no current commits, identifies no missing parent and supplies no split between ordinary and integration work.

**1.2.** `W-RECOVERY-WITNESS` **Inherited.** Require the actual retained source edition, date, stable ID, family and provenance. Distinguish the preserved archive commit from a measured head. An inherited clock must resolve to one applicable control on that date. Keep the original run-start proxy as a proxy. Preserve the eligibility of retained evidence independently of present discovery. No reconstruction of old official language amounts, provider state, daily activity or navigation from a current tree.

**Check.** An old language amount with a blank child clock and one matching complete language control can inherit its acquisition. A clock in another family or an unmatched child cannot supply that evidence. First and last sightings cannot establish daily membership between them.

## 2. Source eligibility

**2.1.** `W-ARCHIVE-SOURCE` **Proposed.** The supported preserved input is an identified Observatory daily-v2 edition with one dated CSV per available day under `observations/daily/YYYY/YYYY-MM-DD.csv`. Bind the exact approved archive revision and requested closed dates independently of the files that survive. Require matching schema, date and ID for selected records, unique unambiguous fields, valid widths, consistent identities and no duplicate authoritative record for a key. Require the selected family's parent control to have the profile below, legacy_run_start as observation basis and a valid UTC start after that reporting day. Admit only fields needed for the defined outcomes and permitted under [retention and access](../01-Observatory-boundary/02-Source-access-and-retention.md).

| Record population | Required metric profile |
| --- | --- |
| metadata | legacy_repository_snapshot |
| github_languages | legacy_github_languages |
| traffic_daily | legacy_github_daily_traffic |
| traffic_top | legacy_github_rolling_traffic |

**Check.** A row matching the date and ID but declaring the daily profile for a rolling list fails the family test. A superficially similar wide archive can preserve useful amounts but has different clocks and membership fields. Its use would require a separately verified mapping of every required support and limitation. An inaccessible earlier revision leaves a recovery gap.

**2.2.** `W-ARCHIVE-INPUT` **Proposed.** Require a UTF-8 comma-separated table with standard double-quote escaping and one header. The header has distinct nonempty names and must include all 33 names below exactly as written, in any order. Additional distinct columns are allowed and confer no meaning here. Require every logical record, even an unselected one, to have exactly the actual header width. Never read a short record as a sequence of trailing empty fields. Structural ambiguity invalidates use of that table.

| Field group | Required columns |
| --- | --- |
| Identity | schema_version, date_utc, record_type, repository_id, repository_full_name |
| Evidence | observed_at, observation_basis, metric_profile, status, limitation_code |
| Description | description, created_at, visibility, archived, fork |
| State | pushed_at, github_repository_size_kb, stars, forks, subscribers |
| Language | language, github_language_bytes |
| Audience | family, count, uniques, rank, referrer, traffic_path |
| List support | returned_count, top_n_limit, window_basis, window_start_utc, window_end_utc |

On selected records require schema_version daily-v2, matching date_utc and positive repository_id. A repository record can supply a qualified name. A blank historical label supplies none. Resolve each named population by record_type within ID and date. Require a unique parent for each family, including views and clones under traffic_daily and paths and referrers under traffic_top. A github_language child supplies language and bytes under github_languages. A traffic_path or traffic_referrer child supplies its corresponding item, pair and optional rank under the matching list. Children inherit the control's acquisition, basis, profile and status. Blank child evidence fields require this parent. Reject conflicts, duplicate items and orphaned children. Other record types supply no recovery evidence.

**Check.** A header with 103 distinct fields including all required names admits width 103. An extra distinct column makes the required width 104. A duplicate rank name fails at either width. A child with a blank clock under one complete language control can qualify. A fixed whole-file header would be safer if unfamiliar columns could change those meanings. Restrict this projection to the approved source edition and recheck any change in interpretation.

## 3. What can be restored

**3.1.** `W-ARCHIVED-PROVIDER` **Proposed.** Require one complete metadata observation for a descriptive change and four valid nonnegative counters for its complete counter vector. Preserve the qualified label, old descriptive uncertainty and the [dated origin](../02-Repository-population/02-Descriptive-state-and-order.md#3-archived-descriptions). A supplied push must be a valid UTC instant. A proxy by itself gives no upper bound for the actual receipt and cannot certify a live push test. A missing push supplies no instant. Require a separate complete language control and its stated count of distinct eligible labels, with one amount per item. Zero labels can establish a complete empty map. A repository control can supply identity without proving a discovery sighting.

**Check.** Four provider amounts and a blank push can yield a complete counter vector and no push. An empty complete language map with declared count zero can supply zero for a named provider language. A map declaring one item but missing that item cannot. Rejecting the entire date for one missing independent family would lose usable evidence. Withhold more if a defect compromises shared identity or time.

**3.2.** `W-ARCHIVED-AUDIENCE` **Proposed.** For views or clones require a complete matching daily family with both counts, including zeros, and unique no greater than total. This uses the old bucket's own evidence, independently of the current provider opportunity. For traffic_top apply the following case-sensitive input values. A blank is an empty field. Other combinations need a separately qualified input profile. The source limitation codes here are not new public reason codes.

| status | limitation_code | Additional conditions |
| --- | --- | --- |
| complete | Blank | Public returned list with the stated item count |
| partial | legacy_empty_list_unverified | Public list with returned_count 0 and no items. Preserve the uncertainty about the empty result. |
| not_applicable | private_navigation_suppressed | Blank returned_count, visibility, window_basis, both window bounds and top_n_limit. No items. |

For a public list require visibility `public`, window_basis `source_rolling_window`, top_n_limit `10`, valid bounds where supplied and exactly the declared number of distinct valid items with [supported pairs and positions](../03-Measured-quantities/04-Popular-paths-and-referrer-lists.md). Preserve missing ranks as unknown. Keep path titles out. Require current authority independently for any new exposure.

**Check.** A partial rolling control with count zero remains partial. An inapplicable control with a private item fails the suppression condition. An archived complete clone pair can support an authorized repair months later, when ordinary late recovery cannot. Excluding every old list would avoid new exposure, and is required where authority or trustworthy source eligibility cannot be established.

## 4. Priority of admitted evidence

**4.1.** `W-ARCHIVE-PRECEDENCE` **Inherited.** Preserve existing confirmed provider state for each family and date. Preserve admitted Traffic in preference to archived duplicates, including a complete zero, a partial list and an inapplicable suppression. An omitted or failed daily control has no admitted pair. A carried value alone is not confirmation for a gap. Apply the [correction protections](04-State-vectors-and-dated-confirmations.md#5-effect-of-an-earlier-correction) and preserve independent observations, clocks, original scope and provenance. An archive repair supplies no new live acquisition or portfolio census.

**Check.** For 14 October there is a measured views zero, no clone control and no confirmed languages. The archive has a positive views pair, a complete clone pair and a complete language map. Preserve the zero. The other two families remain independently eligible under their own checks. A new counter vector is outside this input.

**4.2.** `W-ARCHIVE-CONFLICT` **Proposed.** Decide against the original admitted observations as well as the current publication base. Report any competing same-key value without silently upgrading or overwriting the incumbent. An unclaimed historical slot can accept one unambiguous eligible recovery. If several proposed versions conflict, withhold that recovery until resolved. A partial control with retained Traffic takes precedence even where another version appears more complete. Hold incompatible dependent changes, including attempts that would invalidate later confirmations or weaken the disclosure boundary.

**Check.** A January confirmation becomes dependent on a December insert while a second writer changes the January observation. The December update cannot presume the old witness still applies. Blind preference for the most detailed row would lose the competing admission. A separately authorized correction could specify which original evidence to supersede.

## 5. Alternative layouts

**5.1.** `W-ARCHIVE-ALTERNATIVES` **Proposed.** Keep the [four public forms](01-Public-records-and-identity.md) as the sole evidence archive. A detached daily table of selected amounts, a wider metric table, a matrix of joint contributions or a pair of totals and detail is a distinct derived representation. None is required as a second archive. A selected answer needs its edition, scope and exactness. A claim of reversibility requires the full original path set and every original byte from the supplied edition and decoding rules. A claim of interchangeable evidence also requires equivalent interpretation, including exceptions, proofs, scope, exposure and effects of correction. Both require separate authority.

**Check.** Nineteen daily answers, a nineteen-column calendar and a different nineteen-column table with eight material coordinates are three different objects. A type margin and role margin of six each among ten files admit joint counts from two to six. Adding a separately identified joint table can recover that split, while a positive scalar without any classified rows cannot. A detached pair would ease offline inspection if its components, edition, exceptions and invalidation on later corrections were guaranteed. Choose it for that delivery requirement only after the guarantee and necessary rights are established.
