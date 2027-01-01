# Which shared responsibility must survive a split?

**Author test under 25** at the [reservation boundary](../architecture/ENDO-007_Allocation-addresses.md), parent 724c25e3. Scope and adverse trials come from [the first pass](../coverage/RSL-025_Allocation-questions.md) and [the effect pass](../coverage/RSL-026_Effects-and-handoffs.md). These are candidate roles before assignment of actual interfaces.

## 1. Two contenders for one slot

Consider two callers with one common remaining read, no new grants and a stable priority already selected for each scheduling decision. Test safety independently of fairness. Interleave a check followed by a possible send for each caller, preserving each caller's own order. Use the six possible schedules. For each caller vary intent to send and availability of proof of a skipped send. The latter bit matters only after a skip. Demand at most one possible charge. A sent request remains charged after a lost reply.

Of 96 settings, two private counters start two requests in 24. A shared counter read before sending and debited on send admits two in 16. An exclusive reservation debited on admission, transferable only after proved non-dispatch, admits two in none. The last policy can withhold work even on an unused slot. It earns no conclusion about correct tie order, resumption from disk or availability. Require these independently of the bound even in one process.

A second example varies a producer flag, retained proof, actual package agreement, independent comparison and publisher authority for one historical package. Hold all other conditions favorable. Only one of 32 assignments satisfies all five. Authority and a positive flag alone accept seven extra, including lost proof with all other facts present. Requiring these particular facts illustrates separation of a producer's claim, independent verification and current custody. It does not extend the historical receipt requirement to other modes.

## 2. Compare the responsibility sketch with technical uses

Assign 81 initial rule addresses in 32 participants. Of these rules 69 propose scopes over the 258 H decisions, each decision once. Twelve address additional operating or provider duties. Resolve every name from the initial table. Among the 711 direct process uses, 413 cross these proposed owners, spanning 155 ordered pairs of participants and 290 ordered pairs of rules. A single port per H link would conflate ordering, common meaning and actual calls.

The separate read-only reviewer prepared its criteria at a88c6111 before seeing an allocation. It recovered the 442 job and decision pairs independently. It challenged direct coverage using single-edge removal, January timing, refresh and authority probes. In response, remove each pair from the **already expanded** graph of 1,388 pairs. Search for a different directed path without revisiting its source. In 573 cases a path remains, including 337 H and 236 W targets. Of the 413 cross-owner H uses, 251 still have a path. Examples include the recipient test on the transition guard and the credit check on a conditional save.

An initial author trial expanding groups again during traversal obtained 304 W cases. That procedure allowed a removed member to reappear through the same whole-family reference. It answered a different question. Keep the 236 for removal of a single expanded fact and check actual group semantics separately. Equal reachability supplies no missing authority.

## 3. What to test on the actual allocation

Inspect both communicating parties, independent authority and verification, cancellation after possible send, compatible replacement, former meanings under a corrected anchor, withheld disclosure by combination, permanent versus temporary limits, retirement and operator handoff. Require explicit owner, port, failure and variant tests after writing. Review under 26 is pending that edition. No prewriting test establishes allocation sufficiency or actual host enforcement.
