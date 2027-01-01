# Guarded reference change and retry limit

Which exact change can become visible on the branch? Both an evidence update and a report release have a single reference transition. Each needs its own complete domain proof.

Candidate design · GHO / A01 · L290 · [L290 dependencies](06-Dependencies-for-L280-to-L310.md#2-l290) at this Git edition.

1. Apply the decision and its distinguishing checks.
2. Handle the exchanges and their limits.
3. Test the invariant and the alternative.

## 1. LLD-GHO-A01-000290 Guarded reference change and retry limit

**1.1.** `#R01` **FIXED.** Serialize the operation under its protected identity. Resolve the last possible handoff first. Check the actual reference and time against the intended existing main and parent B. A proved empty change with current satisfaction records that observation and ends without a child. Otherwise construct one isolated child C with sole parent B. Compare every path, byte, mode, type, deletion, inherited object and exposed commit detail to the allowed result. Bind C durably. Require time, grant, output clearance and receiver guarantees before any exposure, including transfers visible before the advance. Persist possible submission before handing off. Any unresolved interruption there requires inquiry.

After movement before submission or definitive refusal with no outstanding effect, settle current need. If still needed require a compatible actual advance, unspent allowance, remaining time and original admissible inputs. Durably consume the one allowance for this original package before changing base. Bind new parent and result and require renewed validation, receipts and child. On a second movement stop. A fresh process, new commit ID or regenerated picture cannot reset the count. A refusal at the same base needs diagnosis.

`#V01` **Check.** After B advances to D, consume the allowance then crash. Recover the durable choice on D. If D has advanced again, return the remaining need without preparing another reapplication. A lost first send at B instead requires settlement before evaluating any such change.

**1.2.** `#R02` **FIXED.** At the act of advancing require the bound operation on the same existing resource, current value exactly B, a verified forward step to C and all delegated lifetime, authority and visibility conditions. Require continuity against substitution and invalidating movement. A trusted continuous forward-only policy with the exact current-value guard suffices. Without that coverage withhold the operation. Only the indivisible reference advance exposes the child as a new edition. Return a conclusive transition record bound to this operation or distinguish proved refusal from missing proof.

`#V02` **Check.** Two proposals pass the initial read at B. Serialize their receiver checks on the actual update. At most one different child wins. With a possible B to D to B return and no continuity evidence, neither is eligible on the two B readings alone.

## 2. Exchanges and failure

**2.1.** `#P01` **Request.** Take kind, protected attempt, B, exact child or proved empty result, domain verdict, authority and limits. Return withheld, rejected, witnessed or pending with the exact binding.

**2.2.** `#P02` **Consume allowance.** Under exclusion read original history and latest movement proof. Return the one recorded new binding or stop. On uncertain local persistence inspect before continuing.

**2.3.** `#P03` **Receive.** Check the whole conditional transition at commitment. Report separate earlier visibility and actual effect. Timeout after transfer leaves possible execution.

## 3. Invariant and alternative

**3.1.** `#I01` The receiver enforces the expected transition. The guard enforces which child and which attempt can reach it. Neither a queue nor two observations supply the other's guarantee.

**3.2.** A shared writer queue alone would avoid the cost of renewed validation. It cannot cover a nonparticipant or unauthorized replacement. Use serialization as the movement guarantee only with proof that it fences every writer and preserves the same receiver conditions through commitment.
