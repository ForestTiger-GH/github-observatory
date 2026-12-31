# How many lines, characters and bytes did an edit change?

Replace a single letter in a long line. The Observatory counts the entire old line as deleted and the entire new line as added. Re-encode the same decoded content from 8 to 16 bytes and both changed-text amounts can be zero. Stored size, changed text and the number of human keystrokes answer different questions.

These examples use the decoding and comparison rules of 31 December 2026. A measured character is a Unicode code point. A counted line is a segment delimited by a line feed. Neither unit has a fixed conversion to tokens or labor.

1. Establish whether the bytes support text measurement.
2. Count whole-file segments and code points.
3. Measure the changed segments on each side.
4. Distinguish a stored pointer from the size it declares.

## 1. Which bytes are text?

**1.1.** A regular blob can be text, binary or unresolved. Links and submodule references have distinct kinds. A known binary signature or a relevant NUL establishes binary content under this policy. For instance, a PNG signature is sufficient. A missing blob or a decoding error by itself leaves the kind unknown. A readable filename or a familiar extension supplies no missing content.

**1.2.** Check leading byte-order marks for UTF-32 before UTF-16, in both byte orders. A little-endian UTF-32 mark begins with the two bytes of a little-endian UTF-16 mark. The shorter match first would change the result. Recognize the UTF-8 mark as well. Without a mark use the applicable exact repository-and-path encoding exception, otherwise strict UTF-8. In this edition eight explicit exceptions select Windows-1251. They give no general rule for other files of the same type. A blob at two paths can therefore require two decoding contexts.

**1.3.** A zero byte in a multi-byte encoding may be part of an ordinary character. For valid decoding, test the decoded NUL. For UTF-8 and Windows-1251 the raw NUL also counts, including when another byte fails to decode. For valid content without a decisive binary indicator, exclude one leading encoding mark from the classification length N. Count control code points in decimal ranges 1–8, 11 and 14–31 as C. Classify as binary when 20 × C > N. One such control among 20 points stays on the text side. One among 19 crosses the boundary. This repeatable convention can still disagree with human intent.

## 2. Count a text stock

**2.1.** For a decoded text blob count every code point, including a leading mark, combining characters, carriage returns and line feeds. The classification exclusion above does not remove a code point from the measurement. Count one line per LF and one more for nonempty content without a final LF. CR alone does not split a line. Count at every [tracked blob path](03-File-stocks-and-change-operations.md).

| Example | Lines | Code points | Stored bytes |
| --- | ---: | ---: | ---: |
| Empty UTF-8 file | 0 | 0 | 0 |
| UTF-8 a followed by LF | 1 | 2 | 2 |
| UTF-8 a, CR, b | 1 | 3 | 3 |
| UTF-8 a, CR, LF, b | 2 | 4 | 4 |
| UTF-8 e followed by a combining acute accent | 1 | 2 | 3 |
| Precomposed é in UTF-8 | 1 | 1 | 2 |
| UTF-16LE mark, h, i, LF | 1 | 4 | 8 |
| UTF-32BE mark, h, i, LF | 1 | 4 | 16 |

**2.2.** The stock fields `text_lines_present` and `text_characters_present` require eligible text coverage. A file count or an exact byte size can survive a failed read. If nine one-byte files are measured and one file of 1,000,000 bytes is inaccessible, nine out of ten files have evidence while almost all the bytes lie in the remaining file. Scaling the measured text by ten ninths has no justification without a sampling model.

## 3. Count changed segments on their own sides

**3.1.** For two eligible text endpoints, compare the decoded streams by Git's Myers line comparison, with zero context and the indent heuristic off. Select the old and new ranges of the changed segments. For each range count the segments, their code points including any terminators and their byte lengths in the encoding of that endpoint. Common lines outside the ranges contribute no changed text even though their bytes remain in each full endpoint measurement.

| Direction | Fields | Attribution |
| --- | --- | --- |
| Removed | `lines_deleted`, `characters_deleted`, `text_bytes_deleted` | Original tuple and encoding |
| Inserted | `lines_added`, `characters_added`, `text_bytes_added` | Result tuple and encoding |

**3.2.** Take three UTF-8 lines containing the words “header”, “a” and “footer”, each ending in LF. Their lengths are 7, 2 and 7 bytes. Replace “a” by “b”. Each full endpoint has 16 bytes. One deleted line and one added line each have two code points and two bytes. Repeat with “c” replacing “b”. Over both operations this gives 32 full bytes on each side, four changed bytes on each side and two lines in each direction. The final file still occupies 16 bytes.

**3.3.** With the two marked encodings in the table above the streams decode identically. A conversion between them can change the stored size by eight bytes with zero changed segments. A mode-only change can also have zero text change. Removing a final LF, however, changes the terminal segment. Different comparison policies can select different matching lines in repetitive content. Compare edit counts only under a compatible policy.

**3.4.** A known absent or nontext opposite side lets the entire eligible text side contribute. An unknown opposite side can prevent both answers. If the second side might contain the same text, counting the entire first side as removed would invent a change. Disabled text, an inapplicable side, an incomplete comparison and a measured zero require distinct readings. A time, memory or size limit can leave complete operation and endpoint evidence with no edited-line amount.

## 4. A pointer and its declared payload

**4.1.** A Git Large File Storage pointer occupies its own blob bytes at every tracked path. When inspection is enabled, `lfs_declared_payload_bytes_present` sums admissible declarations separately. This can describe referenced volume without fetching the payload. Adding a declared payload to the stored blob total would change the perimeter. The declaration proves neither availability nor successful transfer.

**4.2.** The measurement recognizes the version-one pointer header, fewer than 1,024 bytes, a final LF, no CR or NUL, distinct well-formed fields, a SHA-256 object name with 64 lowercase hexadecimal digits and a canonical decimal size from zero through 2⁶³ − 1. A leading zero on a multi-digit size is invalid. Extension fields require distinct numeric priorities and valid digest values. Additional accepted fields need not be interpreted. The pointer object's digest syntax is independent of the enclosing Git repository's object format.

**4.3.** A 1,023-byte valid declaration can qualify where a 1,024-byte one cannot. A malformed pointer supplies no admitted payload declaration. Its own bytes still belong to the blob stock. A disabled or incomplete inspection cannot justify an exhaustive zero. Two paths declaring the same payload count twice under a path-weighted question. A claim about distinct external storage would require object-level evidence.
