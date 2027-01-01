# GitHub Observatory scope and evidence products

GitHub Observatory answers questions about changes in a configured owner's GitHub repositories. A useful answer can be a number, a qualified subtotal or a precise account of why the evidence cannot answer. A profile, a plotted point and an estimate can use the same observations while making different claims.

This candidate definition uses the December 2026 observation contract. **Inherited** identifies a retained constraint. **Proposed** identifies a choice for the target. Each rule here is FIXED for the candidate. A rule key identifies the obligation across editions. The numbered provision gives the local reading order.

1. Identify the subject and users of the archive.
2. Locate an observation, an answer or a published view.
3. Judge an unsupported or partial result.
4. Distinguish an operating constraint from a choice of implementation.

## 1. Portfolio and users

**1.1.** `W-PORTFOLIO` **Inherited.** The subject is the automatically discovered set of repositories owned by one configured account and accessible to the authorized observer. This includes the Observatory itself when eligible. Software, documentation, research, generated material, data collections and audience activity all fall within the questions the archive supports. An editorial selection or a group of projects may narrow a reading. It cannot narrow normal discovery.

**Check.** A newly accessible repository outside every named project remains eligible. Excluding its generated files on the ground that they seem uninteresting would change the measurement.

**1.2.** `W-USERS` **Proposed.** A reader must be able to identify the subject and evidence behind an answer. An analyst must be able to compare selected populations or identify the mismatch. An operator must be able to identify the effect of an attempt and the remaining gap. A verifier must be able to test that claim using the evidence permitted for that role. A single person may have multiple roles. Each act still requires its own authority.

**Check.** A public reader can be told that a group lacks complete measurements without being given a protected failure report. A single internal report available only to an operator would be cheaper to maintain but would leave the reader unable to qualify the figure. Reconsider separate public explanations only where all legitimate readers already have an equivalent authorized route.

## 2. Four products of an observation

**2.1.** `W-EVIDENCE` **Inherited.** Keep compact evidence of what was observed, what can be reconstructed and the coverage of each claim. Preserve identity, scope, source, applicable clocks and limitations. The following boundaries apply even if the same process produces more than one result.

| Result | What the recipient can use | Limit |
| --- | --- | --- |
| Archive | Dated calendar evidence, repository state and descriptive records, including corrections and evidence of confirmation | No independent copy of the monitored projects |
| Profile and statistical answer | An offline selection from one edition of the archive with its measurement and coverage qualifications | No additional evidence from choosing a label or group |
| Dashboard | A released selection of answers presented in the README and associated images | A change in the archive alone gives no new release |
| Operational result | A permitted account of acquisition, admission and outstanding work, with optional protected progress for recovery | No second statistical archive or implicit public diagnostic channel |

**Check.** A stored observation may support a corrected offline result before the next image release. A failed image update must not retract that observation. Losing optional progress cannot erase it either.

**2.2.** `W-DERIVATION` **Inherited.** Keep rankings computed by the Observatory, scores, trends, growth rates, smoothing, estimates and analytical portfolio assignments out of collection evidence. Retain the source position of an admitted popular item where supplied. A source rank is an observation about a returned list. A leaderboard chosen by a reader is a derivation.

**Check.** Changing a language grouping or selecting eight leaders again may change a chart. Neither act creates a new dated measurement. A provider returning rank two can establish that position, without establishing how much more activity the first item received.

## 3. What counts as a usable result

**3.1.** `W-QUALIFICATION` **Inherited.** Identify the measured object, unit, applicable population, coverage and provenance at the requested grain. An amount of zero requires a measurement or an exhaustive applicable proof. A failed request, a subtotal of zero, an unknown denominator and a known empty population make different claims. Preserve the differences even when only a summary is presented.

**Check.** For two selected repositories, one confirmed zero and one missing pair of audience counts give a subtotal of zero with one of two measured. A second confirmed zero changes the result to an exact zero. Dropping the failed repository would silently change the question.

**3.2.** `W-PRIORITY` **Proposed.** Among permissible outcomes prefer the strongest independently supported coverage that preserves the subject, disclosure boundary and existing evidence. When those conditions conflict, withhold the disputed claim, preserve unaffected results and identify the limited scope. Completeness, speed and compression confer no exception. The cost is a possible delay or partial answer instead of a uniform result.

**Check.** If the graph is verified but text measurement stops, an independently supported commit count can survive with text explicitly pending. Withholding the whole release would simplify interpretation at the cost of losing usable and possibly expiring information. Withhold the whole affected package if its validity or authorized effects cannot be separated.

## 4. Constraints on the means

**4.1.** `W-COLLECTOR` **Inherited.** The collector is dependency-light. It uses the Python standard library, GitHub interfaces for discovery and provider evidence, and bounded native Git over pinned objects for graph and material measurement. Preserve the designated operating entry points and their distinct roles. Use `scripts/reconstruct.py` for accessible Git history or an inclusive closed interval, `scripts/metadata_archive.py` for preserved observations, `scripts/verify.py` for independent Git verification and `scripts/publish.py` for checked publication. These restrictions constrain the means as well as the result. Reporting dependencies belong to the derived presentation.

**Check.** A single replacement command with four modes alone would lose the named entry points. Shared internals are possible if verification remains independent. A collector requiring an installed chart renderer to verify a Git interval would break the operating boundary. An offline reader of admitted evidence must not need a source credential or an additional contact with a measured repository.

For the constraints on processing and retention see [source access and permitted evidence](02-Source-access-and-retention.md). For new recipients see [release authority](03-Release-authority-and-disclosure.md).
