# Repository profiles and the population of a query

An archive can answer how many commits an identified repository made on a date with no discovery scan. It cannot infer the owner's observed portfolio for that day from the same commit evidence. The population is part of the question.

This candidate inherits offline profiles and discovery-based or explicit selection. The following interpretation of incomplete, filtered and empty populations is FIXED for the candidate.

1. Establish a reproducible question.
2. Select the dates and repository population.
3. Identify the effect of selection limits.
4. Distinguish a changed population from changed activity.

## 1. One profile, several observations

**1.1.** `W-PROFILE` **Inherited.** Support offline inspection of one repository, a group or the discovered portfolio. Resolve [the stable ID](../02-Repository-population/01-Repository-identity-and-discovery.md#1-stable-identity-and-mutable-lookup). Bring together latest or dated descriptions, selected state and composition, Git activity, daily Traffic and eligible rolling selections. Keep the date, source and coverage of each answer. A profile is a derived reading of the archive. It requires no measured-source credentials, live lookup or additional maintained repository snapshot.

**Check.** An archived repository can still have confirmed recent activity. Its latest archive flag cannot date that change. A selected tree of 1,485 files, 8,247 added Python lines in a month, three daily unique viewers and ten returned paths can coexist. None of those four observations identifies who read which path.

**1.2.** `W-READ-EDITION` **Proposed.** Bind the exact archive, metadata and applicable interpretation editions for the whole answer. Include the owner and observer scope where relevant, the selected ID and date rules, actual members, field, units, source, channel, filters, grouping editions, coverage, reducer, threshold and any [information cutoff](../02-Repository-population/03-Reporting-days-and-evidence-time.md#4-information-available-to-a-reader). A reused reading context must cover the selected root, dates and relevant dependencies, including intervals or checks recorded beyond the last date. Withhold an affected result if its coherent edition cannot be established. Different readings may use different editions if explicitly identified.

**Check.** Loading half the dates with an old language map and half after a replacement cannot support a common-map trend. Reusing an already read date from another archive with the same filename also fails. Explicit dated assignments could support a different question with evidence of their effective dates.

**1.3.** `W-PYTHON-READ` **Inherited.** Provide the offline Python interface in `scripts/analytics.py`. A statistical `query` returns `status`, `exact`, `subtotal`, `measured_scopes`, `expected_scopes` and `scopes` with [the selected coverage](03-Statistical-reduction-and-coverage.md#3-outer-and-inner-coverage). Each scope exposes date, repository ID, channel, status, applicable acquisition and verification clocks and available coverage counts. For state preserve `state_day`, `provenance` and `state_carried` under [the state selection](02-State-selection-and-freshness.md#2-one-date). For an authorized rolling list, `read_items` returns `status` and `items` with the applicable source qualifications.

**Check.** An offline Python caller must be able to inspect a subtotal of zero, an unknown denominator and the contributing scopes separately. An empty list of items alone cannot tell the caller whether a valid empty result or a gap was recorded. An image or interactive table alone supplies neither interface.

## 2. Expected subjects

**2.1.** `W-READ-BOUNDS` **Proposed.** A statistical request identifies a known [measure and grain](../03-Measured-quantities/01-Measurement-keys-and-reductions.md#1-how-to-read-a-name) and an ordered inclusive interval of real UTC reporting dates. An omitted end means the starting date alone. Reject an inverted range, unsupported field, control or compact marker as an amount. The reader can inspect supporting evidence separately. A gap in recorded dates must remain in the requested interval. A reporting question about an unclosed day cannot claim an observed closed-day result.

**Check.** 28 February through 1 March 2028 includes three dates. Two files do not shorten the interval. A request to sum a coverage count as commits fails even if the two numbers happen to agree. Skipping unavailable dates is useful only as an explicitly restricted comparison.

**2.2.** `W-DAILY-POPULATION` **Inherited.** With no explicit repository set, select on each date the distinct positive IDs of that date's [discovery evidence](../02-Repository-population/01-Repository-identity-and-discovery.md#3-what-survives-another-attempt). A complete scan gives the observed denominator for that date. Retain the qualifying scope and clock. Do not silently use today's roster, a later catalog, all IDs with amounts or all repositories ever observed.

**Check.** If the first day has 11 and 12 and the second 12 and 13, the dated population comprises four ID-days. A confirmed zero in 11's views still counts as a measured ID-day. A missing pair for 13 remains owed.

**2.3.** `W-EXPLICIT-POPULATION` **Inherited.** Supply explicit stable IDs to select a fixed set independently of discovery. Apply each distinct ID once on each date, even if it is absent from the current catalog. An ID is a positive decimal integer or its canonical string. A bare string cannot stand for a collection. Preserve dates with no admitted measurement and distinguish an explicit empty ID set from the absence of an ID restriction. Missing evidence of eligibility does not itself justify removing an ID.

**Check.** The explicit set 11, 12, 12, 13 over the same two dates gives six ID-days. A pre-creation date may still have imported Git events. Applying a creation restriction would change the question. A recorded absence of membership and a missing value for a requested presence field are distinct.

## 3. Filters, incomplete discovery and empty sets

**3.1.** `W-ELIGIBLE-SET` **Proposed.** Apply [the sector and group predicates](04-Portfolio-and-material-mappings.md#1-portfolio-assignments) to the selected IDs on each date before forming measurement scopes. Preserve the count before and after each restriction. On incomplete discovery retain independently supported positive members and a separate unresolved-population indication for that date. Their amounts can support a qualified subtotal. The expected count of the whole implicit selection remains unknown, even when the filter removes all identified members. Never count the uncertainty indication as another repository.

**Check.** On day one, 11 supplies two views and the scan ends without a required page. If 11 passes the filter, report two measured views for one contributing ID and an unknown denominator. If 11 is excluded there is no subtotal. A later complete scan cannot authorize a zero. Dropping all incomplete days is justified only for a separately identified matched subset.

**3.2.** `W-EMPTY-SELECTION` **Proposed.** For a valid, known empty selection return an exact empty sum of zero for additive amounts, counts of positive memberships, explicit path-days and summable numeric stocks. Identify zero selected and zero measured scopes. Do not call it a measured zero. For an otherwise valid single-subject operation removed by a filter, return not_applicable with no value. This includes push time, daily unique quantities, rolling items and a single distinct-path reading without reduction. An originally nonempty selection with all scopes proved inapplicable also has no measured sum. Validate the requested operation first.

**Check.** A valid sector excludes the sole requested ID. Total views can have an empty sum of zero. Its push time cannot be the integer zero, and its unique views have no pair in this selection. An alternative of refusing all empty sums avoids confusion but would break additive reconciliation across empty sectors. Require visible selection counts.

## 4. Comparing populations

**4.1.** `W-COMMON-POPULATION` **Proposed.** Support comparison on each date's set, a fixed list, or the explicit union or intersection of complete dated sets. Apply a derived fixed set across the stated dates. Preserve the construction dates, losses, additions and coverage under each choice. With any missing input set withhold the asserted complete union or intersection unless separately proved. Label a fixed set of identified members as such. A comparison of continuing members measures survivors. It cannot establish the trend for entrants, exits or repositories never observed.

**Check.** For the two complete rosters above the fixed intersection contributes two ID-days from 12. The union contributes six, including two outside the dated sets. If all observed activity belongs to 12 the amounts can coincide with different support. A fixed cohort is preferable for change among the same subjects. Dated membership is preferable for what the observer saw on each day.
