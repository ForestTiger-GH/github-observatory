# Which file classifications survive aggregation?

On one ordinary repository-day, 119 operations included 52 labeled implementation and 21 with unresolved roles. A query for the **assigned label** returns exactly 52. Requiring a resolved account of implementation work gives a subtotal of 52. The difference concerns what the labels prove.

The distinctions below apply to the measurement and reading rules of 31 December 2026. A label captures a rule's result at a particular stage. Inferring purpose, joint participation or human effort requires additional evidence.

1. Determine the three recorded coordinates.
2. Distinguish a measurement rule from a mapping at read time.
3. Test exactness under unknown classifications.
4. Recover the intersections that survive and identify what was lost.

## 1. Three coordinates for one contribution

**1.1.** Each applicable material detail carries the combination of `file_type`, `role` and `kind`. A classified unknown is a value within that coordinate. A blank coordinate outside the material grain has a different meaning. On a stock the unit is a qualifying path. An [operation](03-File-stocks-and-change-operations.md) has one primary tuple. Quantities for each side use that side's tuple. A move can carry bytes out of one role and into another while contributing one renamed occurrence to the destination.

| Coordinate | Question | Discriminating example |
| --- | --- | --- |
| `file_type` | Which configured filename category matched? | A compound archive suffix can win over its final suffix alone. |
| `role` | Which rule for functional context won? | A Python file can be documentation, automation, a test or implementation. |
| `kind` | What kind of entry or content was measured? | A text-like name can denote binary content, a symlink, an unresolved blob or a submodule reference. |

**1.2.** For file type take the lowercased final name. Try an exact configured name, then the longest matching configured prefix, then the longest matching dot suffix. Thus a configured build-file name can take priority over a conventional text suffix. A previously unseen suffix yields `other` when a dot remains after stripping leading dots. Without such a dot an unmatched name yields `unknown`. A gitlink has unknown file type. A regular file's kind comes from [content inspection](04-Text-segments-and-encoded-bytes.md). A symlink or gitlink can be identified without decoding a target.

**1.3.** A role rule can have several alternative clauses. Within a clause every supplied selector must match. Alternatives within a selector are sufficient one at a time. Repository, path, final name and file type can be tested independently. Most matching is case-insensitive. An ordinary wildcard is confined to its path segment. A double star can span segments. A protected clause requires specific repository and path selection. Matching protected rules have priority over public ones. Within a class take the highest integer priority. Several winners with the same result agree. Conflicting winning roles or no match give `unknown`.

**1.4.** In the public rules a documentation location with priority 105 defeats a test filename at 100. Changing the directory can therefore change the measured role of identical bytes. A public match does not establish whether an authorized override applied to an earlier observation. A rule for origin such as generated, vendored, imported or first-party would require a separate definition. A generated file can also be vendored. Giving generation precedence would hide that overlap.

## 2. A new interpretation or a new measurement?

**2.1.** Measurement uses path and content evidence transiently. A revised role rule can depend on a path that was never published. The stored tuple does not reconstruct that path. Reclassification then requires renewed evidence for the same scope or an alternative justified transformation of the retained values. Changes to file-type rules, role precedence, decoding, comparison or measurement limits can affect comparability. A matching graph proof establishes membership only. A matching classification digest by itself cannot establish identical content policies and limits.

**2.2.** Read-time mappings can regroup existing tuples. In this edition the language and format maps each cover 112 of 114 file types, leaving `unknown` and `other` unmapped. The 43 distinct language labels include 41 named languages, `none` for 53 types and `unknown` for `h`, `ipynb` and `lock`. The 17 format groups have no `unknown` entry. On either axis the two types without keys fall into `unknown`. A reader therefore gets one additional format bin. The language bin for `unknown` already exists. A Data selection groups `data` with `collected_data`. A provider's language bytes are a separate measurement. Portfolio sectors and overlapping projects classify repository IDs independently. A change to a reader mapping can change a historical chart with the original measurements intact.

**2.3.** The Observatory also measures a repository containing its own collected evidence. In a path-only check of the public rules over the examined tree, 1,477 observation files and the latest catalog matched the collected-data rule. The 39 descriptive history files fell into unknown. Thus the intended concept of collected evidence is broader than that particular classifier's result. The test describes the public rule on that tree. It cannot establish the effective rule used for every earlier operation. Counting all such growth as new authored work would misrepresent the source of the changes.

## 3. What can an unknown change?

**3.1.** For a question about assigned roles, keep unknown as its own class. For a question requiring resolved roles, examine each excluded nonzero or unquantified contribution. Could it satisfy the requested filters by resolving its unknown coordinates? If so, preserve the known matching subtotal and withhold the exact answer. A definite mismatch on another required coordinate can exclude it. A known zero cannot enlarge the amount.

**3.2.** The 119-operation example occurred on 12 January 2026 in one ordinary channel. The assigned counts leave 119 − 52 − 21 = 46 occurrences with other known roles. If each unknown role could resolve only within the same exhaustive operation population, and the known assignments are held fixed, the possible implementation count ranges from 52 to 73. The lower endpoint is the measured assignment. The interval describes classification uncertainty under those assumptions. It gives no probability or estimate of real purpose.

**3.3.** Across both channels of the direct daily archive, 108,465 of 226,686 operation assignments had an unknown role. This counts occurrences, including integration, to audit the classifier. It is not a measure of original work. In the ordinary channel 106,981 had unknown role only, 2,766 unknown kind only and 47 both. In integration 1,437 had unknown role only and none had both. Counting unknown role and unknown kind separately and adding them would double count the 47.

## 4. Which joint facts were lost?

**4.1.** Suppose four files comprise two Python files and two other files, with two tests and two implementation files. Both Python files could be tests or neither could be. Multiplying the marginal shares predicts one Python test only under an additional independence model. A measured joint tuple resolves the intersection. Scalar totals or separate marginals cannot.

**4.2.** Now take three documentation additions and two implementation additions in two ordinary commits on the same UTC day. Each adds a different text file of four bytes and one line. Arrange the same five files in two ways.

| History | First commit | Second commit | Mixed commits |
| --- | --- | --- | ---: |
| Separate | Three documentation | Two implementation | 0 |
| Interleaved | Two documentation and one implementation | One documentation and one implementation | 2 |

The resulting daily operation count, path count, role tuples, endpoint amounts and final tree can agree. The graph identities differ, but the membership proof cannot decode the missing per-commit attribution. A claim about commits touching each role needs a joint event-level observation and a rule for overlap. A stacked chart of operation counts does not supply that information.

**4.3.** The same loss applies to a transfer matrix between old and new categories and to distinct paths within an unrecorded subgroup. Preserve a role-based count for its stated scope. Neither file type, category participation nor text volume can establish review quality, originality, time spent, model usage or a bill.
