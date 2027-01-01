# Coverage, partial amounts and independent totals

A control reporting one measured endpoint out of two can accompany zero, nine or a million inserted lines. One half of the endpoints gives no fraction of all inserted lines. Before reducing values, identify the control's population, unit and relation to the amount.

This candidate inherits the December 2026 evidence statuses and grain boundaries. The required proof for new evidence is FIXED for the candidate.

1. Distinguish a measurement from a control count.
2. Determine which control applies to a particular fact.
3. Reconcile amounts at one grain.
4. Protect a known subtotal during storage.

## 1. Amount and scope

**1.1.** `W-EVIDENCE-STATUS` **Inherited.** Interpret status in the named [measurement population](../03-Measured-quantities/01-Measurement-keys-and-reductions.md). A form can be complete as a representation while its underlying measurement is limited. An absent observation supplies no positive evidence of an attempt, a cause or an exclusion.

| Status | Meaning | Numeric use |
| --- | --- | --- |
| complete | Established for the defined scope | Admitted amount including zero where applicable |
| partial | A subset or part remains unresolved | Known subtotal including an evidenced zero, or no number |
| unavailable | An applicable observation was attempted without obtaining it | No amount |
| not_observed | Work or verification is missing, including deferred work | No amount |
| not_applicable | Outside this measurement population | No amount, excluded from its applicable count |

**Check.** An expired opportunity, a denial and a deferred comparison can all leave no value. Replacing them by not_applicable removes owed observations from the denominator. A complete empty returned top list supplies a measured item count of zero without establishing zero traffic for an absent label.

**1.2.** `W-COVERAGE-UNITS` **Inherited.** A counted control's value is its established measured count. Its optional expected field is the known count of units to cover in that same population. Both are nonnegative integers. A supplied measured count cannot exceed a known denominator. Complete coverage with an expected count requires the equal measured count. A blank expected field contains no denominator. A status-only control has neither number. Neither an ordinary amount nor a form can carry an expected count.

**Check.** Of two eligible destinations, none measured gives 0/2 without a line subtotal. One measured with zero lines gives 1/2 and subtotal zero. Both measured at zero give 2/2 and exact zero. A failed operation with only a known denominator of two can leave the measured count blank. No one of these controls measures coverage in lines.

**1.3.** `W-COVERAGE-PROOF` **Proposed.** Require the measured subset to be established for every new subtotal. Require evidence of exhaustiveness as well as consistent counts for completeness. If a count is known, retain it unless the exact applicable form reconstructs it. Preserve an unknown denominator when enumeration is incomplete. Report the reason for an unresolved measurement when established and admissible. Keep unmeasured units distinct from any members measured at zero. No result follows from a guessed distribution over missing units.

**Check.** Two endpoint reads of the same first endpoint cannot settle 2/2. Evidence of all occurrences and a failed size can settle a file count while leaving bytes partial. Reducing the proof to a ratio would cost less but lose identity and scope. Equivalent source evidence can replace individual inspection only if it establishes the same coverage.

## 2. Scope ownership

**2.1.** `W-FACT-SUPPORT` **Inherited.** Apply the direct control at its declared grain. Discovery, current history, measured daily pairs, provider lists and material detail need their corresponding support. Resolve commit acquisition against the matching channel proof when present. A standalone quantity with no direct control needs its own status and evidence. A blank status on eligible detail can inherit only a measured status. A blank clock on dependent detail can inherit a supported parent clock. Explicit clocks and source bounds must agree with the governing observation. A missing status is never a general default of complete.

**Check.** The two members of a views pair may use the same parent instant. An explicit different instant on one member defeats the pair. A complete four-counter vector with four explicit values, their own complete statuses and one common acquisition can establish its common control even if the historical form omitted that control. Three such values alone cannot establish the fourth.

**2.2.** `W-TUPLE-EXCEPTION` **Inherited.** A material control with a full tuple expresses a narrower exception within its common control, for the same ID, date, source and any channel. Require both controls. For that tuple use the narrower support. For a wider selection preserve every relevant limitation. A complete common population cannot include an unresolved applicable part. No amount is supported by an unmeasured or inapplicable enclosing scope. Never infer the status of an unmentioned tuple from a neighboring exception.

**Check.** A partial file control covers 60 of 100 paths. A complete exception supports 15 for one exact tuple. A matching role alone can include other tuples among the unresolved 40. An exact 15 for the role requires additional evidence excluding them.

**2.3.** `W-EVIDENCE-COHERENCE` **Proposed.** For new acquisitions require one unambiguous applicable control and effective clock per dependent fact. Require a common control for a declared controlled population, including a partial counter vector. Where a narrower control applies, require compatible identity, units and clock with the common scope. An explicitly complete subobservation can remain complete under an incomplete parent. A complete aggregate still needs every relevant contribution or an independent exact total. Reject incompatible status, unexplained omission or contradiction for the affected evidence before replacement.

**Check.** A later, complete text tuple from another acquisition cannot repair a partial earlier vector by being appended as its exception. Independent observations with the same clock can still refer to different trees. Permitting an unproved union would improve apparent coverage. A verified common basis and a new authorized combined measurement could instead establish one enclosing population.

## 3. Grain and consistency

**3.1.** `W-INDEPENDENT-TOTAL` **Inherited.** One material quantity for the ID and any channel may have an independent scalar with blank material coordinates and its own explicit status. It cannot duplicate a complete material population. When numeric detail coexists, require a complete scalar at least as large as the subtotal, with incomplete common detail. Use the independent amount for its own unfiltered question and the applicable detail for a material question. No proportional allocation, addition of both answers or transfer of the independent clock to detail.

**Check.** A complete total of 100 and partial detail adding to 60 can establish 100 files and at least 60 classified contributions. Reporting 160 is double counting. A scalar of 59 conflicts. A scalar of 60 alone cannot identify any category. A partial independent scalar without detail can supply only its own known subtotal.

**3.2.** `W-POPULATION-BALANCE` **Proposed.** Reconcile each supplied count with what it counts. Preserve distinct positive IDs under discovery, admitted list items, the two commit channels, paths and types within one tree, file operation classes and their before and after endpoint populations. Require equalities where both sides are exhaustive and the corresponding bounds on supported nonnegative subsets. For a complete tree its entries equal files plus directories plus gitlinks, with symlinks a subset of files. Within a complete channel distinct primary paths cannot exceed occurrences. Use the [operation definition](../03-Measured-quantities/07-File-operations-and-endpoint-counts.md) for a copy or type change.

**Check.** Five files including two links, one directory and one gitlink reconcile seven entries. Counting the links again gives nine and fails. Two changes to the same primary path can yield one distinct path. A check of the total alone would miss either a switched endpoint or a repeated member. Where coverage of one side is missing, preserve the limited result in place of a false equality.

## 4. Preservation under re-encoding

**4.1.** `W-SUBTOTAL-RETENTION` **Inherited.** Preserve every positive quantity, independent measurement and known subtotal under incomplete coverage, including a measured zero. Preserve the status, support, reason where admitted, measured count, known denominator, scope and effective acquisition. Use only a defined [compact interpretation](03-Sparse-amounts-and-empty-channels.md) for an omitted value.

**Check.** One measured zero plus nine and four lines gives a subtotal of 13 when the zero covers only one of two endpoints. Dropping that zero changes the number of suppliers. Changing its coverage to complete changes the force of the answer even though 13 stays the same.
