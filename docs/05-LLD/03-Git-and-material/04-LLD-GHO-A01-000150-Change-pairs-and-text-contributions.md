# Change pairs and text contributions

A file operation has a primary path and up to two endpoints. Logical size, changed text and the number of touched paths use different reductions.

Candidate design · GHO / A01 · L150 · [L150 dependencies](06-Dependencies-for-L120-to-L150.md#4-l150) at this Git edition.

1. Apply the decision and its distinguishing checks.
2. Handle the exchanges and their limits.
3. Test the invariant and the alternative.

## 1. LLD-GHO-A01-000150 Change pairs and text contributions

**1.1.** `#R01` **FIXED.** For each channel member compare the first recorded parent's tree or, for a verified root, an empty map. Require native proof of both relevant maps. Exclude directories. Keep a full old index by type and object, treating executable and ordinary as one regular type. Compare equal paths first, preferring type change over modification. Suppress unchanged pairs.

Group remaining paths by type and exact object. Sort each side in unsigned byte order. Pair in order to the shorter length as renames. For each surplus new path copy from the smallest matching path in the full old index, or add if none exists. Delete surplus old placements. Prove a single disposition of each difference. Count operations by destination or surviving old path for deletion. Union these primary paths before counting distinct paths per ID, UTC date and channel. Charge each present blob endpoint once per occurrence using its own path and tuple.

Stop a complete reduction on missing comparisons. A missing listing can change another pair. Retain only contributions invariant to the missing part. On resume check parent, member, edition and credited sets, then combine disjoint work once and rebuild the path union.

`#V01` **Check.** Old a and b share three bytes C3 A9 0A. New a is 78 0A and new c,d retain the old bytes. Expect a modification, b to c rename and a to d copy. Old endpoints sum to nine bytes, new to eight. A map that consumes the old a during modification loses the copy source.

**1.2.** `#R02` **FIXED.** On complete regular bytes check binary prefixes, then the ordered marks with wide marks before their prefixes. Without a mark use the exact authorized Windows-1251 exception or UTF-8. Decode strictly. Apply raw or decoded NUL rules as appropriate and classify as binary when 20 times the control count exceeds point length after excluding one leading mark for that test alone. Preserve the mark, CR and LF for amounts. Build LF-terminated segments plus any nonempty tail with point counts and original byte spans.

Compare complete text streams using the bound zero-context Git 2.56.1 Myers behavior. Equality gives two zeros. For unequal text require completed comparison and valid ordered hunk ranges with equal intervening and outside spans. Sum affected segments, points and original byte spans by side. With one text side take all its segments only against a proved absent or nontext side. A proved empty side can settle its own zero. Unknown opposite content otherwise limits both directions. Recheck support before releasing the streams.

`#V02` **Check.** In the preceding example apply Windows-1251 only to a. The copy has different interpretations despite byte equality. Expect six removed points in six bytes and four inserted in five across two changed segments per direction. The rename adds no edit. An unread opposite side cannot be treated as deletion.

## 2. Exchanges and failure

**2.1.** `#P01` **Flow.** Accept proved events, ordered parents and settings. Return occurrence, path and directional totals with separate eligibility, actual units and unfinished comparisons. Refuse a whole split on a partial comparison.

**2.2.** `#P02` **Supplied proof.** Independently repeat the applicable stock or flow checks using the available objects and original settings. No source acquisition or replacement. Mark insufficient material at the affected measure.

## 3. Invariant and alternative

**3.1.** `#I01` The worker uses one deterministic assignment for each comparison. Event, occurrence, distinct path and endpoint populations retain independent controls through merging and interruption.

**3.2.** Native similarity detection saves matching work but can choose another old path and change removed text. Accept acceleration only on proved agreement for exact ties and path interpretation. Matching sizes or decoded point totals cannot replace alignment.
