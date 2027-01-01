# Enforcing access and separating working storage

A successful read proves that data reached a process. It leaves three decisions open. May the process reuse that input, put its result in the archive and deliver a new view to a particular audience?

These candidate controls apply to the December 2026 collector, repairs, offline calculations and delivery. The host supplies current grants, identity evidence and storage protection. Missing proof closes the affected operation.

1. Match rights to the actual act and destination.
2. Keep source processing separate from retained evidence.
3. Recover after interruption or loss of authority.
4. Test what a recipient can actually learn.

## 1. Rights at the point of use

**1.1.** `H-ACT-GRANT` **FIXED.** Realize [W-AUTHORITY](../../02-What/01-Observatory-boundary/02-Source-access-and-retention.md#1-grant-for-a-specific-act) and [W-DESTINATION](../../02-What/01-Observatory-boundary/02-Source-access-and-retention.md#1-grant-for-a-specific-act) at entry, before a protected read, before reuse and immediately before each effect. Start with the mode from [H-ENTRY](01-Invocation-and-result-routing.md#1-select-the-work). Match the actor, resource, action, purpose, scope, validity period and destination against a current grant. For an owner read, use the authorized source credential supplied through `OBSERVATORY_TOKEN` to establish account identity before discovery. Check the configured owner, the chosen repository and the particular endpoint independently. Under explicit public-only historical selection require positive public eligibility and a public access path even if a wider credential is available.

Pass only the authority needed for this operation. Give a hosted evidence publisher separate write access restricted to the Observatory destination. Supply a protected progress client with its own object and operation grant. Pass a reader an approved edition without source credentials. Bind a delivery grant to the actual audience and material. Permission to start the job is insufficient in each case.

On rejection or doubt stop that operation. Preserve the distinction between refusal, missing evidence and a prior effect awaiting reconciliation. Do not retry under a broader identity. A unified worker could complete more stages during a control outage but could expose a right to publish to a source reader. Only equivalent enforceable separation of acts could justify shared execution.

**Check.** The observer authenticates and sees ID 11 but cannot read its Traffic. Keep the eligible sighting. Do not infer zero. Now let all the reads succeed but revoke the destination grant just before submission. The candidate can survive within its protected lifetime. There is no authorized write. Restoring that grant still requires a fresh check of the destination and current evidence.

## 2. Source work and admissible outputs

**2.1.** `H-WORK-ROOTS` **FIXED.** Realize [W-ISOLATION](../../02-What/01-Observatory-boundary/02-Source-access-and-retention.md#2-what-may-persist) before first use of a workspace. Apply [H-ACT-GRANT](02-Authority-and-workspace-isolation.md#1-rights-at-the-point-of-use) separately to each location. Resolve the actual checkout, candidate pair, native object workspace, pending publication state and accepted checkpoint locations. Use `--state-root` for pending publication and `--checkpoint-root` for accepted records when enabled. Never use a checkpoint without publication state. Give historical work a protected `--workspace` outside the checkout. Keep private stores and temporary sources outside both the checkout and publishable tree. Require disjoint pending and accepted roots. Use a protected job-specific directory with access limited to the authorized operator or host account.

Check actual object identity and containment including redirects, links and preexisting aliases. Reject overlap between sensitive and publishable storage and any unproved isolation. Bind each subsequent access to the checked location or repeat the check under exclusion of competing path changes. On a changed binding stop use and isolate the affected work. A separate path string alone is cheap but cannot rule out two names for one file. Reconsider per-access checks only under a host guarantee that the binding cannot change.

Run native work over the permitted objects without executing measured code, hooks, external diff, conversion filters or text helpers. Use controlled executable, configuration and working roots. Inspect references and pointer text as data. Never follow them into a submodule checkout or an external content fetch. If the host cannot enforce this, withhold native work and classify the isolation failure.

**Check.** Two different roots that converge on the same protected directory fail separation. A source tree that asks for an external text converter receives no execution. A bounded internal decoder can still qualify the text. An undecodable file can still contribute independently proved bytes.

**2.2.** `H-OUTPUT-FILTER` **FIXED.** Realize [W-RETENTION](../../02-What/01-Observatory-boundary/02-Source-access-and-retention.md#2-what-may-persist) for each output, including an error return or a side file. Apply [W-EVIDENCE](../../02-What/01-Observatory-boundary/01-Observatory-purpose-and-evidence-products.md#2-four-products-of-an-observation) and [W-DERIVATION](../../02-What/01-Observatory-boundary/01-Observatory-purpose-and-evidence-products.md#2-four-products-of-an-observation) to the archive. Build each output from permitted typed facts for that destination, with provenance and size checks. Inspect the final encoded payload. Reject an unknown field, a permitted field carrying the wrong meaning or a free-form substitute. Initialize summaries from approved facts. Removing selected fragments of a raw input costs less to extend but misses unrecognized additions. Require a reviewed destination contract before adding a new field.

| Class | Allowed route | Stop condition |
| --- | --- | --- |
| Evidence | Bounded quantities, IDs, units, statuses, support, clocks, permitted descriptions and audience observations in the designated public forms | No analytics, source inventory, file content, trees, changed paths, patches, author identifiers, messages, collaboration bodies, personal attribution, workflow outputs or internal findings |
| Audience exception | Only qualified public repository-owned Traffic paths and eligible public referrer labels in their source roles | No private navigation, arbitrary URL, individual visitor or Git path inferred from a page |
| Protected continuity | Minimum authorized source objects in historical storage and scoped working pins, comparison evidence, verification results and pending or accepted progress in their own stores | No general raw payload log, archive mirror of the monitored projects or public pins, branches, credentials or diagnostic state |
| Report | Recipient-specific bounded outcome and remaining action | No raw failure, secrets or covert attachment. A public observation cannot serve as a diagnostic channel. |

**Check.** A verified operation may contribute one move after both names have left transient use. Its path pair may not accompany the count. A permitted preserved Observatory revision identifies old evidence. It does not license a public measured-source pin.

## 3. Interruption and retirement

**3.1.** `H-WORK-LIFETIME` **FIXED.** Realize [W-WORKING-LIFETIME](../../02-What/01-Observatory-boundary/02-Source-access-and-retention.md#2-what-may-persist) on completion, cancellation, recovery and change of scope. Use [H-WORK-ROOTS](02-Authority-and-workspace-isolation.md#2-source-work-and-admissible-outputs) to identify controlled copies. Stop new readers and writers, settle or isolate outstanding work, close transient access, and perform authorized cleanup of transient copies. Retain the minimum still-permitted evidence of any potentially completed effects. Bind a retained object to purpose, subject, protection and expiry. The operator checks these again on resume. A pending candidate requires its protected proof. Missing proof can leave a local candidate unusable even where remote reconciliation is still necessary.

If protection, authority or cleanup is uncertain, fence the affected location from reuse and report unresolved residue to its authorized custodian. Separate authorized removal of temporary work from disposal of retained observations. Record what was actually checked or removed. No claim about unknown copies follows. Keeping every working object could permit later remeasurement but would exceed some lifetimes. Extend retention only under an applicable grant, including the continuing cost of isolation.

**Check.** A worker loses access after reading a tree and before completing its comparison. Do not credit partial work from that location without renewed authority and proof. If an earlier submission may have reached the destination, the operator still needs a destination-side check. Deleting the temporary object cannot settle the submission.

## 4. Exposure after combination

**4.1.** `H-RECIPIENT-TEST` **FIXED.** Realize [W-REDISTRIBUTION](../../02-What/01-Observatory-boundary/03-Release-authority-and-disclosure.md#1-access-changes-during-or-after-observation), [W-COMBINED-RELEASE](../../02-What/01-Observatory-boundary/03-Release-authority-and-disclosure.md#2-exposure-across-views), [W-PAYLOAD](../../02-What/01-Observatory-boundary/03-Release-authority-and-disclosure.md#2-exposure-across-views) and [W-EXTENSION](../../02-What/01-Observatory-boundary/03-Release-authority-and-disclosure.md#3-extension-of-scope) before making any new projection available. Apply [H-ACT-GRANT](02-Authority-and-workspace-isolation.md#1-rights-at-the-point-of-use) to the recipient, surface and proposed effect. For retained navigation require current authority and positive matching public identity and visibility. An offline reader without adequate current evidence withholds the new distribution. Do not fetch a fresh identity merely to serve an offline read. Prior availability authorizes no change of the old terms.

1. Identify delivered values and associations across files, hidden rows, labels, accessible alternatives, legends, link targets, downloads, summaries and diagnostics. Remove unauthorized material at the producer. Client-side hiding delivers it.
2. Include related editions and answers available to that audience. Align keys, time, populations, support and units before deriving constraints. For disjoint additive counts intersect the possible nonnegative assignments satisfying all totals, known contributions, exclusions and bounds. A protected value shared by all assignments is revealed. Check protected membership, labels and associations as well. Ambiguity of one amount alone gives no clearance.
3. On contradiction, unsupported model or unresolved exposure, hold the affected release. Try a permitted narrower projection, identify its changed scope and repeat the entire test including the other surviving facts. Recheck at delivery on any change of inputs, audience or authorization. If a prior disclosure is discovered, stop further exposure and refer it to the responsible custodian. Removal cannot establish that knowledge was withdrawn.

A per-file check suffices only for independently authorized material whose combinations are also cleared. The joint test costs analysis and may reduce detail. A new measurement, public explorer, telemetry, additional distribution surface or new use of restricted content goes to the maintainer for a separate decision. No such extension is active.

**Check.** A recipient knows three disjoint contributions total 17. Publishing 12 for the first two reveals the third as 5. A lower bound of 12 on that sum permits 0 through 5. A lower bound of 17 reveals zero even under a partial label. Suppress the offending detail including its invisible copy. Do not create a measured zero. For distinct audiences the same union sizes 17 and 12 instead allow the third set to have 5 through 17 members.
