# Current Corpus Research — Epoch 001

This directory preserves the completed current-state research cycle commissioned on 2026-09-30. Its studies describe the historical product baseline of that cycle. Subsequent collection, storage and reconstruction changes are not covered by that baseline; use the repository's active Product owners for present behavior.

## Reliance boundary

- Research here is **evidence and Work Result**, not current Product truth.
- Root `AGENTS.md`, `README.md`, `SCHEMA.md`, collector/workflow implementation, and generated observations retain their existing ownership.
- A Study Result contributes evidence-bound Current HOW material. It does not authorize Product mutation, Target design, or admission into maintained Current HOW.
- The stable Product baseline for the initial cycle is `github-observatory@d0119ec73c79bfd2376b9a197edea8a15b38c811`. Research-only commits made by this cycle do not change that Product baseline.
- Current MADARAII baseline: `MADARAII@37d4115d715554625da3123a186f44218fb1f8bc`.

## Cold entry

1. Read repository root `AGENTS.md`.
2. Read `_mw/AGENTS.md` and the active Epoch README.
3. Read `../AGENDA.md`.
4. Read the Result(s) relevant to the study being resumed.
5. Revalidate Product and MADARAII baselines before continuing.

## Current results

| Result | Work kind | Status | Purpose |
| --- | --- | --- | --- |
| [00 — Current-State Coverage Discovery](./00_Current_State_Coverage_Discovery_2026-09-30.md) | MADARAII-05 | COMPLETE | Bounds the current mechanism surface and qualifies bounded studies. |
| [01 — Product Identity, Boundaries and Owner Topology](./01_Product_Identity_Boundaries_and_Owner_Topology_2026-09-30.md) | MADARAII-06 | COMPLETE | Establishes current Product/Work boundaries, owner routes and reliance distinctions. |
| [02 — Repository Discovery, Identity and Registry Lifecycle](./02_Repository_Discovery_Identity_and_Registry_Lifecycle_2026-09-30.md) | MADARAII-06 | COMPLETE | Reconstructs automatic owner-repository discovery, stable identity, presence and rename lifecycle. |
| [03 — Current Temporal Semantics, Attribution and Freshness](./03_Current_Temporal_Semantics_Attribution_and_Freshness_2026-09-30.md) | MADARAII-06 | COMPLETE | Establishes current closed-day attribution, event-date, observation-time and rolling-snapshot semantics. |
| [04 — Repository Snapshots, File Counts and Languages](./04_Repository_Snapshots_File_Counts_and_Languages_2026-09-30.md) | MADARAII-06 | COMPLETE | Reconstructs repository metadata, exact/UNKNOWN file counts, language partitions and backfill limits. |
| [05 — Canonical Activity Reconstruction and Historical Mutability](./05_Canonical_Activity_Reconstruction_and_Historical_Mutability_2026-09-30.md) | MADARAII-06 | COMPLETE | Reconstructs default-ref activity projection, sparse days, changed-file UNKNOWN and historical revisability. |
| [06 — Traffic Semantics, Rolling Windows and Visibility Boundary](./06_Traffic_Semantics_Rolling_Windows_and_Visibility_Boundary_2026-09-30.md) | MADARAII-06 | COMPLETE | Reconstructs daily Traffic retention, rolling top tables, API-window limits and public/private detail boundary. |
| [07 — Collector Orchestration, Failure Isolation and Terminal Status](./07_Collector_Orchestration_Failure_Isolation_and_Terminal_Status_2026-09-30.md) | MADARAII-06 | COMPLETE | Reconstructs source-family isolation, retries, partial success, status semantics and process exit behavior. |
| [08 — Scheduled Collection: Declared Cron vs Actual Actions Operation](./08_Scheduled_Collection_Declared_Cron_vs_Actual_Actions_Operation_2026-09-30.md) | MADARAII-06 | COMPLETE | Establishes persistent schedule-event delay, collector timing, default-branch execution and push boundary. |
| [09 — Backfill, Rerun and Replacement Semantics](./09_Backfill_Rerun_and_Replacement_Semantics_2026-09-30.md) | MADARAII-06 | COMPLETE | Reconstructs bounded historical recovery, replacement-idempotence, attempt retention and mixed-mode status collision. |
| [10 — Current Data Corpus, Missing/Zero and Integrity Posture](./10_Current_Data_Corpus_Missing_Zero_and_Integrity_Posture_2026-09-30.md) | MADARAII-06 | COMPLETE | Audits current generated topology, status/freshness, missing-vs-zero semantics and cross-family integrity limits. |
| [11 — Reliability, Recovery, API Economics and Scaling Envelope](./11_Reliability_Recovery_API_Economics_and_Scaling_Envelope_2026-09-30.md) | MADARAII-06 | COMPLETE | Reconstructs current request geometry, runtime headroom, failure recovery, rate-limit handling and scaling cost curves. |
| [12 — Security, Privacy and Access Boundary](./12_Security_Privacy_and_Access_Boundary_2026-09-30.md) | MADARAII-06 | COMPLETE | Reconstructs public/private exposure, content minimization, Traffic-detail suppression and credential/write authority boundaries. |
| [13 — Consumer Routes, Documentation and Current-State Reconciliation](./13_Consumer_Routes_Documentation_and_Current_State_Reconciliation_2026-09-30.md) | MADARAII-06 | COMPLETE | Reconciles owner docs, implementation, observed operation and prior Research; defines the safe cold-consumer path. |
| [14 — Current HOW Research Synthesis](./14_Current_HOW_Research_Synthesis_2026-09-30.md) | MADARAII-15 | COMPLETE / NOT ADMITTED | Reconciles all bounded contributions into one cold-entry Current HOW candidate without changing Product owners. |

## Status vocabulary

Agenda study states are: `OPEN`, `IN_PROGRESS`, `DONE`, `BLOCKED`, `SUPERSEDED`, `NOT_MATERIAL`, `ROUTED`.

## Update discipline

For each completed bounded study:

1. establish the standalone Study Result here;
2. update this README as the current-corpus navigation surface;
3. update `../AGENDA.md` with status, exact Result locator, residue and reopen triggers.

If a study becomes stale before completion, preserve the stale baseline and re-enter from current owners rather than silently rewriting history.


## Cycle posture

The commissioned 2026-09-30 **current-state research cycle is complete** for its declared coverage contract:

- Coverage Discovery: complete.
- Bounded studies CS-01..CS-13: complete.
- Research-only Current HOW fan-in: complete.
- Product owner mutation: not performed.
- Maintained Knowledge admission: not performed.
- Development Epoch 001: remains active; this cycle does not close the epoch.

For historical research re-entry, start with [14 — Current HOW Research Synthesis](./14_Current_HOW_Research_Synthesis_2026-09-30.md) and use the bounded studies as the challenge/provenance route. For new work, establish the active Product baseline first; do not reuse this historical synthesis as the current implementation contract.
