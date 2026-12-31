# GitHub Observatory — Workspace Passport

## Engineering Subject

The Engineering Subject is the bounded development of **GitHub Observatory** as a compact, recoverable system for observing GitHub repositories and preserving evidence about their state and activity.

This workspace is the Work plane. It does not replace the repository's current Product, collection, or data-semantics owners. Use `AGENTS.md` for operating rules, `SCHEMA.md` for stored-field semantics and `observations/` for the canonical evidence.

## Work architecture

The GO-WA-001 operating architecture retains one workspace and one active epoch. The local passport is `_mw/AGENTS.md`. A bounded consolidation program now needs durable continuation, traceable decisions and a reader-facing reference. Research and its completed assessments stay at their existing locations.

The consolidation profile uses MADARAII and its example defaults at `b42dfc2721d4ed199e8196a2eb842011499c94b7`. Preserve the existing `_mw/epochs/` layout, short names for stable control documents and numbered English article paths. The consolidation assembly contract defines the design addresses and handoff rules. This selection concerns the documentation program only. The original workspace bootstrap used MADARAII `37d4115d715554625da3123a186f44218fb1f8bc`.

## Current Development Epoch

The sole active epoch is `_mw/epochs/001-observatory-development/`. It covers research and development of GitHub Observatory while preserving current repository contracts unless the maintainer separately authorizes a change.

## Current owner routes

| Concern | Current owner / route |
| --- | --- |
| Repository orientation | `README.md` |
| Repository development rules | `AGENTS.md` |
| Stored data semantics | `SCHEMA.md` |
| Collected observations | `observations/` |
| Repository profiles | `profiles/` |
| Collector implementation | `scripts/` and `.github/workflows/` |
| Workspace passport / Work Architecture | `_mw/AGENTS.md` |
| Active epoch | `_mw/epochs/001-observatory-development/README.md` |
| Research | active epoch `research/` |
| Research / development Results | active epoch `research/results/` |
| Documentation mandate and continuation | active epoch [consolidation program](epochs/001-observatory-development/consolidation-2/) and its single `STATE.md` |
| Maintained engineering reference | `docs/` in the repository root, with candidate design and current behavior distinguished |

A Research Result, directory listing, search result, generated view, or actor memory is not a replacement owner for current repository semantics.

## Authority boundaries

- The maintainer/user holds project Authority for repository direction, architecture revision, epoch opening/closure, and admission of changes to current Product or data semantics.
- Actors may inspect, research, draft, or mutate repository state only within commissioned bounded Work.
- Write capability is not Decision Authority.
- Research conclusions and development Results remain candidate inputs until the appropriate owner is explicitly changed.

## Cold-entry route

For material development Work:

1. Read repository `AGENTS.md` and the relevant current owner such as `README.md` or `SCHEMA.md`.
2. Open this file explicitly.
3. Read the active epoch `README.md`.
4. Bind the exact Work kind, Subject, Baseline, Authority, expected Result, allowed effects, completion, and stop conditions.
5. When a MADARAII is selected, read its current FOUNDATION, instruction, and matching EXAMPLE.
6. For the documentation program, open the active epoch's `consolidation-2/STATE.md` and `PROGRAM.md`, then follow its current routes. For other work, widen into Research or Results as required.

Resolve each owner against the selected commit. Check the actual branch, current instructions and affected dependencies before relying on an earlier checkpoint. If a route fails, recover the owner from the tree and Git history or hold the affected claim. No second workspace or parallel live state is needed.

## Program boundary

A start or resume request activates the documentation program. Its working records stay under `consolidation-2/` in the active epoch. The controller may establish candidate documentation baselines for this use. The program cannot change the collector, evidence, operating commitments or epoch status. The maintainer retains those decisions. Closing the documentation program leaves the epoch open.

## Research and Results policy

Research material belongs under the active epoch `research/` route unless a later accepted architecture establishes another owner.

Durable Results of commissioned Research or related development Work belong in `research/results/` unless their Commission binds another owner.

Research and Results may inform later changes, but neither route silently changes `AGENTS.md`, `SCHEMA.md`, collector behavior, stored observations, or other current repository truth.

## Interaction capabilities

Repository-backed human interaction channels are not enabled.

```text
file_backed_inbox = false
file_backed_outbox = false
may_emit_human_message = true through external conversation
may_block_waiting_for_human = false unless explicitly commissioned
```

## Recovery and re-evaluation

For recovery, follow `AGENTS.md → _mw/AGENTS.md → active epoch README` and the current state of the commissioned program.

Selectively revise this architecture when a material new owner, lifecycle, coordination need, interaction channel, persistent Knowledge/Product surface, epoch transition, or routing ambiguity actually appears. Do not design those structures in advance.
