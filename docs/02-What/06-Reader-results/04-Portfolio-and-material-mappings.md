# Portfolio assignments and material filters

Changing a sector assignment can alter an earlier chart even if all repository measurements stay fixed. A file's measured role and an analyst's language choice have different effects on that history.

The candidate inherits the separation between measurement and grouping. The mapping profile and selector decisions below are FIXED for the candidate. Treat the owner's assignments by stable ID as versioned inputs to a reading.

1. Select sectors, projects and analytical cohorts.
2. Apply one grouping edition across a comparison.
3. Translate stored types and roles into reading groups.
4. Distinguish invalid filters, empty results and unresolved material.

## 1. Portfolio assignments

**1.1.** `W-PRIMARY-SECTOR` **Inherited.** Apply one primary sector per ID at read time. Explicit placement in Others counts as assigned. An ID absent from the mapping or with no selected sector falls into Others and remains marked unassigned. Preserve the difference between absent entry and unset sector in the assignment evidence. A display label cannot replace the ID. Every portfolio profile must declare `others` last in sector display order. The reference profile has the following sector order.

| Key | Sector |
| --- | --- |
| platforms | Platforms & Systems |
| intelligent_architecture_infrastructure | Intelligent Architecture & Infrastructure |
| cognitive_engineering | Cognitive Engineering |
| data | Data |
| business | Business |
| trading | Trading |
| others | Others |

**Check.** With three explicit Others and two unassigned entries, Others has five members. An explicit assignment count of five is incorrect. A sector total includes all five selected contributors exactly once. Reordering two other sectors can be valid. Moving Others first violates the display contract even with the same five IDs.

**1.2.** `W-COHORT-UNION` **Inherited.** Select the union of requested `sectors`. Select the union of requested projects and analytical cohorts in `cohorts`. Intersect these restrictions with one another and the [selected IDs](01-Repository-profiles-and-selection.md#2-expected-subjects). A missing or empty group restriction selects all on its axis. Apply each distinct ID once. Membership can cross sectors and projects. Only projects receive display symbols.

| Key | Meaning |
| --- | --- |
| capital_management | Capital Management project |
| cybersecurity | Cybersecurity project |
| private | Private project, independent of the source visibility predicate |
| methodology | Methodology cohort |
| methodology_extended | Methodology Extended cohort |

**Check.** Two groups of six and four with one shared ID select nine subjects. If both groups have six views and the shared ID accounts for all six, the combined amount is six. A Business restriction applied to both groups retains only their union's Business members. No group can override a source restriction.

**1.3.** `W-VIEW-CANDIDACY` **Proposed.** Keep material views distinct from membership. The cognitive_knowledge_bases view needs identified qualifying knowledge material within its declared candidates. The documentation_knowledge_production view needs observed qualifying documentation or knowledge changes. The programming view needs measured implementation or otherwise explicitly qualified executable material. Require a defined correspondence between these questions and actual measurements. Without it give only the candidate set and the specific directly measured quantities. No generic knowledge or productivity score.

**Check.** A repository containing a documentation contribution and a generated file can enter a documentation selection. Its total file volume does not become knowledge produced. Promoting all candidate activity to qualifying evidence would simplify the view but erase its distinction from an ordinary group query.

## 2. Grouping editions

**2.1.** `W-MAPPING-EDITION` **Inherited.** Apply the current selected repository, language and format assignments to every queried date. Changing these assignments alone requires no new collection. Keep the actual [measurement edition](../03-Measured-quantities/09-Material-classification-and-comparability.md#4-measurement-and-reading-editions) separate. A path-dependent change of measured role cannot be inferred from a new portfolio assignment.

**Check.** Moving one member with seven events from Business to Trading removes seven from the former and adds seven to the latter under a common new mapping. The overall total is unchanged. An additional project membership changes neither primary assignment.

**2.2.** `W-MAPPING-INPUT` **Proposed.** Require a coherent authorized mapping edition with one entry per declared ID, one or no assigned sector per entry, valid sector references, distinct known project references, unique selector keys and explicit analytical cohort member sets. An assignment can refer to an ID outside the selected population without adding an observation. Require exact key spelling. Reject unknown names, bare strings supplied as collections, conflicting rules and invalid references. Require unique nonempty labels within the sectors, within their chart labels and across projects and analytical cohorts. Require distinct, nonempty material view labels within their own set. Use the same edition for every dependent result in a common reading. Hold reads using a defective selector or membership mapping. A purely graphical defect blocks its dependent displays without discrediting independently established membership or underlying evidence. Without the membership input do not reconstruct the selected groups from display names.

**Check.** A selector spelled `Private` cannot silently become the key `private`. To reproduce an older chart use its assignments. To assert the assignment then in force for each historical date requires dated decisions. File modification times alone cannot establish those dates. A common mapping loses that temporal question but prevents undocumented reclassification within a comparison.

## 3. Material reading profile

**3.1.** `W-READ-MAPPINGS` **Proposed.** For the reference profile map each recorded file type to exactly one language and format group using this table. A type without an entry has unknown for the missing assignment. The label none is an assigned absence of a language. The label unknown preserves uncertainty. Neither label repairs the stored [type, role and kind](../03-Measured-quantities/09-Material-classification-and-comparability.md#1-one-assignment-per-contribution). Use the exact spelling shown. A later owner-supplied profile has its own identity and must preserve single assignment or explicit fallback. The table covers reading behavior for types as stored, without supplying a new filename classifier.

| File types | Language | Format group |
| --- | --- | --- |
| bash, sh | Bash | Source Code |
| bat, cmd | Batchfile | Source Code |
| c | C | Source Code |
| cs | C# | Source Code |
| cc, cpp, hpp | C++ | Source Code |
| cmake | CMake | Build |
| css | CSS | Source Code |
| pyx | Cython | Source Code |
| dockerfile | Dockerfile | Build |
| go | Go | Source Code |
| htm, html | HTML | Web Markup |
| .editorconfig, cfg, ini | INI | Structured Text |
| json, jsonl, ndjson | JSON | Structured Data |
| jsx | JSX | Source Code |
| java | Java | Source Code |
| cjs, js, mjs | JavaScript | Source Code |
| jl | Julia | Source Code |
| kt | Kotlin | Source Code |
| lua | Lua | Source Code |
| makefile | Makefile | Build |
| markdown, md | Markdown | Documents |
| php | PHP | Source Code |
| pl | Perl | Source Code |
| ps1, psm1 | PowerShell | Source Code |
| py, pyi | Python | Source Code |
| r | R | Source Code |
| rb | Ruby | Source Code |
| rs | Rust | Source Code |
| scss | SCSS | Source Code |
| sql | SQL | Source Code |
| svg | SVG | Images |
| swift | Swift | Source Code |
| toml | TOML | Structured Text |
| tsx | TSX | Source Code |
| tex | TeX | Documents |
| ts | TypeScript | Source Code |
| wasm | WebAssembly | Executables |
| xml | XML | Structured Data |
| yaml, yml | YAML | Structured Text |
| zsh | Zsh | Source Code |
| 7z, gz, rar, tar, tar.bz2, tar.gz, tar.xz, tgz, zip | none | Archives |
| mp3, wav | none | Audio |
| .gitattributes, .gitignore, dotenv, requirements | none | Configuration |
| db, sqlite, sqlite3 | none | Databases |
| epub, log, pdf, txt | none | Documents |
| dll, dylib, exe, so | none | Executables |
| bmp, gif, ico, jpeg, jpg, png, tif, tiff, webp | none | Images |
| doc, docx, odt, ppt, pptx | none | Office Documents |
| ods, xls, xlsb, xlsm, xlsx | none | Spreadsheets |
| arrow, csv, dbf, feather, parquet, tsv | none | Tabular Data |
| mp4, webm | none | Video |
| rst | reStructuredText | Documents |
| ipynb | unknown | Notebooks |
| h | unknown | Source Code |
| lock | unknown | Structured Text |

**Check.** A file of type h belongs to Source Code with unknown language. A CSV belongs to Tabular Data with language none. Counting unknown once preserves the total. Grouping by name suffix again could contradict the recorded special type and would require paths that the archive does not retain. Reopen the mapping when the reading vocabulary changes.

**3.2.** `W-ROLE-GROUP` **Inherited.** For `role_group` use Data for data and collected_data. Other roles keep their assigned names. Select provider language bytes separately by the exact `item` label of [the provider map](../03-Measured-quantities/02-Provider-state-and-language-coverage.md#4-a-complete-map-can-be-empty). No provider language follows from this table.

**Check.** If the two contributing roles have 2,291 and 1,468 files, Data has 3,759. A request for the single role data has 2,291. A query for Python file counts and one for the provider's Python bytes have different units, populations and proof requirements.

## 4. Which contributions match?

**4.1.** `W-FILTER-VALIDITY` **Proposed.** Accept one nonempty literal per selected axis. A material measure takes file_type, role, kind, language, format_group and role_group. Require values within the declared vocabulary for the reading and stored editions. Reject a combination impossible under those vocabularies and mappings. Intersect all specified predicates. A redundant implied label preserves the narrower tuple control. Provider language and rolling selectors use only their own valid item grammar and literal spelling. Other measures have no dimension filters. Reject an unknown axis, control character, incompatible selector or extraneous filter. Preserve a reason for refusal before looking for a numerical answer.

**Check.** Python and py agree. Python and csv conflict. The lowercase language python is invalid for this controlled profile. A well-formed provider item python is instead a literal lookup, distinct from Python. For a valid but absent type within a complete material population a zero can be supported. A free-text controlled filter would simplify entry but turn misspellings into apparent measurements.

**4.2.** `W-RESOLVED-READ` **Proposed.** Default to assigned material. For `require_resolved` require a material predicate over specified resolved categories. Reject a request that also explicitly selects unknown on a required axis. Keep the assigned subtotal where supported. Apply [the unresolved intersection test](../03-Measured-quantities/09-Material-classification-and-comparability.md#5-what-can-be-resolved) to each potentially contributing joint fact, including a limitation without a number. Where the requested coordinate is unknown, consider only resolutions compatible with its other known coordinates and the stated mapping dependencies. A confirmed zero in a potentially matching unresolved cell cannot increase an amount. Absence of a supplied amount is a different case. No inferred zero where a nonzero unresolved match remains possible.

**Check.** An unknown role on a known nonmatching type cannot affect a py selection. Two unresolved axes on the same seven occurrences can add at most seven occurrences to a compatible selection. Discarding all unresolved contributions would answer the assigned question but could understate a resolved group. Reopen when a permitted measurement establishes the missing assignments.
