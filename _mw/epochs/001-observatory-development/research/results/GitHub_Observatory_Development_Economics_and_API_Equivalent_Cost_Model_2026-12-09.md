# Development Economics and API-Equivalent Development Cost in GitHub Observatory

**Date:** 2026-12-09  
**Status:** Functional-semantic research result; candidate analytical model; no implementation or tariff profile adopted  
**Subject:** Observable repository work, material and token accounting, decomposable API-equivalent development cost, and portfolio visualization

This research proposes an explainable monetary representation of work performed across the repository portfolio. Its intended consumer is the Observatory dashboard: daily, weekly, monthly and cumulative monetary measurements, including repository, sector, material-role and cost-component breakdowns. The desired result is a quantity such as USD 0.78 of reference development work for a repository on a particular day, together with the underlying components that make up that amount.

The central proposal is to price a precisely defined reference representation of observed repository transformations instead of multiplying the number of characters or commits by arbitrary estimates of AI effort. The model preserves the distinction between observed Git activity, reference token accounting and actual AI usage. All proposed procedures, classification policies, tokenization rules and tariff profiles remain subject to separate approval.

## Contents

1. **Observable work and the measurement boundary** — the conceptual distinction between actual expenditure and reference cost.
2. **Existing evidence and its economic meaning** — metrics already available for constructing the model.
3. **Five components of development cost** — production, revision, context, structure and organization.
4. **An additive accounting model** — component boundaries and conditions for avoiding double counting.
5. **Reproducible reference representation of work** — the procedure for obtaining attributable token quantities.
6. **Functional and provenance breakdowns** — distinctions between code, research, data and other materials.
7. **An illustrative daily cost calculation** — a concrete example of the proposed accounting.
8. **Dashboard and portfolio representations** — cumulative, temporal, structural and repository views.
9. **Derived monetary measurements** — comprehensible ratios and their valid populations.
10. **Evidence sufficiency and implementation implications** — what exists, what must be measured and what remains unknown.
11. **Tariff profiles and time comparability** — subscription periods, API rates, context rules and constant-price views.
12. **Relationship to actual AI workload** — the limits of Git-derived valuation and the role of empirical calibration.
13. **Development Economics as an analytical direction** — the overall proposal and decision boundary.

## 1. Observable work and the measurement boundary

The proposed approach changes the principle of valuation. Instead of trying to estimate intellectual labor through arbitrary multipliers, Observatory should consider a cost model of observable repository operations.

When an AI agent works with a repository, it may perform economically distinct actions:

- inspect existing materials;
- transform and revise existing materials;
- create new text;
- manage files and repository structure;
- organize changes into coherent work packages.

Each of these actions can be represented separately in a reference accounting procedure. However, observable repository effects and actual model activity are distinct populations.

| ID | Quantity | Evidence and interpretation |
| --- | --- | --- |
| EC-01 | Actual AI consumption | Input, cached input, output, reasoning and other billable quantities from authorized usage records. Git cannot establish them. |
| EC-02 | Reference reproduction cost | The API-equivalent cost of the prescribed token representation of observed repository transformations. Reproducible under explicitly fixed accounting rules. |
| EC-03 | Modeled additional workload | Conditional allowances for reasoning, repeated reads, research, retries, intermediate attempts and other unobserved activity. Requires assumptions or calibration. |
| EC-04 | Asset value | The economic or market value of a repository or product. Neither observed production volume nor its API-equivalent cost establishes this quantity. |

EC-02 is the preferred basis for the main dashboard. It produces an interpretable monetary measure without presenting hypothetical AI consumption as a measured expense.

The reference procedure is an accounting convention, not a reconstruction of actual prompts, tool calls or intellectual work. Its determinism proves the calculation under that convention; it does not prove that the original work was performed using the same quantity of tokens.

## 2. Existing evidence and its economic meaning

Observatory already preserves substantially more evidence than the four headline dashboard indicators of commits, changed paths, changed-file endpoint bytes and clones. The following observations support the proposed model.

| ID | Evidence | Meaning | Potential accounting function |
| --- | --- | --- | --- |
| EV-01 | `commits` | Distinct reachable commits in the selected channel and date scope | Work package count |
| EV-02 | `file_change_occurrences` | File operation occurrences across commits | Structural activity and repeated operations |
| EV-03 | `unique_changed_paths` | Distinct primary paths within one repository, UTC day and channel | Breadth of work; period sums are path-days |
| EV-04 | `files_added` | File creation operations | New material and structural activity |
| EV-05 | `files_modified` | File modification operations | Existing-material transformation |
| EV-06 | `files_deleted` | File deletion operations | Material removal and structural activity |
| EV-07 | `files_renamed` | Recognized exact-content moves | Structural transformation |
| EV-08 | `files_copied` | Recognized exact-content copies | Material replication and structural activity |
| EV-09 | `files_type_changed`, `files_unknown` | Type changes and unresolved operation classes | Exceptional or separately classified structural activity |
| EV-10 | `file_bytes_before` | Full byte size of source endpoints across occurrences | Scale of existing material involved |
| EV-11 | `file_bytes_after` | Full byte size of destination endpoints across occurrences | Scale of resulting material involved |
| EV-12 | `characters_added` | Unicode code points in inserted text segments | New or replacement textual material |
| EV-13 | `characters_deleted` | Unicode code points in removed text segments | Text removed or replaced |
| EV-14 | `lines_added`, `lines_deleted` | Inserted and removed decoded LF segments | Extent of textual changes |
| EV-15 | `text_bytes_added`, `text_bytes_deleted` | Bytes of the corresponding changed text in endpoint encoding | Text change volume, distinct from full endpoint bytes |
| EV-16 | `file_type` | Material format | Tokenization and format breakdowns |
| EV-17 | `role` | Functional material classification | Kind of work represented |
| EV-18 | `kind` | Text, binary and other content/object forms | Eligibility and measurement boundary |
| EV-19 | `clones` | Archived daily clone counts | Independent replication activity |
| EV-20 | `text_characters_present`, `text_lines_present` | Absolute text stock at a selected repository state | Material stock; not cumulative production |

These quantities have different semantics. They should not be added together as though they measure independent expenditures. A commit contains file operations; file operations have endpoints; endpoint text contains both preserved and changed portions.

Ordinary commit flows and merge-first-parent integration flows are separate. A reference cost based on ordinary work should use the non-merge channel consistently; integration work, if valued, should have an explicit separate policy. UTC committer dates determine calendar attribution. Missing and partial evidence remain distinct from confirmed zero.

The existing joint material dimensions are particularly useful: one can distinguish the type of text being transformed from its functional purpose and its content kind.

## 3. Five components of development cost

### 3.1. Production Cost — creation of new material

Production Cost values the inserted textual material as a reference model output.

```text
Production Cost = Added text tokens × Output price per token
```

Examples include newly inserted implementation code, documentation, tests, research, specifications, configuration and other eligible textual material.

The number of added characters is an existing and useful approximation base. Four characters per token, however, is too coarse for a durable accounting model: Python, Russian-language Markdown, English prose, structured JSON and CSV may tokenize quite differently.

The preferred method is to tokenize the actual inserted segments with a specified model-compatible encoding. An explicitly labeled estimate using empirically verified conversion factors by material class is an alternative when exact text tokenization is unavailable.

Production is gross activity rather than net stock growth. Replacing or subsequently removing text does not erase the earlier recorded production. Conversely, an exact-content copy or move should not automatically be interpreted as a fresh generation of its full contents.

Even an exact token count measures the representation of the inserted text. It cannot establish that the text was generated by an AI agent.

### 3.2. Context Cost — processing existing material

Two transformations can produce the same quantity of new text while involving very different existing material.

| Indicator | Work A | Work B |
| --- | ---: | ---: |
| Modified files | 1 | 1 |
| Added characters | 1,000 | 1,000 |
| Full source file size | 5 KB | 500 KB |

The direct production component can be identical. The amount of existing material potentially supplied to the model differs substantially.

Observatory already measures source endpoint bytes using `file_bytes_before`. These represent the full source blob sizes across file occurrences, not the amount of context actually read by the model.

A candidate reference procedure is to supply the eligible source text of a modified file once per relevant operation, with an explicit policy for repeated use of the same endpoint within a reference work package.

```text
Source-context cost = Source text tokens × Input price per token
```

The Context component in the final additive accounting is the retained or surrounding source material after the separately attributable Revision portion has been removed from that input accounting.

This procedure does not establish that the real agent read the entire file. It defines a reproducible full-source-context reference scenario. It may omit relevant cross-file dependencies, external knowledge and repository-wide investigation; it may overstate context for localized edits.

Exact-content moves and copies should use a structural representation rather than automatically charging the full source content as model input. Whole-file deletions also require an explicit policy: a reference procedure can supply the deleted text for review, or represent a path-only deletion. The selected convention must be visible.

### 3.3. Revision Cost — processing removed and replaced material

Deleted text supplies a meaningful dimension of rework. A large refactoring may have a small or negative net growth in material while involving significant removal and production.

The removed text, however, is already part of the source file. Charging the full source input and then charging all removed text again would double count the reference context.

The reference source content should therefore be partitioned into disjoint retained and removed portions:

```text
Source material = Retained material + Removed material
Source-context cost = Context Cost + Revision Cost
```

Revision values the removed or replaced source material at the reference input rate. Production separately values the inserted replacement material at the output rate.

This is an allocation of one reference input population, not an additional multiplier for effort. If token counts are required to sum exactly, the serialization and token attribution rules must make that property true. Tokenizing separate strings and tokenizing their concatenation can yield different counts at boundaries; a defined allocation convention or deliberately separate serialized fields is required.

A further semantic distinction is essential. The current text measurement compares decoded LF segments with Git Myers zero-context differences. A change to one character within a line can register the old line as removed and the new line as inserted. The measured population is changed text segments, not keystrokes or a minimal character-level editing script.

### 3.4. Structural Cost — file and repository transformations

Structural Cost recognizes work that is poorly represented by the quantity of inserted text.

For example, renaming 500 files may involve little new textual content and yet materially transform the repository's organization.

Rather than assigning an arbitrary USD amount to each file, the model should construct a fixed tokenizable representation of actual file operations.

| ID | Operation | Reference representation |
| --- | --- | --- |
| ST-01 | Create | Operation identifier and destination path |
| ST-02 | Modify | Path, change coordinates and operation framing |
| ST-03 | Delete | Operation identifier and source path |
| ST-04 | Rename | Old path and new path |
| ST-05 | Copy | Source path and destination path |
| ST-06 | Type change | Path and explicitly represented type/mode transformation |
| ST-07 | Unknown | Unresolved operation; separate coverage or exclusion policy |

The structural representation must exclude textual payload already accounted for in Production or source content already accounted for in Context and Revision.

Its token quantity is determined by the chosen representation, including path lengths, coordinates, delimiters and operation syntax. Input and output structural elements must be distinguished and charged at their appropriate rates.

This approach uses the number and nature of operations without assuming, for example, that every modified file costs USD 0.01. Exact-content renames and copies can contribute primarily to Structural Cost. Edited moves that appear in the Git evidence as deletion and addition retain that observed classification unless the measurement policy is separately revised.

The existing count of distinct changed paths remains a measure of breadth. The cost of the structural representation should be associated with actual operation occurrences, not charged again for the same paths merely because the breadth measure is available.

### 3.5. Organization Cost — work-package organization

A commit is an observable recorded package of changes. It is not a recorded AI request, task, agent invocation or hour of labor.

The reference model may use a commit as a logical accounting package. Each package can contain a standardized instruction header, package-level framing and an output completion record. Its file operation representations are accounted for separately under Structure.

```text
Organization Cost =
    Reference package input tokens × Input price
  + Reference package output tokens × Output price
```

This introduces a meaningful relationship to commit count: many separately recorded small changes can require more reference package overhead than one combined change of the same textual size.

The representation is a declared accounting convention. Neither the number of packages nor their synthetic framing reveals how many real prompts, planning iterations or model requests occurred. Commit messages, if used at all in a transient analytical procedure, must not be persisted in the evidence archive.

The model should use concrete tokenized package representations rather than a large unexplained fixed number of tokens per commit. If the standard framing is identical, its measured token quantity can be reused as a deterministic per-package charge.

## 4. An additive accounting model

The five components form a cost decomposition rather than an index.

| Code | Component | Reference token population | Applicable price |
| --- | --- | --- | --- |
| P | Production | Inserted textual material | Output |
| R | Revision | Removed or replaced portion of reference source input | Input |
| C | Context | Remaining reference source input | Input |
| S | Structure | File operation representation, excluding payload | Input and output |
| O | Organization | Work-package framing and completion representation | Input and output |

```text
Total API-Equivalent Development Cost = P + R + C + S + O
```

For a reference request q and a cost component k, the general accounting identity is:

```text
Cost(q, k) =
    InputTokens(q, k)       × InputRate(q)
  + CachedInputTokens(q, k) × CachedInputRate(q)
  + OutputTokens(q, k)      × OutputRate(q)

Cost(q) = SUM_k Cost(q, k)
Cost(repository, UTC day) = SUM_q Cost(q)
```

InputTokens here excludes CachedInputTokens. If a tariff is expressed per million tokens, divide the corresponding products by 1,000,000.

The primary invariant is that each charged reference token is allocated once. Removed text is not charged a second time on top of full-source context; file payload is not charged as structural framing; package framing does not include file operation costs already attributed to Structure.

The same atomic reference costs should support every permitted aggregation. A repository total must equal the sum of its day-level costs for the same interval and profile. Sector totals, component totals and material-role totals must reconcile to their common accounting population, including any explicit shared or unallocated category.

A derived cost can be internally exact under its declared procedure while remaining a hypothetical value. Mathematical reproducibility and empirical attribution to actual AI usage are different properties.

## 5. Reproducible reference representation of work

The key proposal is a reference model of repository-change reproduction. The work should be expressed as a machine-readable input/output representation of the observed transformation.

```text
REFERENCE INPUT
├── Work-package instructions and framing       [O]
├── File operation descriptions                 [S]
├── Retained source context                     [C]
└── Source material being replaced or removed   [R]

REFERENCE OUTPUT
├── File operation instructions and framing     [S]
├── Newly inserted material                     [P]
└── Work-package completion record              [O]
```

A complete candidate procedure would:

1. Select the pinned reachable Git graph, relevant repositories, UTC dates and ordinary-commit channel.
2. Reconstruct the observed transformation for each commit using its appropriate source and destination trees.
3. Apply the operation, material eligibility and provenance policies.
4. Construct the reference input and output using a versioned serialization, content-selection and partitioning policy.
5. Partition oversized representations into reference requests according to deterministic limits.
6. Tokenize the resulting representations with the selected encoding and allocate tokens to non-overlapping components.
7. Apply the appropriate versioned API-equivalent tariff to each reference request.
8. Aggregate reference token quantities and monetary values by repository, day, week, month, sector and material role.
9. Preserve coverage, provenance and any unresolved components.

Actual execution of an AI model is unnecessary for this calculation. The reference request is a token-counting construct, not an instruction to submit a real API request.

### 5.1. Conditions of reproducibility

| ID | Required decision |
| --- | --- |
| RE-01 | Pinned Git evidence and canonical change channel |
| RE-02 | Exact definition of eligible content and file operations |
| RE-03 | Deterministic reference serialization and field boundaries |
| RE-04 | Versioned tokenizer and token attribution convention |
| RE-05 | Deterministic rules for reference request partitioning and context reuse |
| RE-06 | Explicit cached/uncached input policy |
| RE-07 | Versioned tariff model and per-request pricing rules |
| RE-08 | Coverage-aware aggregation and reconciliation |
| RE-09 | No persistence of raw source contents, changed paths, patches, prompts or commit messages in the observation archive |

A different investigator using the same Git evidence, encoding, reference rules and prices should obtain the same result.

Long-context thresholds must be applied at the reference-request grain where the selected tariff defines them. A day with a large total number of tokens is not automatically one long-context request. Likewise, a subscription tier does not prove that any specific API processing tier or caching configuration was used.

### 5.2. What the model proves

The model can demonstrate the observed repository transformation, the size of its standardized representation and the resulting monetary value under a declared tariff.

It cannot prove that the transformation required the reference number of tokens, that a model actually received the reference input, or that the real agent produced exactly the reference output. A small edit may follow a long investigation; a huge edit may be performed by a short deterministic script.

This boundary is the main reason to prefer a reference accounting model over a claim of actual incurred cost.

## 6. Functional and provenance breakdowns

### 6.1. Functional material roles

The existing material classification allows the cost to be presented by the functional purpose of the material, not merely by file extension.

| ID | Analytical category | Typical material |
| --- | --- | --- |
| MR-01 | Software Development | Implementation code |
| MR-02 | Testing | Test code and test materials |
| MR-03 | Research | Research documents and structured research material |
| MR-04 | Knowledge Engineering | Knowledge bases and methodological material |
| MR-05 | Documentation | Product, developer and operational documentation |
| MR-06 | Specification | Contracts, schemas and specifications |
| MR-07 | Automation | Automation scripts and orchestration |
| MR-08 | Configuration | Configuration materials |
| MR-09 | Data Processing | Data collection, generated datasets and transformations |
| MR-10 | Other / Unclassified | Other materials or unresolved functional classification |

These are candidate analytical categories, to be mapped to the existing role taxonomy without silently altering the stored material classes. Build, assets and other existing roles must remain accounted for or explicitly classified.

Cost differences should initially arise from measured tokenization density, inserted material, source context, removed material, file operations and package framing. They should not arise from arbitrary coefficients claiming that a line of Python is intrinsically more difficult than a line of research.

Material role, file type and repository sector are independent analytical axes. A research repository can contain implementation code; a platform repository can contain documentation and research.

Package-level overhead that spans several roles must either be presented as a shared/unallocated category or distributed according to an explicit allocation rule. It must not be duplicated across the participating roles.

### 6.2. Origin of material

File format does not establish how content was produced. A JSON research module can contain AI-authored text; a JSON export can be generated entirely by deterministic code.

| ID | Origin class | Proposed interpretation |
| --- | --- | --- |
| OR-01 | Confirmed directly AI-produced text | Reference token cost; actual AI attribution only to the extent independently established |
| OR-02 | Automatically collected data | Separate reference representation value; not presumed to be generated by an AI |
| OR-03 | Programmatically generated or transformed material | Separate category; do not treat output volume as direct model generation by default |
| OR-04 | Copied existing material | Structural replication representation; avoid automatic fresh-production attribution |
| OR-05 | Unestablished origin | Explicit unknown origin; reference material value remains distinguishable from AI-attributed cost |

This is particularly important for a portfolio that includes both research systems such as CYBERSECLEX and large data-oriented repositories such as Tabularium, alongside software platforms.

Excluding CSV and TSV is a useful sensitivity view but is not a reliable general-purpose origin classifier. Other formats can contain automatically generated data, and CSV can contain authored content.

The existing role and kind classifiers do not establish authorship or generation mechanism. Provenance-aware AI attribution requires additional evidence. Until such evidence exists, unknown origin must remain unknown.

It is reasonable to publish a general reference representation value for all eligible material and a separately defined subset for material with supported AI attribution. The two populations should not be conflated.

## 7. Illustrative daily cost calculation

Assume a single day of activity for AppDock. The following token quantities are hypothetical reference-accounting inputs, not measured repository results. For illustration only, use USD 4 per million input tokens and USD 20 per million output tokens.

| Component | Reference token quantity | Cost, USD | Share |
| --- | ---: | ---: | ---: |
| Production | 28,000 output | 0.560 | 71.8% |
| Revision | 8,000 input | 0.032 | 4.1% |
| Context | 32,000 input | 0.128 | 16.4% |
| Structure | 2,000 output | 0.040 | 5.1% |
| Organization | 5,000 input | 0.020 | 2.6% |
| **Total** | **75,000** | **0.780** | **100.0%** |

The example yields 45,000 input tokens and 30,000 output tokens:

```text
Input cost  = 45,000 × 4  / 1,000,000 = USD 0.180
Output cost = 30,000 × 20 / 1,000,000 = USD 0.600
Total                                  USD 0.780
```

The value is interpretable because every part has a stated meaning. Another day may have much higher reference cost primarily because of source-material processing; a third may be dominated by newly produced research.

This example does not select production tariffs or a standard framing size. The token quantities illustrate the intended output of a future formalized accounting procedure.

## 8. Dashboard and portfolio representations

The main dashboard can expose cost in absolute monetary units, with compatible temporal and structural aggregations. The design should retain the existing visual language of the Observatory dashboard: direct readable amounts, consistent sector colors, full-width time-series images and explicit coverage semantics.

| ID | Representation | Content | Principal color breakdown |
| --- | --- | --- | --- |
| CH-01 | Cumulative Development Cost | Cumulative cost of recorded work from a fixed starting date | Sectors |
| CH-02 | Monthly Development Cost | Calendar-month cost | Sectors |
| CH-03 | Weekly Development Cost | Monday-to-Sunday weekly cost | Sectors |
| CH-04 | Daily Development Cost | Daily reference cost | Sectors |
| CH-05 | Cost Composition | Time series of the five monetary components | P, R, C, S, O |
| CH-06 | Cost by Material Role | Reference cost of different material/work categories | Functional roles |
| CH-07 | Repository Development Cost | Ranked horizontal stacked bars for cumulative repository cost | P, R, C, S, O |
| CH-08 | Development Cost per Active Day | Mean cost across covered active repository-days | Repositories or sectors |

The existing calendar conventions should be retained: monthly and weekly year-to-date views, daily views over the selected recent window, and cumulative views from the specified baseline. Current partial periods must be labeled.

Three representations are particularly valuable.

**Cumulative portfolio cost.** This shows how the cumulative reference value of performed work increases over time and how much each sector contributes. It is an accumulated activity measure, not a valuation of the current stock of repositories.

**Cost composition over time.** Stacked monetary series distinguish production, revision, context, structure and organization. A shift from production-intensive work to large-scale revision or structural reorganization becomes visible.

**Cumulative cost by repository.** Horizontal stacked bars compare the repository totals while revealing the components that produced each total.

The same accounting model also supports a matrix of sectors and components:

| Sector | Production | Revision | Context | Structure | Organization | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Platforms | USD | USD | USD | USD | USD | USD |
| Architecture & Infrastructure | USD | USD | USD | USD | USD | USD |
| Cognitive Engineering | USD | USD | USD | USD | USD | USD |
| Data | USD | USD | USD | USD | USD | USD |
| Business | USD | USD | USD | USD | USD | USD |
| Trading | USD | USD | USD | USD | USD | USD |
| Others | USD | USD | USD | USD | USD | USD |

The table is a conceptual view using the sector taxonomy in force on 2026-12-09. Operational grouping should be resolved from the applicable owner-maintained taxonomy, not duplicated in the accounting engine.

A chart of cost by material role can further distinguish code, research, documentation, tests and data. Component colors should remain consistent across component charts; sector colors should remain consistent across sector charts. Each view is a different reduction of the same reference-cost population.

Known subtotals, complete zero, unavailable periods and partially covered cost components should remain visually distinct. A partially measured cumulative amount must be described as a known cumulative subtotal rather than a complete total.

## 9. Derived monetary measurements

Once the reference cost is available, additional interpretable ratios can be calculated without inventing new synthetic indices.

| ID | Metric | Definition and meaning |
| --- | --- | --- |
| DR-01 | USD / commit | Total reference cost divided by the number of relevant recorded work packages |
| DR-02 | USD / file operation | Cost per file operation occurrence |
| DR-03 | USD / changed path-day | Cost relative to breadth of work |
| DR-04 | USD / 1,000 added lines | Reference cost relative to inserted line volume, including selected associated costs |
| DR-05 | USD / active repository-day | Mean reference cost across qualifying active repository-days |
| DR-06 | USD / calendar day | Mean cost across the specified calendar period |

The numerator and denominator must refer to the same repository population, period, channel and eligible work scope. A ratio with an unavailable or zero denominator has no ordinary numerical value. Missing coverage cannot be treated as inactivity merely to calculate a mean.

An active repository-day should be defined through an explicit observed activity criterion, for example an ordinary commit or a qualifying file operation. Calendar-day and active-day costs answer different questions and should not be substituted for each other.

Cloning remains a separate replication indicator. It can be compared with the development cost, but no direct, defensible causal conversion from clone counts to AI work cost is available.

## 10. Evidence sufficiency and implementation implications

The existing infrastructure is sufficient for preliminary character-based estimates and many of the requested analytical breakdowns. It is not sufficient for an exact reference-token cost of the full five-component representation.

| ID | Required quantity | Status on 2026-12-09 |
| --- | --- | --- |
| SU-01 | Inserted characters | Available in the observation model |
| SU-02 | Removed characters | Available |
| SU-03 | Inserted and removed lines | Available |
| SU-04 | File operation occurrences and kinds | Available |
| SU-05 | Commit counts | Available |
| SU-06 | Full source and destination endpoint volume | Available as bytes |
| SU-07 | Material type, role and kind | Available |
| SU-08 | Exact inserted-text token count | Requires measurement or exact transient text recovery |
| SU-09 | Exact removed-text token count | Requires measurement or recovery |
| SU-10 | Token count of selected full source context | Requires measurement and reference-context policy |
| SU-11 | Token count of file operation representation | Requires a specified representation and transient operation details |
| SU-12 | Token count of work-package representation | Requires a specified framing and partitioning policy |
| SU-13 | Origin and AI authorship attribution | Requires independent evidence or explicit unknown class |
| SU-14 | Versioned tariff schedules and selection rules | Requires a separate analytical tariff catalog |
| SU-15 | Per-request tariff-regime assignment | Requires deterministic reference request construction or explicitly labeled simplified rates |

Full source byte volumes are not interchangeable with source text token counts. Byte counts can include binary objects and depend on encoding; tokenizer behavior depends on the text itself. Aggregated bytes and characters cannot recover exact path lengths, exact file-operation representations or per-commit context partitions.

The existing collector and reconstruction architecture can process Git content transiently while preserving aggregate evidence. If later authorized, a narrowly scoped extension could measure token-relevant primitives at an appropriate grain. Exact tokenization could also be performed in a separate read-only analytical pass over pinned Git objects.

The canonical observation layer should continue to store evidence, not rankings, cost estimates or tariff-dependent conclusions. Any added primitive measurement needs an explicit semantic contract and coverage policy. Reference cost, tariff application and charts belong to the derived analytical/read layer.

The proposal requires no immediate modification to the collector, schema, dashboard, workflows or historical observations. Before implementation, a bounded pilot should establish the minimum sufficient primitive measurements and check the computational expense of tokenization and historical replay.

## 11. Tariff profiles and time comparability

Pricing should be separated from measurement and reference-token accounting.

The owner's requested valuation convention is to use the highest agreed API-equivalent tariff corresponding to each subscription period, excluding Astra:

| ID | Attribution interval in 2026 | Candidate valuation profile |
| --- | --- | --- |
| TP-01 | Through 2026-11-21 inclusive | Plus maximum agreed eligible non-Astra API-equivalent tariff |
| TP-02 | From 2026-11-22 | Pro USD 200 maximum agreed eligible non-Astra API-equivalent tariff |

The profile change is a specified valuation boundary, not evidence that every action after that date used a particular model or speed mode. The calendar-date split should use the declared UTC convention unless a more precise transition timestamp and attribution rule are separately supplied.

Each profile needs a concrete model identity, processing/service tier, input, cached-input and output rates, applicable long-context rules, rate units, effective dates and the policy for selecting historical or fixed reference prices. Availability of a model within a ChatGPT subscription and the availability of a corresponding API tariff are separate facts.

The highest eligible tariff must be selected according to explicit criteria rather than assumed from a plan name. The model family, historical availability, service tier, and long-context pricing conditions must be verified before an operational profile is adopted. The illustrative rates in Section 7 are not that adoption.

A subscription fee is not an API usage charge. The proposed valuation applies an API-equivalent reference tariff to a standardized workload. It neither calculates the user's subscription bill nor demonstrates actual savings.

Two complementary monetary series are useful:

| ID | View | Meaning |
| --- | --- | --- |
| PV-01 | Period-specific tariff value | Uses the selected Plus/Pro valuation profiles over their respective intervals |
| PV-02 | Constant-tariff value | Uses one declared reference tariff across the entire comparison period |

PV-02 separates changes in work volume from changes in valuation prices, analogous to comparable-price statistics. A tariff change alone can increase nominal reference cost without any change in repository activity.

Long-context pricing, caching and processing tier must be applied consistently at the defined reference-request level. If a maximum-rate flat-price scenario is desired for simplicity, it must be identified as a separate pricing convention rather than a claim about actual request sizes or historical service usage.

## 12. Relationship to actual AI workload

A coefficient-based stress scenario may still have analytical value when investigating possible overall AI workload. For example, it may assign multiple input tokens and multiple output tokens to each token of visible material, or add overhead per commit.

Such a method models repeated context reads, reasoning, intermediate generations and other hidden operations. These activities are plausible, but their magnitude is not identified by the Git record. A fixed coefficient such as 20 input tokens or 8 output tokens per visible output token, or tens of thousands of tokens per commit, is a scenario assumption rather than a measured fact.

The main dashboard should therefore prioritize the observable foundation and the reproducible reference representation. Additional workload scenarios can remain separate, with their assumptions and sensitivity clearly stated.

If authorized actual usage evidence later becomes available, it can be compared to the reference cost for corresponding repository, task and time scopes. This could support empirical calibration of workload multipliers, analysis of variation by work class, and investigation of efficiency. The quality of such calibration depends on the validity of the attribution between real requests and Git-visible results.

Until that evidence exists, no defensible universal coefficient of intellectual complexity or actual AI effort can be inferred from commits, files, symbols, bytes or clone counts. There is also no finite unconditional upper bound on actual AI consumption derivable solely from the observed Git activity: unobserved attempts and work without a committed outcome may occur.

## 13. Development Economics as an analytical direction

The proposed analytical direction can be called **Development Economics**.

| Level | Name | Responsibility |
| --- | --- | --- |
| DE-01 | Material Accounting | Observe and classify produced, removed, existing and transformed digital material and recorded work packages |
| DE-02 | Token Accounting | Measure the standardized representation of the reference work using a declared tokenizer and allocation policy |
| DE-03 | Cost Accounting | Apply versioned prices and derive additive monetary breakdowns by repository, time, component, sector and material role |

The observed material evidence remains independently interpretable. Token accounting supplies a common reference unit for different textual and structural operations. Pricing converts that unit into money without redefining the source measurements.

The result could support a management-accounting-like view of digital development: cumulative work cost, structure of expenditure under a reference policy, functional breakdowns, concentration by repository and changes over time.

The preferred headline term is **API-Equivalent Development Cost**. It denotes the calculated API-equivalent cost of a specified representation of performed repository work. Accumulated reference cost is not the market value of the repository as an asset, nor is it proof of actual model expenditure.

### 13.1. Candidate decisions

| ID | Proposal | Status |
| --- | --- | --- |
| DE-D01 | Prefer observable reference accounting over unexplained effort multipliers for the main cost dashboard | Proposed |
| DE-D02 | Use Production, Revision, Context, Structure and Organization as the candidate component vocabulary | Proposed |
| DE-D03 | Require disjoint token attribution and additive reconciliation | Proposed invariant |
| DE-D04 | Use actual content tokenization where feasible; label character-based conversion as approximation | Proposed |
| DE-D05 | Treat file types and material roles as breakdowns rather than arbitrary difficulty premiums | Proposed |
| DE-D06 | Separate unknown or automated material origin from confirmed AI attribution | Proposed |
| DE-D07 | Keep tariffs independent of evidence and support constant-price comparison | Proposed |
| DE-D08 | Preserve separate ordinary and integration flows and coverage semantics | Required by existing evidence model |
| DE-D09 | Keep the collection layer free of derived monetary conclusions | Required by existing repository boundary |
| DE-D10 | Leave clone activity independent of cost accounting | Proposed |
| DE-D11 | Treat hidden workload scenarios as separate, explicitly conditional analyses | Proposed |

### 13.2. Completion and next decision boundary

This research establishes the functional-semantic model and the desired dashboard outputs. It does not adopt a concrete reference serialization, context-selection policy, tokenizer, provenance classifier, tariff schedule, request partitioning policy or implementation.

The next bounded research decision is to specify and validate the smallest sufficient reference procedure on representative creation, modification, deletion, rename, copy, generated-data and research-material cases. That work should establish which quantities are already recoverable, which primitive measurements are missing and whether the resulting component amounts are reproducible and economically interpretable.

No implementation change is authorized by this document. The observation archive, collector, reconstruction, current chart generation, taxonomy and workflows remain unchanged.
