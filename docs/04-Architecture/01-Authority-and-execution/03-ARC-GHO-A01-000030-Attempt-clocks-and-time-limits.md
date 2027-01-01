# Attempt clocks and time limits

An acquisition that crosses midnight can lose eligibility for an older date without changing which closed day the job was asked to measure.

Candidate allocation · GHO / A01 · A30 · same Git edition for all references. Scope covers hosted and standalone execution, dated observations and use of prior evidence. Narrower conditions apply at each use.

1. Locate the decisions and their enforcement.
2. Check the input, outcome and limits of each port.
3. Follow the authorized dependencies and exclusions.
4. Test the boundary and the alternative.

## 1. ARC-GHO-A01-000030 Attempt clocks and time limits

**1.1.** `#R01` **FIXED.** Decides and enforces [H-START-WITNESS](../../03-How/01-Run-control/03-Attempt-time-and-receipt-order.md#1-identify-the-start), [H-NORMAL-DAY](../../03-How/01-Run-control/03-Attempt-time-and-receipt-order.md#2-freeze-the-day). The attempt clock binds a witnessed start to an attempt, job, trigger and verified opportunity where applicable. It fixes the UTC target for normal work. A worker restart retains the binding. A new job attempt requires another origin. No other unit can select a target based on a convenient checkout or completion time.

**1.2.** `#R02` **FIXED.** Decides and enforces [H-RECEIPT-ORDER](../../03-How/01-Run-control/03-Attempt-time-and-receipt-order.md#3-admit-a-clock), [H-TIME-ROUTE](../../03-How/01-Run-control/03-Attempt-time-and-receipt-order.md#4-route-time-by-meaning). The time qualifier separates source, event, check, reconstruction and issue facts. Bind an input to its subject and original precision. Test order before reducing precision, preserve the approved clock basis and return a limit for ties or group bounds. The party making the dependent decision rejects unsupported order.

**1.3.** `#R03` **FIXED.** Decides and enforces [H-DEADLINES](../../03-How/01-Run-control/05-Execution-bounds-and-replay-order.md#1-time-that-survives-a-restart). The deadline controller owns the diminishing allowance including reserves and nested caps. Keep UTC ends and elapsed origin through the controlled attempt. Return the earlier effective stop at every admission and remain able to interrupt work at that stop. Loss of elapsed evidence closes the affected interval until a safe remaining bound is proved.

## 2. Interfaces and authority

**2.1.** `#P01` **Attempt origin.** Accept a bound mode and actual start evidence for the attempt. Return the immutable origin and applicable target, or refuse a conflict. An offline question about the past takes the edition and requested dates as inputs and acquires no simulated live start. Apply #R01.

**2.2.** `#P02` **Time evidence.** Accept an identified event, clock basis, original instant or justified range and required ordering witnesses. Return a qualified instant, bound or failure with precision and subject. A later identity check cannot supply the receipt. An issue time alone cannot supply an observation. Apply #R02.

**2.3.** `#P03` **Remaining time.** On a bound active operation take the governing profile, established parent ends and required reserves. Give the worker its limiting end and safe remaining duration including zero. Use fresh host evidence on restart, on actual send and after waiting. A worker must enforce the limit through completion and report any possible outstanding effect. Apply #R03.

## 3. Direct dependencies

| From | To | Relation | When |
| --- | --- | --- | --- |
| #R01 | [A50#P01](05-ARC-GHO-A01-000050-Execution-host-and-local-storage-guarantees.md#2-interfaces-and-authority) | requires attributable origin | new or recovered execution |
| #R02 | [A50#P01](05-ARC-GHO-A01-000050-Execution-host-and-local-storage-guarantees.md#2-interfaces-and-authority) | requires time witness | live local receipt or check |
| #R03 | [A50#P01](05-ARC-GHO-A01-000050-Execution-host-and-local-storage-guarantees.md#2-interfaces-and-authority) | requires elapsed and wall evidence | active execution and restart |
| #R03 | [A50#P03](05-ARC-GHO-A01-000050-Execution-host-and-local-storage-guarantees.md#2-interfaces-and-authority) | requires enforceable stop | bounded host work |
| #R01 | [A320#R01](../06-System-composition/01-ARC-GHO-A01-000320-Invocation-routing-and-composition-of-effects.md#1-arc-gho-a01-000320-invocation-routing-and-composition-of-effects) | requires actual invocation and normal inputs | binding the start and target |

## 4. Invariants and challenges

**4.1.** `#I01` A receipt can change the admissible earlier window. It cannot advance the target or lengthen an established deadline.

**4.2.** `#V01` Exercise #R01 and #R02 on 15 January with target 14. A receipt one second before the 16th admits examination of 1 January. At midnight that day is too old. Exercise #R03 with 600 seconds of normal source time remaining at its origin, leaving 540 for heavy work. A restart after 500 leaves at most 40 heavy seconds.

**Boundary choice.** Recording just the target and a single end saves state. It cannot decide ordering inside one stored second or recover elapsed use after a wall adjustment. Permit a shared time witness only where it proves each required boundary and precision.
