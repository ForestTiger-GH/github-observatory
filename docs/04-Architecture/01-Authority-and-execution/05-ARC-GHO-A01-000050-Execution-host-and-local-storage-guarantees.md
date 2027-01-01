# Execution host and local storage guarantees

A host supplies time, isolation and physical effects. The application must know which promises the host can keep before allowing a job to depend on them.

Candidate allocation · GHO / A01 · A50 · same Git edition for all references. Scope covers the hosted runner and an authorized standalone machine, with hosted-only controls where stated. Narrower conditions apply at each use.

1. Locate the decisions and their enforcement.
2. Check the input, outcome and limits of each port.
3. Follow the authorized dependencies and exclusions.
4. Test the boundary and the alternative.

## 1. ARC-GHO-A01-000050 Execution host and local storage guarantees

**1.1.** `#R01` **FIXED.** The execution environment owns attributable job events, clocks, work admission and enforced operating limits. It supplies evidence for the actual attempt and active resources. A scheduled opportunity or earlier worker state cannot stand for this evidence. Stop or refuse an unsupported operation. On a lost host report keep a possible outstanding effect unresolved.

**1.2.** `#R02` **FIXED.** The local storage and output providers own physical object identity, access isolation, exclusion and their own observed installation or transmission outcomes. Retain the required guarantees through the advertised lifetime. On expiry or provider replacement report what can still be inspected. Never imply durable recovery from temporary runner storage or successful delivery from formatting a message.

## 2. Interfaces and authority

**2.1.** `#P01` **Execution evidence.** Supply the authenticated hosted attempt start before checkout or attributable standalone startup, UTC and monotonic readings, their precision, continuity limits and observed cancellation. Reject an unbound identity or unsupported clock. A later observation cannot silently reset the origin. Apply #R01.

**2.2.** `#P02` **Local objects.** Under an authorized binding supply identity, alias and containment evidence, private access, exclusion across competing users, read-only snapshot or controlled update, read-back and disposal results. For an atomic record require recoverable old or complete new state at the promised durability boundary. A collection of files needs exclusive visibility and a separate restoration witness or an equivalent whole installation. Report unknown on loss of required proof. Apply #R02.

**2.3.** `#P03` **Controlled work.** Supply trusted runtimes, native Git in the requested format where required, restricted configuration, worker and subprocess control, capacity observations, enforceable limits, cancellation and evidence of termination. No automatic execution of measured inputs. Failure to contain a worker prevents releasing its reservation. Apply #R01.

**2.4.** `#P04` **Hosted coordination.** Supply attributed scheduled or manual entry, trigger revision, actual queue participation, cancellation and step outcomes for the bound job. Serialize participating hosted writers without cancelling the active job on another arrival. Supply no assurance about a different writer. A missing event leaves the affected fact unresolved. Apply #R01.

**2.5.** `#P05` **Hosted output.** Accept only authorized event or summary material for the actual run and permitted audience. Return the channel's own observed result. A dropped event cannot count as acknowledgment. Keep recorded output subject to its own visibility and retention terms. Apply #R02.

## 3. Direct dependencies

This role provides the stated interface. It initiates no calls to other elements in this allocation.

## 4. Invariants and challenges

**4.1.** `#I01` A proved host action has only the force and scope of the particular operation. No result from this host alone can prove a transition at another service.

**4.2.** `#V01` Under #R01 lose the monotonic origin during a restart. Withhold an unbounded continuation. Under #R02 lose a runner after the local write. A subsequent runner lacking an independent witness has no basis for reusing that local result. Check the external destination separately.

**Boundary choice.** A universal environment assumption would shorten configuration. It would also let a temporary host claim permanent custody. Qualify each required guarantee per operation. Merge host profiles only when lifetime, control and failure evidence coincide.
