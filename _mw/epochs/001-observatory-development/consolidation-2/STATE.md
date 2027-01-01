# GitHub Observatory consolidation

- **Status** — ACTIVE
- **Layer** — LLD
- **Phase** — Assembly contract
- **Subject** — Decision lookup, role allocation and exact direct dependencies
- **Evidence cuts** — `f6cfe2c9bfedaaefbc37acf97045aae821679014` (H), research addition `9bfb5976e21db944e493326e408f939b25d20bb5` (N), `0199cd0cbdf725ad8a25eb4615bd214c90f43b2e` (Q)
- **Method** — 04 reconciled f660124e. 13 before 14 under ENDO-001 §4 and [DEC-010](decisions/DEC-010_Architecture-reliance.md).

## Established

[Whole Architecture recheck](verification/VRF-016_Whole-Architecture.md) passed for f660124e. DEC-010 admits the joint technical input for detailed documentation. No LLD has been authored.

## Next action

Verify the last write against main and assess changes relative to H, N and Q. Design and test ENDO-008 under architecture/ for both requirement and allocation walks, role bindings, separate files, change and reverse lookup. Use ARCHITECTURE, ENDO-001, the direct owners in DEC-010 and the pilot dependency examples. Freeze for separate 14 and decide before 41.
