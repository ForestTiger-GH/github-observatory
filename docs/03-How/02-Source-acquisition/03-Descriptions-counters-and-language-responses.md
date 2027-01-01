# Separating repository descriptions, counters, push and languages

A single repository response can contain a valid push, an unusable description and only three measured counters. Validate the shared identity first. Then decide which results the response can support without borrowing from another request.

These candidate decisions cover live GitHub observations in the December 2026 profile. Preserved records keep their own basis. Measuring Git objects supplies none of these provider responses.

1. Establish the shared response and separate field failures.
2. Build the description with the correct spelling and time.
3. Distinguish a four-position vector from a push instant.
4. Qualify an entire language dictionary before looking up one label.

## 1. Qualify the envelope

**1.1.** `H-PROVIDER-REPLY` **FIXED.** Realize [W-PROVIDER-OBSERVATION](../../02-What/03-Measured-quantities/02-Provider-state-and-language-coverage.md#1-independent-acquisitions), [W-PROVIDER-VALIDITY](../../02-What/03-Measured-quantities/02-Provider-state-and-language-coverage.md#1-independent-acquisitions) and [W-PROVIDER-FIELDS](../../02-What/03-Measured-quantities/01-Measurement-keys-and-reductions.md#2-discovery-and-provider-state) on the ID released by [H-SCAN-HANDOFF](02-Discovery-pages-and-membership-proof.md#4-continue-after-a-partial-or-changed-scan). Use an authorized repository response for that ID and qualified name. Apply [H-IDENTITY-INTERVAL](01-Observer-and-repository-resolution.md#4-check-a-name-addressed-observation) to the responses relying on that binding. Validate [H-REPLY](../01-Run-control/04-Request-accounting-and-retry.md#2-response-classification) and [H-RECEIPT-ORDER](../01-Run-control/03-Attempt-time-and-receipt-order.md#3-admit-a-clock). Keep D and the actual family acquisition separate. Require unambiguous types and field occurrences. A parser must detect repeated keys before reducing an object to a dictionary. Discard dependent observations on a defective shared premise.

Split successful input into one descriptive candidate, the metadata control and four possible counters, and the reported push. Acquire the language control and its per-label bytes through their own response. These eight quantitative descriptors use observed state, one ID and D. Send the valid families with original basis and receipt to reconciliation. Report each missing family or reduced scope separately. Pass only eligible fields through [H-OUTPUT-FILTER](../01-Run-control/02-Authority-and-workspace-isolation.md#2-source-work-and-admissible-outputs).

**Check.** A wrong repository ID blocks every field relying on that response. A malformed star count blocks the counter vector but leaves an independently supported push eligible. Losing a separate language response cannot change a repository counter. Rejecting everything together is simpler and is required where identity or structure prevents isolation. It would otherwise discard unrelated observations.

## 2. Construct the descriptive candidate

**2.1.** `H-DESCRIPTIVE-INPUT` **FIXED.** Realize [W-DESCRIPTION](../../02-What/02-Repository-population/02-Descriptive-state-and-order.md#1-three-questions-about-a-repository), [W-LABEL-TIME](../../02-What/02-Repository-population/02-Descriptive-state-and-order.md#1-three-questions-about-a-repository) and [W-DESCRIPTION-INPUT](../../02-What/02-Repository-population/02-Descriptive-state-and-order.md#1-three-questions-about-a-repository) on the repository facts from [H-PROVIDER-REPLY](03-Descriptions-counters-and-language-responses.md#1-qualify-the-envelope). Apply [W-ARCHIVE-SPELLING](../../02-What/04-Evidence-preservation/01-Public-records-and-identity.md#5-stable-output). Keep the stable ID and original qualified spelling. Require explicit consistent public, private or internal visibility, Boolean archived and fork flags, and a valid creation instant at or before acquisition. Check order before any precision reduction and ensure that the retained evidence still supports it. A flag about being a fork says nothing about the fork count.

Require a present description. Map explicit null and the empty string to the empty description. Otherwise require representable Unicode text of at most 2,048 code points, excluding C0 controls except tab, carriage return and line feed. Preserve case, whitespace and line breaks. On a missing or invalid field withhold the new descriptive vector without clearing old text. A known missing old flag stays unknown. Do not copy it into a new live vector.

Carry the label on a measurement separately from the description observed at that time. The calendar label can precede the first dated description. On a dated lookup choose the last change at or before the requested day. Use the catalog only for navigation at the selected edition. Send the live vector and acquisition to the joint catalog and history decision. Never update one view independently.

**Check.** A creation at 00:01 on 2 January is possible on a response acquired at 00:03 for 1 January. A creation at 00:05 fails. A prior value under a is still labeled a even after the first description under b. Copying today's description backward would fill gaps cheaply but could invent a historical rename. Permit a dated backfill only on preserved evidence and its own authority.

## 3. Quantities in the repository response

**3.1.** `H-COUNTER-INPUT` **FIXED.** Realize [W-COUNTER-VALUES](../../02-What/03-Measured-quantities/02-Provider-state-and-language-coverage.md#2-four-counters-from-one-response) and apply [W-COUNTER-ADMISSION](../../02-What/03-Measured-quantities/02-Provider-state-and-language-coverage.md#2-four-counters-from-one-response) to one vector from [H-PROVIDER-REPLY](03-Descriptions-counters-and-language-responses.md#1-qualify-the-envelope). Use [W-PROVIDER-FIELDS#coverage_metadata](../../02-What/03-Measured-quantities/01-Measurement-keys-and-reductions.md#2-discovery-and-provider-state) for [W-PROVIDER-FIELDS#github_repository_size_kb](../../02-What/03-Measured-quantities/01-Measurement-keys-and-reductions.md#2-discovery-and-provider-state), [W-PROVIDER-FIELDS#stars](../../02-What/03-Measured-quantities/01-Measurement-keys-and-reductions.md#2-discovery-and-provider-state), [W-PROVIDER-FIELDS#forks](../../02-What/03-Measured-quantities/01-Measurement-keys-and-reductions.md#2-discovery-and-provider-state) and [W-PROVIDER-FIELDS#subscribers](../../02-What/03-Measured-quantities/01-Measurement-keys-and-reductions.md#2-discovery-and-provider-state). Inspect exactly these positions. Use the source's integer value without scaling, rounding, truth conversion or parsing numeric text.

| Input | Observation | Unit |
| --- | --- | --- |
| size | github_repository_size_kb | provider kilobytes |
| stargazers_count | stars | stars |
| forks_count | forks | forks |
| subscribers_count | subscribers | subscribers |

Absent and null mean unmeasured. Any other supplied value must be a nonnegative integer. Reject the vector on any invalid value. Carry a membership mask of the valid positions, their values and one common acquisition. Four positions support complete `coverage.metadata`, one to three support partial, none supply no measured amount. The public control has status only. Keep the supplied subset with its direct proof. A substitute watcher field cannot complete the set. Pass each response separately for repeat comparison.

**Check.** With 0 kB, 7 stars and 2 forks, missing subscribers leaves three supported readings. A standalone response giving subscribers alone cannot complete them. One complete response preserving all three can. A combined latest-value vector could answer a different question but would assert a common acquisition that never occurred.

**3.2.** `H-PUSH-INPUT` **FIXED.** Realize [W-PUSH-INSTANT](../../02-What/03-Measured-quantities/02-Provider-state-and-language-coverage.md#3-a-reported-instant) for [W-PROVIDER-FIELDS#github_pushed_at](../../02-What/03-Measured-quantities/01-Measurement-keys-and-reductions.md#2-discovery-and-provider-state). Use [H-RECEIPT-ORDER](../01-Run-control/03-Attempt-time-and-receipt-order.md#3-admit-a-clock) independently of counter completeness. Parse a present zoned push instant to UTC, require it no later than both actual response end and the retained receipt, and represent it at supported precision without altering its value. A null, missing, unzoned, future or unrepresentable push leaves no new push. No coverage control for another field supplies this proof. Hand off a valid value for first admission on that day. A later day may supply a different push despite unchanged counters.

**Check.** A push at 13:00:00 with offset +03:00 can qualify at 10:00:00 UTC. One second later cannot. A maximum over several responses could conceal a provider correction. Use such an extremum only for a separately identified analysis.

## 4. Acquire the language map

**4.1.** `H-LANGUAGE-INPUT` **FIXED.** Realize [W-LANGUAGE-INPUT](../../02-What/03-Measured-quantities/02-Provider-state-and-language-coverage.md#4-a-complete-map-can-be-empty) and [W-LANGUAGE-SCOPE](../../02-What/03-Measured-quantities/02-Provider-state-and-language-coverage.md#4-a-complete-map-can-be-empty) for [W-PROVIDER-FIELDS#coverage_github_languages](../../02-What/03-Measured-quantities/01-Measurement-keys-and-reductions.md#2-discovery-and-provider-state) and [W-PROVIDER-FIELDS#github_language_bytes](../../02-What/03-Measured-quantities/01-Measurement-keys-and-reductions.md#2-discovery-and-provider-state). Require an opening and closing [H-IDENTITY-INTERVAL](01-Observer-and-repository-resolution.md#4-check-a-name-addressed-observation) check for this separate repository languages request. Retain the data response's own receipt. A failure at either boundary prevents new map evidence.

Decode a complete dictionary while preserving every original key occurrence. Require distinct case-sensitive names of 1–100 Unicode code points with at least one non-space character. Permit alphanumerics, underscore, ordinary space and the characters `+ . # * ' / ( ) & ! $ @ , : -`. Require nonnegative integer bytes, excluding Booleans. Reject an invalid label, duplicate or invalid count as a whole-map defect. Issue one complete control counting the actual labels and one value per label. The empty dictionary establishes zero items. Keep any earlier partial map separate until a whole response proves agreement for every retained item. Preserve the first complete result for D.

**Check.** C++ at 400 and Python at 600 bytes support two labels, 1,000 bytes and 60% for Python. Repeating Python at 600 invalidates the response. A valid empty map gives zero reported Python bytes and no defined share. An unavailable map gives neither. Filling a missing label from another acquisition would improve apparent coverage but lose a coherent total. Revisit only with a common snapshot covering all parts.
