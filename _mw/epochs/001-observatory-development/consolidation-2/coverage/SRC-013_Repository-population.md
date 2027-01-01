# Which ID, traversal, label and time?

Use the [commitment resolver](SRC-011_Commitment-uses.md). Directory `02-Repository-population/`. Fixed for the candidate. A live replacement test governs the candidate results. The actual H writer and its inputs remain unchanged.

- P01 = `01-Repository-identity-and-discovery.md`
- P02 = `02-Descriptive-state-and-order.md`
- P03 = `03-Reporting-days-and-evidence-time.md`

| Key | Input | Definition and check | Force | Grounds, decision and specific limit |
| --- | --- | --- | --- | --- |
| W-REPOSITORY-ID | P1 | P01.1.1 | I | S11 S15 A26 F7. O01.1. H metadata.py ID and daily identity. Numeric equality after rounding is insufficient for a join. |
| W-SELECTOR | P1 | P01.1.2 | P | O76 R02.1 O01.1. H reconstruct.py _select resolves by label overwrite. Require agreement with verification even for a numeric name. Q1 imports for direct lookup. |
| W-SOURCE-IDENTITY | P1 | P01.1.3 | P | O01.1 and EVD-004 case 1. Keep the additional label test for name-dependent acquisition despite the cost to availability after a legitimate rename. B3 governs subsequent release. |
| W-OWNER-SCOPE | P1 | P01.2.1 | I | A26 A42 O11 O76 U5. O01.1. Preserve the distinct public subset and roles of source versus group discovery. |
| W-SIGHTING | P1, P2 | P01.2.2 | P | O01.2 R05.1. Tighten H sources.py 43–84 on conflicting or missing attributes. Sacrifice a completed scan over unjustified public eligibility. Relax only under an authoritative equivalence of the source flags in that mode. |
| W-TRAVERSAL | P2 | P01.2.3 | P | S28 O01.2 and EVD-004 case 2. Require the advertised end. A moving source limits any stronger claim even on success. |
| W-PRESENCE | P2 | P01.3.1 | I | S28 O01.2. Keep scan count, positive identity, actual negative and absence of an explicit value distinct. Revisit only with evidence of a complete external population. |
| W-REPEAT-ROSTER | P2 | P01.3.2 | P | O01.3 and H observatory.py 1480–1515. Protect a completed denominator independently of changed current access. Only the common set supports normal retries. |
| W-PARTIAL-ROSTER | P2 | P01.3.3 | P | S28 O01.3. EVD-004 case 4 rejects two positives beside one. Require compatible inclusion of earlier sightings before settlement. An interrupted prefix cannot establish absence. |
| W-MEMBERSHIP-SCOPE | P1, P2 | P01.4.1 | I | A26 S28 F18–20. O01.4. Q1 owns fixed versus dated reading. Earlier Git and provider observations can survive a discovery gap. |
| W-DESCRIPTION | P3 | P02.1.1 | I | S30 A53 U90 U102. O02.1 E03.2. Six fields, ID and clock retained. Unknown legacy flags still lack Boolean truth. |
| W-LABEL-TIME | P3 | P02.1.2 | I | S15 S30 F7–11 O02.1. The selected record controls the label's meaning, including an unanswered early date. |
| W-DESCRIPTION-INPUT | P3 | P02.1.3 | P | O02.1–2 and H sources.py 92–122. Tighten missing description, flags and creation against the loss of prior values. Keep the inherited absence of distinct encodings for null and empty text. Separate them only under a new source and storage contract. |
| W-DESCRIPTION-ORDER | P3 | P02.2.1 | P | O02.2 EVD-004 case 3. Price of withholding an older day after later sighting includes legitimate late registrations. A joint chronology with proof of intervening confirmations could relax that limit. |
| W-DESCRIPTION-WITNESS | P3 | P02.2.2 | P | S30 O02.2 R05.4. A later unchanged vector blocks an intervening stale change. Updating a catalog clock needs exposure and retention review before adoption. No publication grant from the proposal. |
| W-DESCRIPTION-PAIR | P3 | P02.2.3 | P | S30 O02.2 E03.2. One terminal vector, original dated clock for an unchanged point, later clock for the catalog. Hold a one-sided change. C4–5 own the shared publication effect. |
| W-DESCRIPTION-ORIGIN | P3 | P02.3.1 | I | S30 O02.1 E03.2. Source archive edition plus historical proxy. O94–104 cannot grant a new historical source. |
| W-DESCRIPTION-REPAIR | P3 | P02.3.2 | P | S30 O02.2 R03.4. A proxy cannot settle precedence alone. Evidence such as a prior committed archive already observed before the new acquisition can witness that the selected archived observation predates it. No arbitrary takeover of a live point. |
| W-SCHEDULE | P4 | P03.1.1 | I | A43 U120 O7–9 O62–64 O03.2. Distinguish declared opportunities from attempts. No inference of actual enablement of the optional schedule. |
| W-START | P4 | P03.1.2 | P | A43 O03.1. H collect.yml 34–36 and observatory.py 1347–1362. Reject the missing hosted clock where a later fallback could select a different day. |
| W-CLOSED-DAY | P4 | P03.2.1 | I | A43 U115 U120 S65–69 O03.1. Use UTC day boundaries across local zones. M3 tests the narrower exception for earlier views. D1 independently owns display truncation under O03.4. |
| W-HISTORY-DATES | P4 | P03.2.2 | I | A49 O76–81 S71. G01.3 O03.1. M5 supplies distinct starting populations for event and stock history. C2 tests plan identity. |
| W-PLAN-CUTOFF | P4 | P03.2.3 | P | O03.1 and H reconstruct.py 118–126, 808, 1035–1039. Select planning time for a fresh implicit full end. Existing compatible plan keeps its bound. |
| W-EVIDENCE-CLOCK | P5 | P03.3.1 | I | S21–24 S65–71 O03.3. Reverification cannot replace acquisition. E3 and Q2 carry the distinction to last-known readings. |
| W-RECEIPT | P5 | P03.3.2 | P | O03.3. H sources.py canonical_clock and received_at allow a fallback and compare seconds. Reject otherwise hidden reversals with available finer evidence. Protect archived proxies under their own rules. |
| W-TIME-SUBJECT | P5 | P03.3.3 | I | S65–71 O81 O03.3 G01.3. Distinct supported instants and associations. No deduced time of actual use or duration. |
| W-INFORMATION-CUTOFF | P5 | P03.4.1 | P | O03.3–4 Q07.1–4. Require the edition and audience for a claim of prior availability. An earlier bucket alone cannot establish that the earlier picture showed it. |

See [the change and clock challenges](../verification/EVD-034_Rosters-and-clocks.md). A held descriptive update does not veto an independent completed traversal or a previously valid observation. Revisit B2–3 on a changed visibility or retention policy, M on changed selection or timing, E and C on a new ordering witness, Q and D on differences in dated labels, populations or availability.
