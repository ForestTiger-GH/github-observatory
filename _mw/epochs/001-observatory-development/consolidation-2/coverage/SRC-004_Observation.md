# Observation evidence and use

Apply [the shared resolver](SRC-003_Science-uses.md). Directory `01-Observation/`. Primary groups here — POP1, POP2, POP3, TM1, TM2, TM3. J01 still needs analytical selection in Q. The acquisition rule here supplies an opportunity, never proof of a later publication.

- O01 = `01-Owner-discovery-and-membership.md`
- O02 = `02-Provider-state-and-description.md`
- O03 = `03-Closed-days-and-evidence-clocks.md`

| Article.section | Lineage | Direct grounding and role | Disposition, limitation and impact |
| --- | --- | --- | --- |
| O01.1 | POP1, CMP1, EX1 | Rule 1, schema Identity and fields. Code sources.py 43–92. E4 controlled identity tests 1–2. | Keep automatic visibility and ID continuity. Reject label uniqueness as a general key. Recheck all joins, selection and disclosure on an observer change. |
| O01.2 | POP1, POP2 | Code github_api.py get_paginated and sources.py list_owned_repositories, observatory.py 1480–1515, daily.py _check_counts. E4 Complete traversal and cases 1–2. S observatory.py 137–193. | Retain historical registry for last sighting only. Four-item movement is a positional counterexample to atomicity. It does not assert an actual omission. |
| O01.3 | POP2, REC1 | Code observatory.py DailyCandidate.failure and 1480–1515, daily.py validate_day. E4 case 4. Set intersection in the article. | Separate repeat from first failure. Keep the two-positives conflict as a rejection case for recovery. |
| O01.4 | POP3, CMP1 | Code analytics.py 435–456 and 483–673. E4 Denominator replay, E21 §1 direct CSV check. | Dated, fixed and common sets serve different questions. Archive results hold for the two specified selectors. Transfer the distinction to grouping, display and cost attribution. |
| O02.1 | POP2, TM2 | Schema Identity and fields. Code metadata.py 13–32 and 128–241. E4 Complete traversal from all physical days and dated changes. | Separate calendar label, historical vector and latest view. Preserve the three creation exceptions. No ownership claim for an intervening instant. |
| O02.2 | POP2, CON2 | Code observatory.py 327–363 and 1426–1446, metadata.py record_history, publish.py 548–573. E4 case 3 and four saved comparisons. | Constructed divergence survives a later matching observation. No recorded vector conflict in those cuts. Reopen joint history and latest-view reconciliation on tie changes. |
| O02.3 | TM2, CV1, CMP2 | Schema Metric populations and reducers. Code sources.py repository_metadata and observatory.py 327–363. E21 §2 counter oracle. E8 What an as-of clock establishes. | Limit compatibility to measured values in one family. A push and an unchanged vector have separate clocks. A net stock difference cannot establish churn. |
| O02.4 | GR1, TM2, CV1 | Schema Linguist. Code observatory.py 463–548, daily.py _check_list and analytics.py _evaluate. E5 language checks. Derivation from 600 and 400 bytes. | Preserve source classification as observed. Do not recover it from Git. Empty map permits a zero within the label universe, with no defined share. |
| O03.1 | TM1, TM2 | Rule 2, schema Time and source populations. Code collect.yml job clock, observatory.py 83–95 and 1347–1362, reconstruct.py 118–126, 808 and 1035–1039. E2 Calendar. | Keep startup cutoff for normal work. Separate plan time and historical inputs. Extra lag is a trade-off, outside the selected rule. |
| O03.2 | TM1 | E2 Scheduled observations and dated external applicability. Earlier workflow changes b71823ac, 238727c6 and 07e62afa. | Keep offsets as creation-date statistics. Reject causal comparison and assumed delivery. Earlier run summaries are overlapping evidence. |
| O03.3 | TM2, CON2 | Schema Identity and fields and Time and source populations. Code sources.py 23–41, github_api.py 198–213, analytics.py 462–482, daily.py 785–849. S observatory.py 509–516. E8 clock comparison. | Preserve proxy uncertainty, observation-day alternative and a counterexample to monotone carried clocks. Changes affect verification age, display and attribution. |
| O03.4 | TM3, DSP1 | Code readme_data.py 119–162 and 351–366. E14 independent date grouping, June 30 sector totals and edge tests. E2 Calendar. | Preserve the exclusive end, short-period and year limits. A rate or price calendar requires another declared exposure or event population. |
