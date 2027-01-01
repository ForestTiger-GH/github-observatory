# Which omissions survive phase and caller checks?

**Author inspection for [the second account](../coverage/RSL-030_Decisions-from-effects.md)** at 6af9d58b. Source directly from Git at f660124e. Read the actual ARC declarations before joining any process witnesses. The 32 subjects, 122 ports, 81 rules, 32 invariants and 32 challenges resolve. The declarations produce 389 requirements on ports, 124 on judgments and 150 exclusions. Recovered the same 193 local applications, 663 conditional relations and exact process inputs as the earlier allocation reader. Corrected an initial extraction of 187. A60#P01 and A110#P04 also use the word “Apply” in the text of the operation. Read the concluding declaration only. Reject the test table heading as an input row.

## 1. Independent routes

For each A320 port start with itself. Add the rules applied at each reached port. From a reached port or rule add only the required port targets, to a fixed point on the pair of entry and member. Separately propagate sets of ancestors backwards and keep the same sixteen origins. The two sets of 1,046 pairs agree. There are 556 port pairs and 490 rule pairs. All 203 operations and judgments occur. Count all declarations on the reached members under that origin, even the exclusions and judgment requirements which supply no calls. This yields 1,333 port requirements, 657 constraints on judgments and 332 exclusions to inspect across phases. An entry here is an upper bound across activation predicates. It establishes neither compatibility of alternatives nor permission to execute.

All 99 positive probes in [the phase challenge](../coverage/RSL-028_First-inputs-and-later-readings.md) resolve. Testing the ten sensitive operations against each phase gives the same 33 possible and 127 unavailable routes as the allocation check. Only 06 and 13 reach the reference update. Only 09 can attempt the private write. 01, 05 and 16 can need the first refresh computation. 14 can interpret the later state without any of those first writes. Even ignoring the initial A320 port, no two phase closures coincide. Do not combine modes by matching a final status.

## 2. Try losing a direct use

Remove each of the 193 local applications and each of the 388 distinct required inter-element port pairs in turn. Recompute the same upper bound. The following counts are independent tests of the surviving graph.

| Omission | Still reaches every member somewhere | Still reaches every expected port in its phase | Still reaches precisely the same members per phase |
| --- | ---: | ---: | ---: |
| One local application | 160 | 144 | 72 |
| One required port pair | 344 | 255 | 255 |

Even this test collapses the two distinct guards from A270#R04 to A20#P03. One can be lost with no change to any pair. Preserve every independent condition at its direct owner. Require the exact declarations as well as a phase check and a challenge of the actual decision on evidence present at that point.

## 3. Coverage and limits

T01–27 name 154 specific process uses over 136 distinct H decisions. Joining only those named uses to the owning judgments gives 97 distinct test and rule pairs for 66 of 81 rules. T28–30 add the three uncovered input judgments and twelve obligations of operators, hosts, providers and composition without a dedicated H key. Recovered 112 pairs for all 81 from the written tests. This is inspection coverage. It cannot replace the original checks, port preconditions, proof of agreement on all variants or future external evidence.

A separately commissioned read-only reviewer established expectations from 85ea2e4a before any design, recovering the same 193, 663, 99 and 33. Shared model family, owners and tools limit independence. No LLD verdict yet. Compare the two accounts before allocating design identities.
