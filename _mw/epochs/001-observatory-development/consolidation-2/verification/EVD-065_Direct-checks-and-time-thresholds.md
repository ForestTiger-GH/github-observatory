# Which checks can disappear behind a valid link or a timestamp?

Controller challenges for 18 on HOW at `4fe46d1964514a96373336de4fa3809effbcf841`. Apply [the assembly contract](../architecture/ENDO-004_How-assembly.md) at dd5b8fbc, especially §§3.2 and 4, with the [admitted definition](../decisions/DEC-004_What-reliance.md). The reader and the controller used different examples. The controller raised the time question and the reader identified the missing normal comparison uses. Shared inputs include both sets of articles. No external certification or general validation follows.

## 1. Count and material at a common threshold

Distinguish a count supported by direct census without a comparison key from historical file evidence lacking attribution to a membership proof. The first can pass at the direct instant. Under W-HISTORY-THRESHOLD the second cannot. W-HISTORICAL-FLOW preserves the original ordinary read. H-VERIFICATION-TIME gives the exact test. At H-READ-VERIFICATION the general wording about an admitted historical amount permits losing the count too.

Use H scripts/analytics.py 125–129, 306–359, 543–545, 585 and 629–659, SCHEMA 122–124 and tests/test_analytics.py 302–338. In isolated temporary data for one ID on 31 December 2026 use common acquisition at 30 seconds into 1 January, channel proof when present at 60, files at 90 and optional covering check at 86,400. Use zero, one or three ordinary commits with the same number of files added and a zero merge count. Vary absent or unkeyed channel proof with unkeyed file evidence and keyed channel proof with unkeyed or matching file evidence. At each combination ask for commits and files_added in non_merge with no threshold and with thresholds 29, 30, 31, 59, 60, 61, 90, 86,400 and 86,401. Assume the synthetic later check applies to the same membership when proved.

- Among 480 isolated H reads, 144 commit and 63 addition results qualify. Applying a blanket basis requirement would lose 42 count answers, including fourteen zeros and twelve answers at equality. Giving unkeyed flow the direct census time would add 72 wrong answers. Giving it the later file time would add 126.
- The first trial also expected the latest applicable check in the unfiltered result. H line 585 skips the later search without a threshold. Separating this behavior from the target resolves six count and three flow verification-time differences, with identical amounts. The proposed W-VERIFICATION-DISCLOSURE already accounts for this change in [SRC-017](../coverage/SRC-017_Reader-results.md).
- For a second trial vary acquisition microseconds 0, 1, 123456 and 999999, count zero or two, zone offsets in minutes −720, −30, 0, 180 and 840, and the threshold minus acquisition in nanoseconds at 0 and both signs of 1, 100, 999, 1000 and 1001. Include the date changes in converting to local spelling. Check a nine-digit fractional timestamp against the exact integer inequality and against the first representable microsecond at or above the threshold. Both comparisons admit 240 of 440. H under Python 3.12.16 admits another 120, including 60 zeros, when the first discarded digits contain a positive remainder. The threshold is inclusive at equality. Shortening an input to an earlier instant changes the question.

These are calls to the existing offline query with synthetic observations, not live archive edits or a new product reader. The count and flow exception, evidence returned with no threshold and comparison precision require three separate checks.

## 2. A valid response can be an invalid replacement

Before reading a proposal derive the decision a verifier must be able to repeat from H-CORRESPONDENCE. With W-COUNTER-ADMISSION an older seven stars precludes a replacement with eight even if all four counters are now present. Under W-LANGUAGE-INPUT an agreeing whole language map can settle an earlier partial one. Under W-LIST-REPEAT a newer selection cannot displace retained partial items. A verifier matching a new result to a successful source reply alone can accept a forbidden change. The original HOW consumer points to no H-PROVIDER-REPEAT or H-LIST-REPEAT. Neither key has **any** incoming H reference in the nine areas at this cut.

Vary each of four counters among absent, zero and one for two acquisitions for one reporting day. Compare strict inclusion of position-value pairs with per-position agreement plus an extra supplied position. Both admit a new first or extending observation in 544 of 6,561 pairs. Selecting any nonempty latest observation changes 5,856 outcomes. Preferring a larger number of supplied positions changes 1,776. Even taking only the complete new vectors as automatic replacements would change 1,040. Vary a third observation independently. Reapplying the last receipt preserves the result. Swapping the two later receipts changes the surviving vector in 10,464 of 531,441 ordered triples. The calculations concern values and presence, without clock-only losses.

For a separate two-item model use absent, zero and one for each amount, prior partial or complete and a whole later response. Compare the decisions on the same retained positions and values, with eligibility, order, ranks and all unrelated gates otherwise fixed. Of 162 combinations 25 can settle a map, nine can settle a list and sixteen allow only the map. For a dated description with an old witness, later identical observation and competing change, use five possible instants and require strict advance on the identical observation. Of 50 triples, ten put the competing change strictly between the two witnesses. Another ten tie the later witness. Forgetting the later catalog clock can turn both kinds of refusal into an update.

## 3. Check direct responsibility independently

For each of the following source keys require the indicated direct decisions at the stated use. Use H- on every entry. This is a challenge set for the decisions receiving material outcomes. It does not duplicate the normative relations, confer duties through a path or require an incoming reference to a final independent consumer. Keep responsibilities conditional. For example, a missing controller at an acquisition does not by itself establish the status at publication.

| Decision under test | Condition | Expected direct decisions |
| --- | --- | --- |
| CORRESPONDENCE | normal work set and receipts | ROSTER-REPEAT IDENTITY-INTERVAL PROVIDER-REPLY |
| CORRESPONDENCE | catalog and dated result | DESCRIPTION-GATE DESCRIPTION-WRITE |
| CORRESPONDENCE | independent state families | PROVIDER-REPEAT |
| CORRESPONDENCE | daily and older admissions | DAILY-ADMISSION VIEWS-CHANGE |
| CORRESPONDENCE | list position, window and retention | LIST-EVIDENCE LIST-REPEAT |
| CORRESPONDENCE | permitted normal Git inputs | RESOLVE-PIN GRAPH-LIMIT EVENT-SETS REVISIT-DAYS STOCK-FRONTIER MATERIAL-EDITION |
| CORRESPONDENCE | selected stock, material and controls | TREE-WALK TREE-AMOUNTS STOCK-SUPPORT STOCK-ADMISSION |
| CORRESPONDENCE | material change proof | PAIRING OPERATION-REDUCTION ENDPOINTS FLOW-SUPPORT EDIT-SUPPORT |
| CORRESPONDENCE | affected generations and later proof | MEMBER-RELATION DAY-DECISION FLOW-DECISION REFRESH-SUFFIX |
| CORRESPONDENCE | historical verification | FULL-RECEIPT |
| CORRESPONDENCE | historical preservation | RESTORE-CHOICE LEGACY-FENCE |
| READ-VERIFICATION | two evidence kinds | VERIFICATION-TIME HISTORY-FILTER UNKEYED-FLOW |
| CANDIDATE-CONTENTS | read back and check controls | FORM-ORDER FACT-JOIN COUNT-BALANCE COMPACT-WRITE |
| DISPATCH | charge and persistent constraints | NEXT-READ RESOURCE-RESUME DEADLINES |
| MATERIAL-ORDER | eligibility at ties | ORDER-SELECTION |
| SCAN-HANDOFF | permitted set | ROSTER-REPEAT |
| PRESERVED-TABLE | no legacy reclassification | LEGACY-FENCE |
| QUALITY-INPUT | qualify outcomes on later attempts | DESCRIPTION-GATE PROVIDER-REPEAT DAILY-ADMISSION LIST-REPEAT STOCK-ADMISSION DAY-DECISION FLOW-DECISION |
| REPORT-FACTS | operator escalation and two hosted channels | NEXT-ACTION HOSTED-EVENTS |
| RELEASE-ADVANCE | uncertain release | RELEASE-LOSS |
| PROFILE | typed answers and lists | QUERY-RESULT READ-LIST |
| COMPARISON-INPUT | material view restrictions | MATERIAL-VIEW |

The set tests 58 direct uses from twelve decisions to 49 targets. Seven are already explicit. The 51 others include the reviewer's two omissions and additional uses where the controller requires the handoff or a verification check to be unambiguous. In particular inspect both the stock and flow consequences of the same-count rewrite on the actual prior state, including withdrawal and limits. A rule for comparing object sets alone cannot settle the day. A retiring operation that cannot establish a release after timeout still has a recovery consumer. Do not equate an isolated command, derived estimate or separately requested analytical answer with an omitted internal handoff.

Apply full caller and callee tests in the corrected edition. The challenge set alone cannot establish substantive agreement. Compare every affected decision, including new direct uses in both directions. Count a missing decision even if an indirect route survives.
