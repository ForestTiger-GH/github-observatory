# Text eligibility, segment counts and encoded edit bytes

One replaced letter can remove and insert a whole line. A new encoding can double the stored bytes without adding a single decoded character. These outcomes depend on three different decisions about content, lines and comparison.

This candidate inherits the December 2026 text units and comparison family. The explicit recognition and comparison conventions are FIXED for the candidate. A measurement edition identifies the rules governing the result.

1. Decide whether an endpoint can supply text.
2. Count the contents of a file.
3. Identify changed segments and their units.
4. Interpret missing, inapplicable and disabled comparisons.

## 1. Text eligibility

**1.1.** `W-DECODING` **Inherited.** Text measurement concerns eligible regular blob paths, including executable files. Use strict UTF-8 by default, UTF-16 or UTF-32 identified by a byte-order mark and other encodings only where supported by an applicable repository and path rule. Binary content, symlink payloads and gitlinks are outside text. Failure to acquire or decode an otherwise eligible blob leaves a limitation. An extension alone cannot supply text evidence.

**Check.** The same unmarked bytes can decode under an established Windows-1251 exception for one path and fail UTF-8 at another. A cached result for a blob alone would silently apply the first interpretation to the second path.

**1.2.** `W-TEXT-RECOGNITION` **Proposed.** Apply these distinctions to a complete byte sequence under the selected measurement policy.

- A leading signature in the following hexadecimal set establishes binary content. Each row gives alternative prefixes separated by a comma.

| Recognition group | Prefixes |
| --- | --- |
| Image | `89504e470d0a1a0a`, `ffd8ff`, `474946383761`, `474946383961` |
| Container and document | `504b0304`, `255044462d`, `526172211a07`, `1f8b` |
| Executable and database | `7f454c46`, `0061736d`, `53514c69746520666f726d6174203300` |

- A leading mark selects the byte order and overrides an unmarked-path exception. Give a four-byte UTF-32 mark priority over a two-byte UTF-16 mark. Recognize the UTF-8 mark as well. Without a mark the admitted exception for this edition is Windows-1251 on explicitly matched ID and exact path only. No replacement characters for decoding errors.
- A decoded NUL establishes binary content. With UTF-8 or Windows-1251 a raw NUL suffices even if decoding also fails. With other decoding failures lacking a decisive binary indicator the content kind is unknown.
- For a successful decoding without such an indicator, exclude one leading mark from the classification length N. Let C count code points 1 through 8, 11 and 14 through 31 in decimal. Select binary if 20 × C exceeds N and text otherwise. The order of the listed positive binary signatures is immaterial. This predicate classifies content for measurement. It cannot certify author intent.

**Check.** One qualifying control among twenty points stays text. One among nineteen is binary. A marked UTF-32LE letter can contain several zero bytes without any decoded NUL. A rule using only raw NUL would be cheaper but fail this case. Change recognition only against a measured alternative on the same supported encodings, with an explicit comparability boundary.

## 2. Whole-file amounts

**2.1.** `W-TEXT-STOCK` **Inherited.** Count Unicode code points in the decoded text, including a leading mark, combining characters, CR and LF. Count a line for each LF and one further segment if the stream is nonempty and does not end in LF. Preserve original bytes independently. Do not normalize characters or convert line endings. Count each qualifying path of the [selected tree](06-Tracked-paths-and-blob-volumes.md) once.

**Check.** Empty text has zero lines and points. The letter a followed by CR, LF and b has two lines and four points. Without LF it has one line and three points. A precomposed é has one code point while e with a combining acute accent has two. Both can display as one character. Text coverage counts eligible file endpoints irrespective of their lengths.

## 3. Changed segments

**3.1.** `W-TEXT-EDIT` **Inherited.** Compare eligible decoded text by Git Myers with zero context on LF segments. For removed segments report lines, code points and bytes in the original old encoding under the old tuple. For inserted segments use the corresponding new values, encoding and tuple. Include any terminators of the selected segments. A mark contributes its original bytes only when its segment is counted. An absent or definitely nontext opposite side lets the whole eligible side contribute. Keep ordinary changes and integrations separate.

**Check.** In UTF-8 replace a line containing a and LF by one containing b and LF between unchanged lines of seven bytes each. The two endpoints have 16 bytes each. Both directions report one line, two code points and two changed bytes. Removing only the final LF from an otherwise identical one-letter file instead removes two code points and inserts one.

**3.2.** `W-TEXT-ALIGNMENT` **Proposed.** Use the segment selection of native Git 2.56.1 Myers with indentation adjustment and inter-hunk context disabled as the comparison reference for this candidate. Require byte-exact comparison of the decoded streams represented in UTF-8, retaining marks, whitespace and final LF distinctions. No external conversion, filtering or path attributes may choose the matching segments. Another implementation is admissible when it preserves the resulting directional quantities and qualifications. A different matching rule requires an identified measurement change.

**Check.** Take two LF-terminated lines of lengths two and five bytes, containing a and long, and exchange them. Either of two alignments can preserve one line. The reference removes and inserts the two-byte line. Selecting the five-byte line leaves the number of segments unchanged but changes both byte counts. Requiring only a shortest edit length would allow that disagreement. A stable equivalent tie rule across implementations could replace the version-specific reference.

**3.3.** `W-TEXT-RECODING` **Inherited.** A re-encoding with identical decoded segments yields zero changed text in each direction. Keep the two [full endpoint sizes](07-File-operations-and-endpoint-counts.md#4-distinct-paths-and-both-sides-of-the-comparison) independently. An identical object used under different path-specific decodings requires comparison of the actual decoded streams before claiming zero.

**Check.** A mark, h, i and LF occupy eight bytes in UTF-16LE and sixteen in UTF-32BE. Both decode to four points and one line. Re-encoding one as the other gives zero changed segments and eight more stored bytes. Removing the mark changes the first segment.

## 4. Incomplete comparisons

**4.1.** `W-EDIT-COVERAGE` **Proposed.** Count eligible or unresolved source and destination endpoints separately. Preserve the measured count and the expected count when established. If the opposite content could contain matching text, an unknown endpoint can defeat both directional quantities. Never treat a deadline, missing blob or failed comparison as an empty difference. Keep independently established operations and sizes. An enabled comparison over a proved empty set of changes gives measured zero. For nonempty changes a side with no eligible or unresolved text is inapplicable. When text processing is disabled, both text directions remain unmeasured.

**Check.** For one text file replaced by a symlink, the whole old text is removed and inserted text is inapplicable. If the new regular file is unreadable, counting the old file as wholly removed would invent edits if it actually held identical text. A known text deletion elsewhere still contributes to a qualified subtotal. An independent proof that the new side cannot participate can restore the old-side answer.
