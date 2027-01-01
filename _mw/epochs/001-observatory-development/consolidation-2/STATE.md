# GitHub Observatory consolidation

- **Status** — ACTIVE
- **Layer** — LLD
- **Phase** — Expected set
- **Subject** — Independent requirement and effect walks before design assignment
- **Evidence cuts** — `f6cfe2c9bfedaaefbc37acf97045aae821679014` (H), research addition `9bfb5976e21db944e493326e408f939b25d20bb5` (N), `0199cd0cbdf725ad8a25eb4615bd214c90f43b2e` (Q)
- **Method** — 04 reconciled e2d8a7c2. 41 with [DEC-011](decisions/DEC-011_LLD-assembly.md) and [the exact technical set](decisions/DEC-010_Architecture-reliance.md).

## Established

[Structural review](verification/VRF-017_LLD-structure.md) passed for e2d8a7c2. DEC-011 admits ENDO-008. The LLD area still contains only its former navigator.

## Next action

Verify the last write against main and assess changes relative to H, N and Q. Recover every W use and supported case through HOW at 1677fb93 using the exact inputs of DEC-010. Record the event and adverse decisions under coverage/. Separately recover responsibilities, effects and failure paths at f660124e. Reconcile before allocating codes. Use ENDO-008 §1 and QST-001.
