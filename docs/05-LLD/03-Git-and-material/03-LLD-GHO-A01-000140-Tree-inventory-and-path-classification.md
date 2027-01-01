# Tree inventory and path classification

A tree object can be read once and placed many times. Measure every path at the applicable policy, even when the bytes have already been inspected.

Candidate design · GHO / A01 · L140 · [L140 dependencies](06-Dependencies-for-L120-to-L150.md#3-l140) at this Git edition.

1. Apply the decision and its distinguishing checks.
2. Handle the exchanges and their limits.
3. Test the invariant and the alternative.

## 1. LLD-GHO-A01-000140 Tree inventory and path classification

**1.1.** `#R01` **FIXED.** Start the worker with a verified selected tree and empty byte prefix, or an explicitly proved empty inventory. For each directory placement validate its complete listing, type, raw segments and child identities. Reject duplicate segments, impossible descendants and cycles in this ancestry. Preserve case, LF and opaque bytes. Join segments by one slash byte. Exclude the root. Reuse a verified listing under a new prefix by visiting all its placements again. Never interpret a segment as a host instruction.

Count a directory and enqueue it. Count a gitlink without descent or bytes. Count regular, executable and symlink blobs as files with their verified uncompressed lengths, including zero and link bytes. Use each path’s own tuple. Keep support separately for entries, detail, lengths, text and optional pointer declarations. A regular length of at least 1,024 bytes conclusively fails the pointer test. Below that require the complete grammar on original bytes including extension priorities and final LF. Never fetch the payload. On a missing listing limit credit to secure placements and bound the open population. Reuse after interruption only at a verified boundary.

`#V01` **Check.** Place 61 0A at two names and FF at a third without a decoding exception. In either Git format expect three files, five bytes and two supported lines over two of three potential text paths. Replace the first byte in the shared blob by LF. Expect four lines at unchanged bytes. No credit for decoding FF.

**1.2.** `#R02` **FIXED.** Freeze the validated classification and measurement edition before processing any path. Retain raw identity. Build a comparison stream by consuming each valid UTF-8 symbol or exactly one invalid byte as an opaque symbol. Apply the specified Unicode 15.0 lowercase rules unless a selector requires original case. Resolve the filename by exact, longest prefix, then longest applicable suffix. Respect the separate fallback categories.

Test role rules against the complete clause. At a double-star segment explore both consuming one component and advancing without consumption. Track visited pairs of input and pattern positions. End on exhaustion or exact completion. Unfinished evaluation is unresolved. Prefer the protected matching class, then maximum priority. Distinct winning roles tie to unknown. Bind type, kind and role jointly. For existing tuples compare the actual interpretation, coverage and options before permitting reuse. A definite mismatch excludes a tuple. A possible match contributes uncertainty once.

`#V02` **Check.** Give two matching protected rules distinct roles at equal highest priority. Expect unknown even if one is earlier. Change only a reader grouping. The stored tuple does not change and a lost path cannot be reclassified from the aggregate.

## 2. Exchanges and failure

**2.1.** `#P01` **Stock vector.** Take selected objects, edition, capacity and controls. Return quantities at their own support. On closed enumeration check entries equal directories plus files plus gitlinks. A failed text read cannot erase an independent size.

**2.2.** `#P02` **Interpretation.** Accept policy and the relevant path during measurement or supplied tuples and scope during compatibility checking. Return proved match, difference or unresolved basis. Offline comparison initiates no live acquisition.

## 3. Invariant and alternative

**3.1.** `#I01` The worker counts every placement once and qualifies reuse by the interpretation at that placement. Neither a shared object nor a shared visible filename supplies path equality.

**3.2.** An object set saves memory but loses a repeated directory and can misapply a path-specific exception. Cache immutable bytes or listings only when each placement is expanded and interpretations are checked independently.
