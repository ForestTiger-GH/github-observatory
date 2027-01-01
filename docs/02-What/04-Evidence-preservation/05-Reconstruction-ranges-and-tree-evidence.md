# Reconstruction intervals, tree identity and evidence strength

An interval can fill a date with no calendar file. The same interval can also extend a correction to a date no one meant to change. Check the effective dates, the subject and the strength of the evidence together.

This candidate inherits the December 2026 interval subjects and tree comparison boundary. The resolutions of conflicting intervals, partial coverage and changes of method are FIXED proposals.

1. Establish what an interval supports.
2. Resolve overlaps and preserve the unaffected edges.
3. Identify the tree being compared.
4. Distinguish an improvement from an exchange of partial results.
5. Apply the result to reconstructed and observed stock.

## 1. Inclusive coverage

**1.1.** `W-RANGE-SUBJECT` **Inherited.** A complete coverage.reconstructed_range identifies one repository and item. Its clock uses git_reconstruction. Its calendar partition is the inclusive end date. Include both ends even across year boundaries. The record is independent of discovery. It carries no amount. Resolve these four items separately.

| Item | Supported meaning | Additional evidence needed |
| --- | --- | --- |
| history | Empty event census in both channels | Separate evidence for file activity |
| flow | Empty census and empty file flow in both channels | Applicable measurement settings for optional quantities |
| stock_reachable | Confirmed reconstructed reachability over the interval | Eligible reachable state block |
| stock_tree | Confirmed reconstructed tree state including its limitations | Eligible tree block, any attached proof and limitation |

**Check.** With only a flow interval ending on 2 January and beginning on 30 December, 31 December can have zero commits and zero operations with no file for that date. It supplies neither observed file stock nor a daily Traffic answer. An implicit owner total still needs the applicable roster.

**1.2.** `W-RANGE-PRECEDENCE` **Inherited.** Explicit daily census evidence displaces the empty interval inference for that date, including its file implications. A reconstructed state interval requires the applicable [whole vector](04-State-vectors-and-dated-confirmations.md#2-individual-confirmation) for each date. A direct state block keeps its acquisition. An explicit valid confirmation supplies its own clock. A compatible covering range can support the unchanged vector on the other covered dates. A range cannot turn a limited measurement into a complete one.

**Check.** An interval gives empty flow on days 1 through 3. A direct census on day 2 reports one ordinary event and no measured flow. Ordinary operations are zero, unknown and zero. Substituting a zero direct census on day 2 still requires its own flow evidence.

## 2. Corrections and overlap

**2.1.** `W-RANGE-COMPATIBILITY` **Proposed.** Require a consistent supported answer for every intersection. For new evidence leave no unresolved competing intervals of the same item on a date. Equal content permits shared support with the latest applicable qualifying verification, keeping the original measurement clock separate. A later time alone does not settle contradictory contents, tree evidence, limitations or membership. Require an admissible replacement decision. Otherwise withhold the disputed interval answer, report the conflict and preserve the prior valid edition. A compatible history-only interval cannot weaken separately supported empty flow.

**Check.** Two tree proofs in the same namespace differ over 1 January at equal instants. Reversing the file order cannot select the winner. Two overlapping empty flow statements with compatible evidence count once. Always selecting the later record would reduce ambiguity in ordinary updates but permit an unrelated assertion to erase evidence. Reconsider for a source with an authoritative supersession sequence.

**2.2.** `W-RANGE-DOMAIN` **Inherited.** An authorized replacement changes only its effective dates, subjects, sources and families. Preserve disjoint surviving fragments with their original proofs, limitations and clocks. Restore anchors necessary to keep later supported amounts. An actual withdrawal without other applicable evidence leaves a gap. A fresh acquisition giving the same number is a different claim from preservation of the old one.

**Check.** Withdraw 29 February from 27 February through 2 March in a leap year. Retain the old evidence for 27–28 February and 1–2 March, including any needed March anchor. If the operation instead covers 2 March only, introducing a previously absent zero on 1 March fails even when 2 March is correct.

**2.3.** `W-RANGE-TIME` **Proposed.** A range confirming an earlier anchor gives the interval's qualifying check time. Preserve both the acquisition of the underlying vector and the time of that check. A new range must not claim verification of a later acquisition it could not have examined. For a held older interval with an independently established equivalent later anchor, retain the interval time as the old supporting check only. Without that independent relation withhold the range-dependent answer. Do not treat a later materialization as a fresh source check.

**Check.** A January check cannot verify a different measurement first made in February. If a February correction merely reinstates January's known vector at a later file position, January's own evidence can still apply. Taking the maximum timestamp alone makes both cases look equally recent. A single time suffices only when acquisition and verification coincide for the same evidence.

## 3. Identity and intrinsic limits

**3.1.** `W-TREE-PROOF` **Inherited.** Compare a reconstructed stock_tree basis only in its repository scope. Of its 64 hexadecimal characters the first 16 name the comparison namespace and the last 48 identify the tree there. Equal valid proofs in that namespace support the same tree. Different tree values there establish change. A missing proof or a different namespace leaves the comparison unresolved. The value is independent of the Git object format and of the file measurement rules. Reachability has separate evidence.

**Check.** Changing only the namespace cannot establish a changed tree. Replacing a tree within one namespace can leave the file count unchanged. Two different commits with one tree can have different reachable counts.

**3.2.** `W-ENCODING-LIMIT` **Inherited.** A keyed reconstructed tree range can retain unsupported_encoding only when all other tree measurements are settled and the only remaining text limitation is an unsupported encoding. Apply the reason to the incomplete common tree text control. Its remaining amount can be a subtotal. The range can confirm that limited state. Keep retryable operational failures separate.

**Check.** A file with known size, inspected under the applicable decoding rule and still undecodable can leave an intrinsic limitation. A failed fetch, missing size, timeout or disabled text is insufficient grounds for that explanation. A complete tree shape alone cannot settle text.

## 4. A common comparison for repeated Git measurements

**4.1.** `W-COVERAGE-EXTENSION` **Proposed.** For the same proved population and [compatible measurement edition](../03-Measured-quantities/09-Material-classification-and-comparability.md#4-measurement-and-reading-editions), require the new result to preserve each established observation at its grain, including the identity of measured units, their contribution, controlled exceptions and proved exclusions. Require consistent common amounts and retain every known denominator or a proved refinement of a previously uncertain population. A complete new measurement under the same rules covers the earlier subset if it includes its units and reconciles their contributions. An inapplicable scope requires its own grounds. It cannot replace a measured zero by status rank.

**Check.** For four eligible insertions let the old measured set be A and B. A new set B, C and D covers more units but loses A. It cannot qualify as an extension. A, B and C with the same prior contributions can. Using the coverage fraction alone is cheaper. It would be sufficient for nested sets with fixed ordering and a verified common prefix.

**4.2.** `W-COVERAGE-DECISION` **Proposed.** With identical proved measurements retain the original amounts and acquisition, recording only a separately admissible confirmation. With a proved strict extension admit the new coherent result and its clock. A strict extension adds established measurements, a newly determined denominator, a proved exclusion or closure of a previously uncertain scope, without losing any established support. With weaker or incomparable work retain the older result. A conflicting contribution under identical conditions requires explicit reconciliation. Never add two partial measurements with unproved overlap. Without the required proof, keep the old evidence and report the new limitation. A failed attempt cannot itself refresh a measurement.

**Check.** Three of four endpoints with six known lines followed by one of four with two lines retains the earlier subtotal. Equal subtotals with different measured endpoints cannot establish equality. Discarding partial observations until complete would simplify comparison but lose the only known contribution when no further acquisition is possible.

## 5. Stock replacement

**5.1.** `W-TREE-REPLACEMENT` **Inherited.** A verified different reconstructed tree admits its own valid vector with its actual coverage. A weaker measurement of the same tree cannot displace the stronger one. When tree identity is unresolved and coverage regresses, retain the old acquisition and clock without new confirmation. Protect the rest of the [dated evidence](04-State-vectors-and-dated-confirmations.md#5-effect-of-an-earlier-correction).

**Check.** On an unchanged tree the fall from 2/3 measured files to 1/3 cannot replace the original vector. On a proved different tree the 1/3 can describe the new tree. Nothing authorizes carrying the other two files across that change.

**5.2.** `W-STOCK-SELECTION` **Proposed.** For a new date apply the source-specific admission without demanding continuity with a preceding day. For repeated observed Git stock on the same reporting date retain the first established pin per repository. Complete missing work or improve coverage on that pin only. Keep the two Git stock families separate. A fresh observed head can establish a later day. It cannot become a retroactive reconstruction of that acquisition.

For a reconstructed date require a verified eligible selection under the plan. With the same proved tree apply the common comparison to the whole tree vector. With identity unresolved, permit a new independently verified complete replacement only if all required scopes are settled and no previously established answer loses support. Bind it as a new acquisition and leave the old comparison unresolved. Otherwise preserve the old result without renewed confirmation. A changed reconstructed reachability value requires the independently verified new ancestry. If the selected state is proved absent, withdraw affected reconstructed support without inventing a zero. Withhold the withdrawn vector even under a last-known policy. An independently surviving earlier vector can answer a question about its own date under the [carry rule](04-State-vectors-and-dated-confirmations.md#4-a-gap-after-confirmation). An unproved absence changes nothing.

**Check.** A second observed head with more measured files cannot fill the missing text of the first. A newly proved historical absence of any eligible state can remove previously reconstructed stock without removing observed stock. Always taking the latest live head simplifies retries but allows a day to mix several populations. Revisit if multiple named intraday populations become a supported question.

**5.3.** `W-METHOD-CHANGE` **Proposed.** A changed measurement definition requires a separately authorized remeasurement scope and an identified interpretation of both editions. Do not present it as a coverage improvement on the old basis. Without demonstrated compatibility or a decision authorizing specific losses, preserve previously supported measurements. A valid intrinsic limitation can qualify the new basis. It cannot by itself authorize degradation, excuse a failed read or release unrelated evidence.

**Check.** A new decoder can move an unknown blob to text and change the measured denominator on the same tree. A new classification policy can move a path between roles with no byte change. Replacing both old results silently would obscure the cause of the revision. An exact proved mapping preserving all affected readings could avoid full remeasurement.
