# Can a required input actually be produced in this phase?

Extend [RSL-026](RSL-026_Effects-and-handoffs.md) after [VRF-015](../verification/VRF-015_Whole-Architecture.md). Keep [the original inspections](RSL-027_Allocation-trials.md) and their lineage. Apply them together at the corrected allocation tree `782af7418cf7cc5f1be66a0917219ff4e752012c`. Do not backfill the initial test set. In particular T06 and T14 did not explicitly require forming the first new suffix and the first pending record. T04 and T13 did not test a decoder reached only under a different condition.

| Added test | Initial condition and challenge | Required responsibility before continuing | Process witnesses |
| --- | --- | --- | --- |
| T25 | Normal comparison of D equal to day five. Only day three is unsettled. Try an empty slot, a later check over a shorter span and a failed last day. | A320#P01 obtains A170#P04 before the freeze under A200#P01. A190#P02 rederives it independently in A320#P05, and under #P16 on required renewed comparison. A170#P03 governs later read qualification. The new proposal cannot be recovered by asking the offline reader for a timestamp. | H-DAY-DECISION H-FLOW-DECISION H-REFRESH-SUFFIX H-VERIFICATION-TIME H-CORRESPONDENCE |
| T26 | Enabled normal progress, ID 11, empty local state, no private object service. Interrupt after staging then supply a confirmed change, a sibling match or an incomplete confirmation. | A200#P01 reserves identity. A200#P02 separates provisional and final outcome. A320#P09 feeds the current scope and pending history from #P05 to A240#P05. Only the subsequent A240#P01 can advance accepted local state. #P04 there needs a further eligible save. Check the same path without enabled progress. | H-EFFECT-IDENTITY H-PENDING-TARGETS H-PENDING-RECORD H-CREDIT-ORIGIN H-CREDIT-COMMIT H-CONDITIONAL-SAVE |
| T27 | Fixed earlier 4/3 for 1 January, clones 7/2. Lose the reply. Vary only the current date, a later legitimate target correction, a missing retained witness or a denied read. | A320#P14 reaches A210#P03. Use A220#P02 for the actual edition. Compare original proof separately through A160#P03 and A190#P04. Require A140#P01 and #P02 directly at the current comparison, then A150 support and A20 clearance. Supply the distinct comparison to A220#P03. No send, inspection of a measured repository, or automatic fresh allowance. | H-REMOTE-FACTS H-CORRECTION-WITNESS H-REPEAT-AFTER-LOSS H-SCALAR-RESTORE H-FACT-JOIN |

Also test A170#P01 on a corrected observed stock with later confirmations and a year crossing. Demand A150#P02 for the preserved witnesses in this phase even though validation later reaches the same operation. Retain the old tree's proof independently of what the new tree can measure.

The following positive probes are unions over compatible variants of the named phase, including alternative failure paths. They ask whether some route is available for a particular purpose. A later phase's path cannot satisfy the earlier one. Require all negative controls of EVD-084 as well. Numbers at the left are A320 ports. In each probe 170.4 denotes A170#P04 and likewise for the other provider ports. Preserve the actual activation conditions and exact direct declarations in the edition.

| Phase | Supplied operations to locate |
| --- | --- |
| 1 | 80.2 160.1 80.3 60.3 90.1 90.2 160.2 90.3 160.3 90.4 100.1 100.2 110.1 110.2 170.1 170.2 170.4 |
| 2 | 120.1 120.2 120.3 170.1 170.2 |
| 3 | 130.1 130.2 150.2 160.1 |
| 4 | 180.1 180.2 180.3 100.1 100.2 110.1 110.2 170.1 170.2 |
| 5 | 200.1 140.3 190.1 190.2 190.3 100.4 110.4 170.4 180.2 200.2 200.3 |
| 6 | 210.1 190.1 190.3 190.4 220.1 220.2 220.3 220.4 |
| 7 | 270.4 280.1 280.2 280.3 290.1 290.2 290.3 |
| 8 | 310.1 310.2 300.1 300.2 300.3 300.4 |
| 9 | 240.1 240.2 240.3 240.4 240.5 |
| 10 | 260.1 260.2 260.3 |
| 11 | 210.4 190.1 |
| 12 | 50.4 30.3 310.2 220.2 |
| 13 | 310.2 310.3 220.1 220.2 220.3 220.4 |
| 14 | 210.3 310.4 240.3 220.2 220.3 |
| 15 | 120.4 |
| 16 | 210.2 190.2 170.4 180.2 200.1 200.2 |
