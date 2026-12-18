# Architecture Decision Records (ADRs)

An ADR is a short, dated record of one decision: the context that forced it, the options
compared, the option chosen, and the consequences accepted. Records are append-only — a
later decision that changes course gets a new ADR that supersedes the old one; old records
are never rewritten.

## Format

`docs/adr/NNNN-kebab-title.md`:

1. **Status** — proposed | accepted | superseded by ADR-NNNN
2. **Context** — the situation and the forces at play
3. **Options** — 2–4 concrete options, each with its trade-off (what it wins, what it costs, when it is right)
4. **Decision** — what was chosen and why
5. **Consequences** — what becomes easier, what becomes harder, what is now accepted

## Index

| ADR | Decision | Status |
| :-- | :------- | :----- |
| [0001](0001-record-architecture-decisions.md) | Record architecture decisions as ADRs; alternate architecture and code blocks | accepted |
| [0002](0002-feature-first-structure.md) | Organize code by feature, layers inside each feature | accepted |
| [0003](0003-normalize-category-before-validation.md) | Normalize `category` before validation with `BeforeValidator` | accepted |
