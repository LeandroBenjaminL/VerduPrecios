# 🥬 VerduPrecios

> Real-time fruit & vegetable price tracking from Buenos Aires' **Mercado Central**
> (wholesale market). Built as a **modular monolith** — deliberately written by hand,
> decision by decision.

**Status: Phase 1a — contract-first domain.** Pydantic contracts with tests. No ORM, no DB,
no API yet.

## Where to look

- **[Design](DESIGN.md)** — domain, architecture, decisions and working rules
- **[Roadmap](ROADMAP.md)** — phases and milestones
- **[Progress log](PROGRESO.md)** — session-by-session record: what changed, what was learned
- **[Glossary](GLOSARIO.md)** — domain and technical vocabulary
- **[ADRs](adr/README.md)** — architecture decision records: options compared, decision made,
  consequences

## How it works (the domain pipeline)

```text
Mercado Central price data (HTML)        Phase 2: Ingest
        │
        ▼
Pydantic contracts (catalog/)            Phase 1a: Contract-first domain
        │
        ▼
SQLAlchemy models → PostgreSQL           Phase 1b: Data core (models + migrations)
        │
        ▼
Services: normalize to price/kg, rank,   Phase 3: Service layer
season logic (calendar + price signal)
        │
        ▼
FastAPI endpoints                        Phase 4: API
```
