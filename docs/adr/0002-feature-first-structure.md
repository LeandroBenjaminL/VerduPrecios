# ADR 0002 — Organize code by feature, layers inside each feature

- **Status:** accepted
- **Date:** 2026-12-18

## Context

The repo is organized by layer at the root: `schemas/product.py`, `models/` (empty),
`tests/test_product.py`. `DESIGN.md` §2 promised a modular monolith with layers
`routers → services → models → db`. Phase 1a has one contract and its tests; Phase 1b will
add ORM models, migrations, then services and the API. Deciding the structure now is cheap —
one code file to move. After Phase 1b the same move is a refactor with tests and migrations
attached.

"Modular monolith" and "layers" are two different things: *modular* means modules with
explicit boundaries; layers are a separate concern. Organizing only by layer leaves the
module boundaries undefined until features collide.

## Options

| Option | Wins | Costs |
| :----- | :--- | :---- |
| **Layers at the root** — `schemas/`, `models/`, `services/`, `routers/`, `db/` | Immediately readable; shared code has an obvious home; familiar to reviewers | Every feature change touches every layer (*shotgun surgery*); features mix inside each folder |
| **By feature, layers inside** — `catalog/` with its `schemas.py`, `models.py`, `service.py`, `router.py`; `pricing/` likewise | A change stays in one directory; module boundaries are explicit; matches the "modular monolith" claim | Needs an explicit `shared/` for cross-feature code; slightly more folders for one file |
| **Wait until Phase 1b and revisit** | Zero decision cost today | The same move later pays for code, tests and migrations already written |

## Decision

Organize code **by feature, with layers inside each feature**:

```text
catalog/    # products, varieties
pricing/    # price records, ranking
season/     # in-season calendar + price signal
ingest/     # Mercado Central parsing (Phase 2)
shared/     # cross-feature code: db session, settings
```

Each feature holds a folder per layer (`schemas/`, `models/`, `service/`, `router/`, as
the phases add them), one file per entity inside it — e.g. `catalog/schemas/product.py` —
and its own tests in `catalog/tests/`. A feature exposes its contract
(`catalog/schemas/product.py`) and service; other features do not reach into its
internals. `shared/` holds what more than one feature needs.

## Consequences

- A feature change lives in one directory; the layer order `router → service → models → db`
  still flows one way, now inside each feature.
- `schemas/product.py` and `tests/test_product.py` moved into `catalog/` on 2026-12-18 and
  now live at `catalog/schemas/product.py` and `catalog/tests/test_product.py`, with
  imports updated (`from catalog.schemas.product import Product`).
- New features create their own directory instead of growing a shared root layer.
