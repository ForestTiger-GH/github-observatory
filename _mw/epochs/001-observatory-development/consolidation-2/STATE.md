# GitHub Observatory consolidation

- **Status** — ACTIVE
- **Layer** — Architecture
- **Phase** — Whole-allocation review
- **Subject** — Preservation of WHAT and HOW and suitability for detailed design
- **Evidence cuts** — `f6cfe2c9bfedaaefbc37acf97045aae821679014` (H), research addition `9bfb5976e21db944e493326e408f939b25d20bb5` (N), `0199cd0cbdf725ad8a25eb4615bd214c90f43b2e` (Q)
- **Method** — 04 reconciled d9913101. 26 on d99131012397c227c514e12da158e8120d97f766 under [DEC-009](decisions/DEC-009_Architecture-assembly.md) and [ENDO-006](architecture/ENDO-006_Architecture-assembly.md). Use DEC-006 and DEC-008 for the technical and reader baselines. No admission yet.

## Established

Author examination completed at d9913101. [Both directions](coverage/SRC-021_Allocation-uses.md), [consumer and effect paths](coverage/RSL-027_Allocation-trials.md) and [change probes](verification/EVD-085_Allocation-handoff.md) are available. Separate read-only reviewer prepared expectations at a88c6111. Preliminary objections concern H-REFRESH-SUFFIX and H-PENDING-RECORD on a cold start. A verdict is pending.

## Next action

Verify the last write against main and assess changes relative to H, N and Q. Recover the actual independent result on d9913101 or repeat 26 from the pre-allocation criteria if unavailable. Record VRF-015. On failure return to the responsible owner, check all consequences and repeat whole 26. On PASS decide documentation reliance separately before opening 13 for LLD.
