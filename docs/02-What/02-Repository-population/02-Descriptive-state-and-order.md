# Repository descriptions, revisions and conflicting clocks

Which name should appear beside an old amount? The name on the observation, the description available by its reporting date and the label suitable for navigation today can all differ. Select by [repository ID](01-Repository-identity-and-discovery.md#1-stable-identity-and-mutable-lookup) before choosing a name.

This candidate preserves the December 2026 distinction between descriptions and membership. The common replacement decision and the treatment of later matching observations are proposals. The rules here are FIXED for the candidate.

1. Choose the evidence appropriate to a label.
2. Determine which live observations can change the description.
3. Preserve the limits of an archived description.

## 1. Three questions about a repository

**1.1.** `W-DESCRIPTION` **Inherited.** The descriptive vector for one ID contains its qualified label, description, creation instant, visibility, archive flag and fork flag. Keep the acquisition instant and its basis with the vector. A blank historical flag remains unknown. Distinguish public, private and internal visibility. A repository's own fork flag has no numerical relation to the number of copies others made.

**Check.** An archived repository with an unknown fork flag and three reported forks still has an unknown fork flag. Neither archived status nor a missing flag permits dropping the ID from an established population.

**1.2.** `W-LABEL-TIME` **Inherited.** Use the optional calendar label for the label attached to an observation. For a dated description select the latest retained change on or before that reporting date. Without such a change the dated description is unknown. Use the latest catalog for navigation in the chosen edition. None of the three proves that the repository was accessible at a different instant. A dated change records what the observer saw, without dating the underlying action.

**Check.** A sighting under a precedes the first descriptive record b. The earlier label a survives, with no dated description for that day. A later change to c permits navigation under c subject to current rights. Applying c to both earlier dates as their historical name fails the test.

**1.3.** `W-DESCRIPTION-INPUT` **Proposed.** A new live vector requires verified identity, a matching qualified label, explicit consistent visibility, creation no later than acquisition, and two Boolean flags. Allow an explicit no-description value or valid text. A missing field cannot attest removal of a prior description. Compare the retained spelling of labels and text exactly, including case. Use the same empty description for explicit null and empty text. The archive makes no finer distinction between those two. Require [authority to keep the result](../01-Observatory-boundary/02-Source-access-and-retention.md) independently.

**Check.** A project created at 00:01 and acquired at 00:03 on 2 January may appear for 1 January. A creation at 00:05 would disqualify that description. A reply omitting the description cannot clear its old text. Allowing omissions to mean empty would simplify a partial interface but could erase a real value. Reconsider if that interface guarantees the equivalence.

## 2. One decision for a live update

**2.1.** `W-DESCRIPTION-ORDER` **Proposed.** For a normal reporting date require an eligible [sighting and work set](01-Repository-identity-and-discovery.md#3-what-survives-another-attempt) and a supported acquisition after the reporting day. Withhold the live update if a later completed normal roster already includes that ID or a later dated description exists. A changed vector must be strictly newer than both the retained catalog witness and the terminal dated witness, where present. Retain the prior result on a stale input. A missing ordering basis, competing values at the same instant or already inconsistent terminal values require explicit reconciliation. Preserve the prior evidence and report the conflict. With no prior admission, an unresolved tie admits neither contender. A unique later qualified observation can settle a tied proposal against a consistent baseline. It cannot itself repair inconsistent stored views.

**Check.** Let a and b denote two labels for the same ID and let the numbers be seconds of a common UTC minute. Admit a at 10. A proposed b at 10 conflicts. Both views keep a. A later b at 11 changes both. Replay a at 10 and both stay b. Alphabetical selection would make a tie reproducible while implying a recency the clock cannot establish. An independently evidenced sequence could instead order the two responses.

**2.2.** `W-DESCRIPTION-WITNESS` **Proposed.** For an admissible later identical live vector advance the catalog acquisition clock and basis without inventing a dated change. A repeated identical witness has no effect. If a valid live description lacks any dated predecessor, establish its first dated evidence on the observed day even if the catalog already agrees. Use the most recent comparable retained witness in each replacement decision. The catalog need not give the date of the last change or the latest attempted contact.

**Check.** Admit a at 10 and again at 12. A late submission for b at 11 cannot displace a. Keeping only the first clock would save writes but allow that displacement. This proposal changes the frequency of catalog updates and may expose additional timing information. Activate it only within an explicitly authorized release scope. A protected ordering witness of equivalent durability could justify keeping that timing out of the public result.

**2.3.** `W-DESCRIPTION-PAIR` **Proposed.** After a successful live decision the latest and terminal dated vectors must agree in the same edition. A changed vector creates a point on the reporting date or revises the existing live point for that date. Retain at most one point per ID and day, including a revision back to the preceding day's value. Preserve earlier dates, calendar labels, independently admitted quantitative facts and the identity of the earlier edition. Withhold a disputed update as a unit. Report its limitation separately from the outcomes of independent measurements.

**Check.** The preceding date has a. Today b changes back to a on a later receipt. Today's point records the later a. The edition with b remains evidence of the earlier admission. Keeping an intraday journal would answer more questions but enlarge the archive and disclosure surface. It would require an explicit need and grant for that history.

## 3. Archived descriptions

**3.1.** `W-DESCRIPTION-ORIGIN` **Inherited.** A recovered dated observation retains its original reporting date, acquisition proxy and source archive commit. Keep a proxy distinct from the direct observation clock of a live record. The source commit identifies the archived evidence. It does not identify a measured repository head or prove an exact request time.

**Check.** A recovery performed in January from a December record leaves the December history with its old proxy. Giving it the January recovery time as a fresh observation would misstate both age and origin.

**3.2.** `W-DESCRIPTION-REPAIR` **Proposed.** A live change cannot replace an archived point on the same day. Compare a strictly later live day to prior proxy evidence only if the proxy precedes the new acquisition and the archived observation is known to have existed before that acquisition. A proxy by itself gives no upper bound. An archive repair may restore an evidenced missing dated change but cannot promote it to a new live observation, alter other retained points or silently change the catalog. Require consistency with the catalog at the terminal point when both exist. Preserve an explicit history gap on a conflict requiring separate correction.

**Check.** A missing December change followed by a later January change can be restored without revising January. A December proxy conflicting with an already admitted point for that day cannot displace it merely because its source was found later. Rebuilding the whole series from an earlier archive could settle a wider interval only with authority to supersede the displaced points and proof covering the later observations.

See [reporting days and evidence clocks](03-Reporting-days-and-evidence-time.md) for what the timestamps can establish.
