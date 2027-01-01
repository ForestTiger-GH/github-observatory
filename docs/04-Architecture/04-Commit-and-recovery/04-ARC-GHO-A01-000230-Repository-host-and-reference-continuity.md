# Repository host and reference continuity

The repository origin supplies an authoritative reference and the point where a permitted update takes effect. A queue of cooperative writers cannot protect that point against an outside change.

Candidate allocation · GHO / A01 · A230 · same Git edition for all references. Scope covers the intended existing Observatory main reference, read at an instant or advanced by a guarded writer. Narrower conditions apply at each use.

1. Locate the decisions and their enforcement.
2. Check the input, outcome and limits of each port.
3. Follow the authorized dependencies and exclusions.
4. Test the boundary and the alternative.

## 1. ARC-GHO-A01-000230 Repository host and reference continuity

**1.1.** `#R01` **FIXED.** The origin controls authoritative reference observations and object availability. Identify the resource and observation instant. State the actual scope of supplied objects and historical evidence. A successful read does not by itself prove uninterrupted history or future absence of a delayed operation.

**1.2.** `#R02` **FIXED.** The receiver controls each indivisible update. Require the same existing reference and expected value at commitment, enforce the authorized forward advance only, and protect against invalidating movement or substitution. Enforce any condition on authority or visibility delegated to the receiver. No claim is made that every host offers these guarantees. Withhold an operation if coverage is missing.

## 2. Interfaces and authority

**2.1.** `#P01` **Inspect.** For the authorized repository and exact reference return a fresh value, available history and any trusted transition or terminal-status evidence with the applicable guarantees. Distinguish an unavailable answer from a verified absence. No submission on this interface. Apply #R01.

**2.2.** `#P02` **Advance.** For one authorized bound operation from the validated parent to its exact single child, check all required conditions at the update. A conclusive acknowledgment must identify that operation and transition. Expose the complete tree through one conditional reference change or reject. Report separately any earlier visibility of transferred objects. A lost or ambiguous response leaves the client without a verdict. Apply #R02.

## 3. Direct dependencies

This role provides the stated interface. It initiates no calls to other elements in this allocation.

## 4. Invariants and challenges

**4.1.** `#I01` Forward movement alone cannot replace the expected value. Conditions on visibility can apply before reference movement. A rejection of the latter does not prove that earlier transfer was invisible.

**4.2.** `#V01` For #R01 read B twice across an intervening replacement. The matching values do not prove identity continuity. For #R02 permit another participant to move the reference first. Refuse the stale operation and preserve the other participant's change. Test the same condition for a report.

**Boundary choice.** A sender-side read would avoid requiring a guarded host but leaves an unprotected interval. An external exclusion mechanism can substitute only with proof that it covers all competing updates, resource identity and the actual commit point.
