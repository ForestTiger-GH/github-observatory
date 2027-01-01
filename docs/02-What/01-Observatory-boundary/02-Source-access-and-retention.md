# Source access and retention of Observatory evidence

A repository can be visible to an observer while its Traffic is inaccessible. Even an authorized source read leaves separate questions about processing, retention and distribution. These distinctions protect repository participants and visitors as well as operators.

This candidate uses the December 2026 observation contract. The following inherited constraints and proposed qualifications are FIXED for this target. Each check concerns a specified act.

1. Identify the authority needed for a source or destination.
2. Separate transient material, working objects and publishable evidence.
3. Limit what a failed operation can reveal.

## 1. Grant for a specific act

**1.1.** `W-AUTHORITY` **Inherited.** The configured owner and authenticated source account must match for owner-scoped acquisition. Establish the eligible repository identity and access for the particular source. An explicitly public-only scope requires verified public eligibility. A prior sighting, an old checkpoint, a public name or a project assignment grants no additional access.

**Check.** A successful owner scan followed by a denial of Traffic can still identify a repository. It supplies neither a successful audience measurement nor proof that the repository disappeared. A different authenticated owner cannot satisfy the original request by returning a list of the same size.

**1.2.** `W-DESTINATION` **Inherited.** Source access, authority to write to the Observatory, access to protected working storage and permission to distribute a view are separate. Hosted publication uses separate write authority limited to the Observatory. A source credential cannot serve as that publication grant. Protected storage authority must cover the intended object and action.

**Check.** When a publisher loses write authority after collecting valid evidence, an authorized local candidate can still exist. Nothing about its validity grants another attempt using source authority.

## 2. What may persist

**2.1.** `W-RETENTION` **Inherited.** The archive admits bounded quantities, statuses, controls, evidence identifiers and provenance, dated and latest descriptions and the permitted audience fields. The following exclusions apply equally to a historical repair, a new observation and a public side file.

| Class | Prohibited archive content |
| --- | --- |
| Source material | Repository contents, source files, file inventories, directory trees, changed Git paths, patches and diffs |
| Participants | Git authors, emails, individual visitors, personal attribution and commit messages |
| Collaboration | Issue and pull request bodies, workflow logs and artifacts |
| Internal state | Secrets, security findings, raw source responses, protected progress and operational diagnostics |
| Resolution | Branch and reference names as observation dimensions, working pins and private comparison material |

A public repository-owned Traffic path is a narrow source-specific exception. A referrer label is admissible only as permitted public list evidence. Neither opens a route to private navigation, arbitrary URLs or Git paths. An archive source revision identifying preserved evidence has a different role from a private working pin.

**Check.** A permitted operation count can outlive processing of a rename. Retaining its pair of paths to support future distinct-path queries would breach this boundary. A popular page whose spelling resembles one of the files supplies no evidence that the file changed.

**2.2.** `W-ISOLATION` **Inherited.** Process trees and changes transiently under the authorized measurement policy. Native work must not execute source code, hooks, external difference programs or text conversion helpers. No traversal into submodules for execution or fetching external payloads follows from observing their references. Protected historical Git objects may persist in authorized working storage outside the checkout. Pending publication state and optional accepted checkpoints require distinct protected locations outside it.

**Check.** A source requesting a conversion helper receives no such execution. Where permitted decoding cannot settle the measure, retain the limitation. A count of submodule references remains possible without reading the referenced repositories.

**2.3.** `W-WORKING-LIFETIME` **Proposed.** Restrict reuse of protected objects to a still-authorized purpose, subject and lifetime. If permission or isolation is unresolved, suspend the affected reuse. Require separate authority to dispose of retained evidence. A cleanup attempt alone cannot support a claim that every copy was erased.

**Check.** A prior pin can remain technically readable after the allowed scope narrows. Exclude it from that narrower job. Reusing all existing objects would save transfer and sometimes preserve otherwise lost history. Accept that benefit only when the permitted lifetime and scope still cover the reuse. Otherwise accept the cost of fresh authorized work or a gap.

## 3. Failure information

**3.1.** `W-DIAGNOSTIC` **Inherited.** Keep raw exceptions, private paths, source pins, detailed verification material, operational state and raw payloads outside public observations and ordinary public reporting. Diagnostic access has its own recipient scope. Use only permitted information about stage, limitation, affected scope and action. Preserve unresolved causes when the observations cannot distinguish them.

**Check.** Three warnings for one date need not mean three gaps. A missing resource and an access denial can leave the same safe public category. Neither permits pasting a failing request into a public message. A permitted summary can still identify the stage and the need for authorized review.

**3.2.** `W-DIAGNOSTIC-SCOPE` **Proposed.** A diagnostic coordinate must describe the affected operation and be permitted for its recipient in combination with the other fields. If only a coarser explanation is authorized, disclose that and reserve further diagnosis for the protected scope.

**Check.** An already published ID and a real partition can concern different failures. Combining them would misdirect the operator even if neither field alone were sensitive. Always suppressing coordinates would prevent that error but lose precise recovery guidance. Prefer the narrower supported combination. When even the stage identifies a restricted subject, withhold it too.

See [the permitted release boundary](03-Release-authority-and-disclosure.md) for what a recipient can infer across outputs.
