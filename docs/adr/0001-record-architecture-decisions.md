# ADR 0001 — Record architecture decisions as ADRs

- **Status:** accepted
- **Date:** 2026-12-18

## Context

Phase 1a closed the `Product` contract with a full test net (8 passing). The next step was
another contract (`category` normalization, then `Variety`). Instead of continuing unit by
unit, part of the study time shifts toward the abstract side: architectures, structures and
design patterns, compared option by option — technologies, libraries, and when each one
serves. A comparison that stays in a chat is lost; it needs a written record that travels
with the repository and survives past the session.

## Options

| Option | Wins | Costs |
| :----- | :--- | :---- |
| **ADRs in `docs/adr/`** — numbered, dated, one per decision | The industry-standard record; immutable history; every comparison ends in a decision | A format to maintain; small decisions can multiply records |
| One living `docs/ARQUITECTURA.md` with comparison tables | One page, continuous reading | No date, no rationale; grows stale |
| Hybrid: living comparison page + ADR only for costly-to-reverse decisions | Reference plus decisions | Two places to maintain |
| Notion only (private) | Comfortable for the author | Invisible in GitHub and does not travel with the repo |

## Decision

Adopt **ADRs in `docs/adr/`**: one file per decision, indexed in
[`docs/adr/README.md`](README.md) and linked from the root README's Documentation section.
Each ADR carries the comparison it came from — 2–4 options with their trade-offs (what each
wins, what it costs, when it is the right one).

Architecture study runs in **alternating blocks**: one block of architecture (comparisons,
decisions), the next one of code — one focus per block, starting from a decision the project
actually faces.

## Consequences

- An architecture block ends in an ADR, or in the explicit decision that none is due yet.
- Decisions surfaced in code reviews or discussions get a record instead of a chat message.
- Code blocks keep their pace: one concept per block, `pytest` between each step.
