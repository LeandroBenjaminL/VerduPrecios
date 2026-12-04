# VerduPrecios — Roadmap

> The plan and the **next steps**. Each phase = your implementation, in daily commits.
> Log your progress in [`PROGRESO.md`](PROGRESO.md); design details live in [`DESIGN.md`](DESIGN.md).

## Phases

| Phase | Content | Done when |
| :---- | :------ | :-------- |
| **1a — Contract-first domain** | Pydantic schemas (`schemas/`) for the domain entities + tests. No DB, no ORM. | Each contract accepts valid input and rejects invalid input, proven by tests. |
| **1b — Data Core** | SQLAlchemy models (Product, Variety, PriceObservation, SeasonCalendar) mirroring the contracts + initial Alembic migration. With tests. | Schema applies cleanly; migration is versioned; models validated by tests. |
| **2 — Ingest** | Parse Mercado Central price data (HTML) into structured records → load into PostgreSQL via the models. | Real MC data lands in the DB through the models, tested. |
| **3 — Services** | Normalize to price per kg; aggregate varieties to product level; cheapest / most-expensive ranking + in-season logic (calendar + price signal). | Correct answers, fully tested. |
| **4 — API** | FastAPI endpoints exposing the results (and price history). | HTTP endpoints return the data. |
| **5 — Community (future)** | Users log prices, open verdulerías, feedback/reviews. | The vision — much later. |

## Now: Phase 1a — Contract-first domain

The domain is written **contract-first**: `schemas/` (Pydantic) before `models/`
(SQLAlchemy). No database is involved yet — Phase 1a is pure Python: validated shapes
plus the tests that prove they hold.

**Where it stands (2026-12-01):** `schemas/product.py` defines `Product` with `name: str`
and `category: Literal["fruta", "verdura"]`. `tests/test_product.py` proves a valid product
keeps its data and an unknown category (`"heladera"`) raises `ValidationError`. The old
unvalidated `models/product.py` was deleted: two `Product` classes in one repo meant the
green tests were checking the wrong one.

### What Phase 1b (data core) will contain

- **Product**: canonical fruit/vegetable, name + category (fruta / verdura). Maybe aliases for normalizing names later.
- **Variety**: named variant of a product (papa *agata*, papa *spunta*) — aggregates up to product level.
- **PriceObservation**: a single timestamped price reading (product + variety, origin, quality 1A/2A,
  size, package/unit, price range min/típico/max, date, source). Append-only history, never overwritten.
- **SeasonCalendar**: product → the months it's in season in Argentina.

### Next sub-steps (1a)

- Finish the `Product` contract tests: a missing `name` and a missing `category` are both
  rejected with `ValidationError`.
- Decide whether `name` gets a constraint of its own (for example, not empty).
- Then the next contract: `Variety` (a variety name is unique within a product).

### Things to decide as you go (note them here)

- Full catalog vs **minimal cut** for the first migration — you decide the set.
- How to represent the MC price range (min / typical / max) in the model.
- What counts as a "product" vs a "variety" for the first cut.
- ~~Ingest (HTML parser) as a later phase, or models-only until further notice.~~ **Decided: ingest is Phase 2.**

---
> Update this file's **Next steps** section below after each phase is done.

## Next steps (living list)

- [ ] Phase 1a — contract-first domain: schemas + tests
- [ ] Phase 1b — data core: models + first migration + tests
- [ ] Phase 2 — ingest: parse MC price data into the DB
- [ ] Phase 3 — services: normalize, rank + season logic
- [ ] Phase 4 — API: FastAPI endpoints
- [ ] (future) Phase 5 — community features
