# ADR 0003 — Normalize `category` before validation with `BeforeValidator`

- **Status:** accepted
- **Date:** 2026-12-18

## Context

`Product.category` is `Literal["fruta", "verdura"]`: `Literal` compares exact string
equality, so `" Fruta "` is rejected with `literal_error` while `name` strips its
whitespace — an asymmetry that matters at the API boundary, where messy JSON arrives.
The contract should wash the value (strip whitespace, lowercase) **before** the
`Literal` doorman checks it.

## Options

| Option | Wins | Costs |
| :----- | :--- | :---- |
| **`field_validator(mode="before")`** — a method on `Product`; the decorator registers it as the field's validator and `mode="before"` runs it on the raw value before the type validates | Visible inside the model; easy to find | Tied to this class: another model with a category must import or repeat the method |
| **`BeforeValidator` in `Annotated`** — a named type alias `Category = Annotated[Literal[...], BeforeValidator(fn)]` | The wash travels with the type: another model or feature imports `Category` and inherits it; same `Annotated` style as `name` | One indirection: the valid values live in the alias definition |
| **`StrEnum` with `_missing_`** — swaps the `Literal` for a string enum whose `_missing_` hook cleans and retries | A real type to program with (`Category.FRUTA`) | Changes the contract and the error `type` (`enum`, not `literal_error`) |
| **Do not normalize** — keep exact lowercase only | Zero code; predictable | `"Fruta"` returns `literal_error`; the asymmetry with `name` stays |

## Decision

Declare the field with the validator attached inline:

```python
category: Annotated[Literal["fruta", "verdura"], BeforeValidator(_normalize_category)]
```

`_normalize_category` strips whitespace and lowercases strings; non-string values pass
through untouched so the `Literal` still reports `literal_error`.

## Consequences

- `" Fruta "` and `"FRUTA"` are accepted and stored as `"fruta"`; invalid categories keep
  `literal_error` (pinned by tests).
- A future model that needs the same category can lift the annotation into a named alias
  (`Category = Annotated[...]`) and import it; until then it lives inline on the field.
- Observed: `errors()[0]["input"]` shows the **washed** value (`'heladera'`), and a non-string
  like `123` passes through untouched to `literal_error` with `input: 123`.
