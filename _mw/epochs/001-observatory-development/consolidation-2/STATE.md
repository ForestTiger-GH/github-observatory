# GitHub Observatory consolidation

- **Status** — ACTIVE
- **Layer** — Architecture
- **Phase** — Whole-allocation recheck
- **Subject** — Corrected initial production and post-loss comparison
- **Evidence cuts** — `f6cfe2c9bfedaaefbc37acf97045aae821679014` (H), research addition `9bfb5976e21db944e493326e408f939b25d20bb5` (N), `0199cd0cbdf725ad8a25eb4615bd214c90f43b2e` (Q)
- **Method** — 04 reconciled 2035806f. 26 after 25 under [DEC-009](decisions/DEC-009_Architecture-assembly.md) and ENDO-006. Use DEC-006 and DEC-008 for the technical and reader baselines.

## Established

[VRF-015](verification/VRF-015_Whole-Architecture.md) failed on d9913101. [Repairs and author recheck](verification/EVD-086_First-and-current-evidence.md) cover all three findings in Architecture tree 782af7418cf7cc5f1be66a0917219ff4e752012c. No admission.

## Next action

Verify the last write against main and assess changes relative to H, N and Q. Obtain the separate whole 26 recheck on the commit introducing this tree. Use RSL-025–028 and SRC-021 with the amended declarations. Record VRF-016. If it passes decide documentation reliance separately before 13 for LLD. Return any affected result to its owner otherwise.
