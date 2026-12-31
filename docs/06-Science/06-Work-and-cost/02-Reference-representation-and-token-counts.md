# What must be represented before a change can be priced?

A reference procedure asks what a defined description of a Git transformation would cost at a stated API tariff. It can be evaluated without submitting a request. The December 2026 archive supplies some of the necessary quantities. It does not contain enough information to recover an exact reference charge for all changes.

1. Allocate each token to a single purpose.
2. Choose a representation for each operation.
3. Test field boundaries, context reuse and request splitting.
4. Calculate and challenge a five-component example.

## 1. Five purposes, one allocation

**1.1.** A logical work package can correspond to one [selected ordinary commit](01-Observed-work-and-attribution.md#2-start-from-the-selected-graph). A package can require several reference requests. The following proposed decomposition assigns each charged token to one component **within its direction and price class**.

| Code | Component | Included representation |
| --- | --- | --- |
| P | Production | Output for inserted text, including replacement segments |
| R | Revision | Input for removed or replaced portions of the supplied source |
| C | Context | Input for the remainder of that source and explicitly selected supporting context |
| S | Structure | Input or output for operation names, paths, coordinates, modes and delimiters |
| O | Organization | Input instructions, package framing and output completion, excluding operation syntax |

**1.2.** When full source is supplied, R + C covers that source once. Charging the full source again as C duplicates R. Counting net growth as P loses a replacement of equal length. Charging changed paths again on top of S adds no new representation. Repeated instructions count again only when actually repeated in the specified reference requests. Leave shared terms unallocated across roles or distribute them once by an explicit rule.

**1.3.** Sum across these components to recover each charge class for a request. Price that request in its own band. Summing the allocated component charges must then equal the total request charge before rounding. A token can be both an input cache read and a revision token. Those are two coordinates of the same charge.

## 2. What needs representation?

**2.1.** Use observed operations at their measured comparison basis. A deterministic representation can distinguish the following cases.

| Operation | Structural fields | Payload choice |
| --- | --- | --- |
| Create | Kind and destination | Eligible new text as production |
| Modify | Path, operation and coordinates | Inserted output and selected old context split into revision and remainder |
| Delete | Source path and operation | Whole removed text for review or path alone under a declared alternative |
| Exact rename | Source and destination | Structure alone can express unchanged content |
| Exact copy | Source and destination | A reference can avoid generating the full duplicate |
| Type or mode change | Path and both entry states | Apply the selected endpoint eligibility, with no assumed new text |
| Unresolved | Known structural information and uncertainty | Qualify coverage or explicitly exclude with the affected scope |

**2.2.** Five hundred renames can have no inserted text and still require substantial path descriptions. A flat per-file surcharge loses path length and operation type. A move with edits observed as a deletion and creation remains those two operations for this representation. Changing the pairing model would change the reference itself.

**2.3.** Two modifications adding 1,000 characters each can touch files of 5 KB and 500 KB. A full-source reference distinguishes them by supplying eligible prior text, at the risk of overcounting local needs and missing cross-file dependencies. A windowed reference bounds context but requires deterministic boundaries, overlap handling and an explicit choice of additional dependencies. Supplying an endpoint once per operation can cost more than sharing it once per package. A shared reference needs a stable way to refer to the shared input.

## 3. Why characters cannot identify a request

**3.1.** Consider a deliberately simple tokenizer. Scan left to right, consuming two successive lowercase a characters as one token when possible, and one code point otherwise. Four a characters followed by a line feed require three tokens. Alternating a and b twice followed by a line feed requires five. The line and code-point counts, even the byte lengths in UTF-8, agree. This counterexample establishes ambiguity. It predicts no particular commercial tokenizer.

**3.2.** A field ending in a and the next beginning in a can jointly cost one token at that boundary, separately two. For a concatenated representation, tokenize the final string once and assign each crossing token by a deterministic convention, for instance to the field of its first byte. For separately encoded fields count their own encodings and all framing. The two procedures describe different objects. A measured ratio for one language or file kind cannot substitute universally.

**3.3.** Reproducibility requires the graph, selected transformations, operation and material eligibility, ordering, encoding and normalization, serialization, tokenizer version, boundary attribution, context reuse, request partition and cache policy. Check **final** lengths including instructions, repeated context and completion after every split. A deterministic partition can pack ordered whole operations until the next would exceed an applicable capacity, with a stated split or refusal for a single oversized operation. A different partition can change the [price band](03-Request-pricing-and-effective-dates.md) even at identical token totals.

**3.4.** Counts of changed lines, characters, full bytes, operations and commits do not encode the strings, path lengths, context, shared references or request boundaries. Exact replay would need a separately permitted transient measurement of a specified representation or a sufficient versioned statistic for that precise question. A statistic for one tokenizer need not support another. No raw text or operation listing belongs in the observation archive.

## 4. A reference request with explicit inputs

**4.1.** Assume one short request with no cache or tools. Take the five quantities below as supplied hypothetical counts. The first price column uses illustrative ordinary input and output rates of USD 4 and 20 per million. The second uses USD 2 and 10. The last uses USD 8 and 40.

| Purpose | Direction | Tokens | USD at 4/20 | USD at 2/10 | USD at 8/40 |
| --- | --- | ---: | ---: | ---: | ---: |
| P | Output | 28,000 | 0.560 | 0.280 | 1.120 |
| R | Input | 8,000 | 0.032 | 0.016 | 0.064 |
| C | Input | 32,000 | 0.128 | 0.064 | 0.256 |
| S | Output | 2,000 | 0.040 | 0.020 | 0.080 |
| O | Input | 5,000 | 0.020 | 0.010 | 0.040 |
| Total | 45,000 input and 30,000 output | 75,000 | 0.780 | 0.390 | 1.560 |

**4.2.** The inputs describe 40,000 source tokens plus 5,000 instructions. Treating all 40,000 as C while also retaining R adds a false 8,000, or USD 0.016 at the second price. Keeping the same production while removing 20,000 retained context tokens would instead reduce that charge by USD 0.040, assuming unchanged framing and band. These are different reference procedures even at a fixed tariff.

**4.3.** At the illustrative rates, dividing the individual charges by 0.780 and rounding their percentages to two decimals gives a sum of 99.99%. Retain the unrounded amounts for reconciliation. The model establishes no provenance for the tokens and no need for the real producer to have performed these steps.
