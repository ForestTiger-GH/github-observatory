# Material classification, uncertainty and comparability

A file named like a test can serve as documentation. A file with an implementation suffix can be binary. Keep the assigned type, role and kind together to answer questions about their intersection.

This candidate inherits the December 2026 three coordinates. The concrete public policy below and its expanded treatment of the Observatory's own descriptive history are FIXED proposals. These selections define the candidate population. They do not relabel earlier observations.

1. Determine the meaning of the recorded tuple.
2. Select a filename category.
3. Identify the winning role.
4. Distinguish reclassification from regrouping.
5. Recognize which intersections the archive preserves.

## 1. One assignment per contribution

**1.1.** `W-MATERIAL-TRIPLE` **Inherited.** Use one joint `file_type`, `role` and `kind` for each material detail. Resolve them for the tracked path, the primary operation endpoint or the applicable comparison side. Type describes the name. Role describes the selected functional context. Kind is text, binary, unknown, symlink or gitlink. Identify links without following them. Use [content evidence](08-Text-eligibility-and-edit-units.md) for a regular file. A gitlink has unknown type and is outside blob stock.

**Check.** A text file moves unchanged from tests to documentation. The operation has the destination tuple. Its before bytes still belong to tests, its after bytes to documentation. A blank tuple on a qualifying overall scalar expresses no material assignment. Three unknown coordinates express an actual assigned bucket.

## 2. File type

**2.1.** `W-FILE-TYPE` **Proposed.** For matching only, read each raw segment as UTF-8. Treat every byte outside a valid sequence as its own opaque symbol, distinct from all Unicode code points and all other byte values. Use default Unicode 15.0 lowercase over each segment without normalization or locale tailoring, leaving opaque symbols unchanged. Use the lowercased final name. Prefer an exact name, then the longest matching prefix, then the longest matching dot suffix. A configured suffix requires a preceding dot. For a remaining name, strip leading dots for this test alone. If any dot remains assign `other`, otherwise `unknown`. Do not infer the meaning of an unresolved type from a submitted role.

| Name or prefix | Assigned type |
| --- | --- |
| .editorconfig, .gitattributes, .gitignore | Corresponding exact lowercased name including the leading dot |
| .env and prefix .env. | dotenv |
| cmakelists.txt | cmake |
| dockerfile and prefix dockerfile. | dockerfile |
| gnumakefile, makefile | makefile |
| requirements.txt | requirements |

The allowed suffixes name their own types.

```text
7z arrow bash bat bmp c cc cfg cjs cmd cpp cs css csv db dbf dll doc docx dylib
epub exe feather gif go gz h hpp htm html ico ini ipynb java jl jpeg jpg js json jsonl
jsx kt lock log lua markdown md mjs mp3 mp4 ndjson ods odt parquet pdf php pl png ppt pptx
ps1 psm1 py pyi pyx r rar rb rs rst scss sh so sql sqlite sqlite3 svg swift tar tar.bz2
tar.gz tar.xz tex tgz tif tiff toml ts tsv tsx txt wasm wav webm webp xls xlsb xlsm xlsx xml
yaml yml zip zsh
```

**Check.** `A.TAR.GZ` gives tar.gz, `requirements.txt` gives requirements and `Dockerfile.py` gives dockerfile. Two names ending in `.PY` after different undecodable bytes have the same type py and remain two paths. An unmatched `.hidden` gives unknown and `a.zz11` gives other. Taking only the final suffix would simplify matching but collapse compound archives and special names. Change the vocabulary only with an explicit interpretation of affected historical buckets.

## 3. Role selection

**3.1.** `W-ROLE-RESOLUTION` **Proposed.** Each rule has a distinct identity, a nonnegative integer priority, an output role and one or more alternative clauses. Within a clause all supplied selectors must match. Within each selector one alternative suffices. Selectors concern exact repository IDs, whole path patterns, final name patterns and already selected file types. Require a nonempty selection and known categories. Use lowercase comparisons of paths and names unless case sensitivity is expressly selected. Preserve the exact path for [identity](06-Tracked-paths-and-blob-volumes.md#1-tree-coverage) and path-specific decoding.

A matching character is one code point or one opaque symbol. Apply the same case convention to both pattern and input. A single star matches zero or more characters within one segment, a question mark one character and a bracket class one member of its set, with leading exclamation for negation. A range uses increasing code point order. Opaque symbols are outside positive Unicode classes. A double star as a complete path segment spans zero or more segments. Match the whole path or name. A protected clause requires a specific repository selection and path restriction. An authorized protected match takes precedence over public matches. Within that class take the highest priority. If all winners agree, use their role. Conflicting highest roles or no match give `unknown`. A malformed policy cannot support a new assignment.

**Check.** Two equally ranked winners returning tests and research yield unknown even if tests appears first. A lower-priority protected clause for that repository and path can supersede both public rules. First-match evaluation would make order significant without resolving disagreement. Reconsider only under an explicitly ordered policy.

**3.2.** `W-PUBLIC-ROLES` **Proposed.** Use the following public role selections. A comma separates alternatives. Each role and priority pair identifies one rule. Rows sharing that pair give alternative clauses. A column with a dash is unrestricted. A path is relative to the repository root. Only the collected_data row requires the Observatory's own stable ID.

| Priority | Role | Path pattern | Name pattern or type condition |
| ---: | --- | --- | --- |
| 200 | collected_data | `observations/**/*.csv`, `metadata/repositories.csv`, `metadata/history/**/*.csv` | — |
| 120 | documentation | — | `readme*`, `license*`, `licence*`, `copying*`, `changelog*`, `contributing*` |
| 120 | configuration | — | `.gitignore`, `.gitattributes`, `.env`, `.env.*`, `.editorconfig`, `pyproject.toml`, `package.json`, `requirements*.txt`, `cargo.toml` |
| 120 | build | — | `dockerfile`, `dockerfile.*`, `makefile`, `makefile.*`, `gnumakefile`, `cmakelists.txt` |
| 105 | documentation | `docs/**`, `documentation/**` | — |
| 100 | tests | `**/tests/**`, `**/test/**` | — |
| 100 | tests | — | `test_*.py`, `*_test.py`, `*.test.js`, `*.spec.ts` |
| 95 | specification | `spec/**`, `specs/**`, `**/schemas/**`, `contracts/**` | — |
| 95 | specification | — | `*.schema.json` |
| 90 | research | `**/research/**`, `_mw/**` | — |
| 85 | knowledge | `knowledge/**`, `knowledge-base/**`, `methodology/**` | — |
| 80 | data | `data/**`, `datasets/**`, `reports/**`, `corpus/**` | — |
| 80 | automation | `.github/workflows/**`, `automation/**`, `scripts/**` | — |
| 80 | build | `build/**`, `packaging/**`, `deploy/**` | — |
| 75 | configuration | `config/**`, `configuration/**` | — |
| 60 | implementation | `src/**`, `lib/**`, `app/**`, `applications/**`, `packages/**` | File type in the set below |
| 50 | assets | `assets/**`, `images/**`, `media/**` | — |

The implementation types are the following subset of the suffix vocabulary.

```text
bash bat c cc cjs cmd cpp cs css go h hpp ipynb java jl js jsx kt lua mjs php pl ps1
psm1 py pyi pyx r rb rs scss sh sql swift ts tsx zsh
```

The role vocabulary consists of the roles above plus `other` and `unknown`. A selected other is a separate result from a failure to select a role.

**Check.** Absent an override, `docs/test_a.py` is documentation, `src/test_a.py` is tests, `src/a.py` is implementation and `scripts/a.py` is automation. A descriptive change CSV in the Observatory's own history is collected data. A file at the same path under another ID receives no automatic collected-data role. Limiting the special rule to observations and the latest catalog would preserve the older classification but split two forms of the same collected evidence. Change the boundary if descriptive history becomes separately authored material.

## 4. Measurement and reading editions

**4.1.** `W-CLASSIFICATION-EDITION` **Inherited.** Identify the effective file-type, role and decoding rules for measurement and protect any authorized overrides. A measurement rule change can require new evidence. A read-time language, format, role group or portfolio mapping can reinterpret the stored tuples without changing their measurements. Identify that reading edition separately. Keep the provider's language classification distinct.

**Check.** Moving one stored type into another language group can change an old chart without a new source read. Adding a path-dependent exception cannot in general be applied to an old aggregate lacking the paths. An unchanged commit count cannot recover that missing information.

**4.2.** `W-MATERIAL-COMPARABILITY` **Proposed.** Establish compatibility of the effective policies before claiming a like-for-like comparison or reusing measurements. Include source identity, entry and pairing semantics, classification, decoding, text alignment and enabled options. Account for different resource limits through the achieved coverage. Unknown historical settings do not establish equivalence. Preserve the earlier assignment under its own qualification. Reassign only with fresh measurement or a proved transformation of all affected contributions.

**Check.** An earlier unknown bucket can contain both historical description files and unrelated paths. Reallocating the entire bucket to collected data would misclassify the latter. Retaining every original path would permit a more flexible replay but violate the evidence boundary. A sufficient aggregate crosswalk could permit a specific translation if it proved the split without recovering the paths.

## 5. What can be resolved

**5.1.** `W-MATERIAL-INTERSECTION` **Inherited.** An assigned count can be exact with some unknown classifications. For a question about resolved material, withhold an exact result when a nonzero or unquantified unresolved contribution could meet the filter. A definite mismatch on another required coordinate can exclude it. A known zero cannot enlarge the answer. Count each joint contribution once, even when two coordinates are unknown.

**Check.** With 52 implementation operations, 21 unresolved roles and 46 other known roles, exactly 52 are assigned implementation. If all 21 could qualify and the known assignments stand, the resolved amount is between 52 and 73. Two commits sharing five operations, three documentation and two implementation, may have zero or two mixed commits with the same daily tuple totals. No per-commit split, individual effort or cost follows.
