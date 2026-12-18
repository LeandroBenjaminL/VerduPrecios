# VerduPrecios — Progress Log

> The day-by-day record ("registro perfecto"). Add an entry after each work session.
> Today's date goes at the top.

---

## 2026-12-18 — Feature-first layout and normalized `category` (9 passed)

- **What:** Applied ADR 0002 and ADR 0003. Moved the contract and its tests into the `catalog/` feature (`catalog/schemas/product.py`, `catalog/tests/test_product.py`, imports updated to `from catalog.schemas.product import Product`). Added `test_product_category_is_normalized` (input `"  Fruta  "`, asserts `product.category == "fruta"`), then `_normalize_category` + `Annotated[Literal["fruta", "verdura"], BeforeValidator(_normalize_category)]` inline on the `category` field.
- **Files:** `catalog/schemas/product.py`, `catalog/tests/test_product.py` (moved from `schemas/` and `tests/`), `docs/adr/` (new: ADR 0001-0003), `README.md` (docs index + nav), `docs/DESIGN.md`
- **Decisions:** structure by feature with layers inside (ADR 0002); normalize `category` before validation with `BeforeValidator` in `Annotated` (ADR 0003) — chosen over `field_validator(mode="before")` (tied to the class) and `StrEnum` + `_missing_` (changes the error `type` to `enum`). Docs voice: project owner's first person. Architecture study in alternating blocks, registered as ADRs.
- **Tests:** `uv run pytest -q` → **9 passed**. Red observed first: `"  Fruta  "` failed with `literal_error` on `input_value='  Fruta  '`.
- **Learned (concepts):** `Annotated[T, ...]` carries metadata; the static checker sees `T`, Pydantic unwraps the field into `FieldInfo(annotation=T, metadata=[...])`. `BeforeValidator(fn)` wraps a function that receives the **raw** value (any type), must return something the base type can validate, and turns `ValueError`/`AssertionError` into `value_error` — any other exception (e.g. `AttributeError` from `123.strip()`) propagates, hence the `isinstance(value, str)` guard. `StringConstraints` does **not** act on a `Literal` (it belongs to the `str` validator; metadata is silently ignored), which is why `category` needs `BeforeValidator`. Execution order: before-validator → `Literal`. Observed: `errors()[0]["input"]` shows the **washed** value (`'heladera'`), and `123` passes through the function untouched to `literal_error` with `input: 123`. `value == str` compares a value to the class object (always `False`); the type question is `isinstance(value, str)`.
- **Next:** `Variety` contract (name unique per product) reusing the `Annotated` pattern.

---

## 2026-12-08 — The reason, the boundary and the field path (8 passed)

- **What:** Closed the three items left open on 2026-12-07. (1) `test1_invalid_category_is_rejected` became `test_product_category_rejects_invalid_value` and now asserts the reason twice (`match="Input should be 'fruta' or 'verdura'"` + `errors()[0]["type"] == "literal_error"`). (2) Added `test_product_rejects_missing_name` and `test_product_rejects_missing_category`, which assert `type == "missing"` and `loc == ("name",)` / `("category",)`. (3) Removed the static-checker `# type: ignore[arg-type]` for real: the intentionally invalid input now enters through `Product.model_validate({...})` instead of the constructor. No `type: ignore` remains in `tests/` or `schemas/`.
- **Files:** `tests/test_product.py`
- **Decisions:** The invalid input enters as a **dict at the boundary**, not as typed Python arguments — the contract is what the outside world must satisfy, and the outside world has no types. `missing` is pinned by `loc` (a tuple path), not by the message, because Pydantic emits one generic `Field required` for every field. Two separate tests instead of `parametrize`, still one test per rule.
- **Tests:** `uv run pytest -q` → **8 passed**. Red observed for every new assertion: the `type` assert failed with `assert 'literal_error' == 'string_too_short'`; each `loc` assert failed when swapped with the other field's tuple.
- **Learned (concepts):** the two verifiers are different machines — the static checker reasons over **declared types without running anything**, Pydantic validates **at runtime** with the value in hand. In typed Python an invalid `Product` is unconstructible, which is exactly what the checker reported; `model_validate` is not a workaround but the honest description of reality, and it is what FastAPI does with a JSON body. `# type: ignore[arg-type]` is a mute: it silences the symptom and keeps the lie — resolving it required changing *where the data comes from*, not the assertion. `loc` is a **tuple** and composes into a path (`('address', 'city')` later); a one-element tuple needs the trailing comma — `("name")` is a string. `missing` (key absent) is not `string_too_short` (key present, value bad). A one-line body like `raises.e.value[...] == ...` without `assert` is a dead expression: the `NameError` masked the missing keyword, and fixing only the name would have left a silent green.
- **Next:** normalizing `category` (deferred to the API boundary) and the `Variety` contract.

---

## 2026-12-07 — The contract ceiling gets a net (and a placebo test gets caught)

- **What:** Covered the upper bound of the `name` contract: `test_product_name_rejects_too_long_string` (51 chars → `string_too_long`, with the `match` copied from Pydantic's `msg`) and `test_product_name_accepts_max_length_string` (exactly 50 chars must be accepted and stored intact). Also restored the `match=` that had been accidentally dropped from `test_product_name_rejects_empty_string`.
- **Files:** `tests/test_product.py`
- **Decisions:** Boundary values are chosen by **which mutant each one kills**, not by a JUnit checklist. 51 is non-redundant (nothing else catches a removed or raised ceiling); 50 pins that the ceiling is inclusive (only a test at 50 kills `max_length=49`); 49 is dominated by 50 and was discarded. `pytest.mark.parametrize` was rejected for now to keep one test per rule. The static-checker complaint on the intentionally invalid `category` stays **pending**: a real fix is wanted, not a `type: ignore`.
- **Tests:** `uv run pytest -q` → 6 passed. Mutation-checked: `max_length=500` kills only the 51 test; `max_length=49` kills both, but the 51 test dies on the message (`match`) while the 50 test dies on the length — the second one is what names the real breakage.
- **Learned (concepts):** `match=` is a **search** (`re.search`) over `str(e)`, not a declaration: it passes only if the text exists. The error vocabulary belongs to Pydantic, not pytest — `type` / `msg` / `loc` / `ctx`, and `missing` shares one message for every field (the field lives in `loc`, not in the text). `"" * 50` is `""`: repetition multiplies content, not length. A test with a docstring and no body passes and inflates the count. Record correction: the 2026-12-04 claim that the strip test survived `strip_whitespace=False` was false — it fails (`1 failed, 3 passed`), so that mutation never reached the file that run.
- **Next:** restore the reason in the `heladera` test (`match` + `errors()[0]["type"]`), write the two missing-field tests asserting `loc`, and fix the static-checker complaint properly; then `Variety`.

---

## 2026-12-04 — The contract finally has a net: 2 new tests, 2 deliberate reds

- **What:** Added the two tests that pin the halves of the closed contract: `test_product_name_strips_surrounding_whitespace` (`name=" papa   "` → `assert product.name == "papa"`, asymmetric whitespace on purpose, so a one-sided `strip` would fail) and `test_product_name_rejects_empty_string` (`pytest.raises(ValidationError, match="String should have at least 1 character") as e` + `assert e.value.errors()[0]["type"] == "string_too_short"`). Both were proven to bite by deliberately breaking the contract (`strip_whitespace=False`, then `min_length=0`) and observing the red, then restoring it.
- **Files:** `tests/test_product.py`
- **Decisions:** Assert the reason with **both** the human message (`match=`) and the machine `type` (`errors()[0]["type"]`) — M3. A green that cannot fail is ceremony; the mutation step (break the contract on purpose, watch the red, restore) is now part of the method. `category` normalization is **deferred**: `Literal` does exact string comparison, so `" fruta "` is rejected while `name` is stripped — a real asymmetry that matters at the API boundary, not in a test.
- **Tests:** `uv run pytest -q` → 4 passed.
- **Learned (concepts):** `assert` evaluates a condition and knows nothing about exceptions — if the line raises, the assert is never reached. `pytest.raises` is the only one that *waits* for and captures an exception, handing back an `ExceptionInfo` whose real exception lives in `.value`. The `type` values (`string_too_short`, `literal_error`) belong to **Pydantic** (`pydantic_core`), not to pytest. In Pydantic, constructing **is** validating, which is why the object must be created inside the guarded block, and why an `assert` placed inside the `with` would never run.
- **Next:** `name="   "` (spaces only — the test that ties normalization and validation together: strip first, measure after), then the two missing-field cases and `string_too_long` (51).

---

## 2026-12-03 — Contract closed (normalization + limits); Notion connected (1 h exact)

- **What:** Closed the `name` contract in `schemas/product.py`: `Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)]` next to `category: Literal["fruta", "verdura"]`. Also got the Notion MCP channel working (the earlier "limited MCP" was the old `patch-block-children` path, not the server).
- **Files:** `schemas/product.py`, private `.gentleman/` (gitignored)
- **Decisions:** Contract before tests, always. `Annotated` + `StringConstraints` over a custom `field_validator`, because a custom validator degrades the error `type` to the generic `value_error` and loses observability; the `max_length` ceiling protects the unique index `Variety` will need. The daily block is **1 hour exactly, no more**, with the closing ritual inside that hour.
- **Tests:** `uv run pytest -q` → 2 passed (the existing ones did not break, which is the signal the change was right).
- **Learned (concepts):** `Annotated` is not `BaseModel` — it is a `typing` wrapper that attaches metadata to a type and nobody reads it except Pydantic; `StringConstraints` is a class whose instance carries rules and validates nothing by itself; `min_length` runs **after** `strip_whitespace`. Validating rejects, normalizing transforms — both were chosen.
- **Next:** one test at a time, `pytest` between each — the contract was closed but had no net.

---

## 2026-12-02 — Docs realigned to contract-first; concepts block (imports + ValidationError)

- **What:** Realigned `README.md`, `docs/DESIGN.md` and `docs/ROADMAP.md`, which still described the pre-contract-first plan (Phase 1 = SQLAlchemy models + Alembic, fixture HTML parsed in Phase 1). They now split Phase 1 into **1a contract-first domain** (Pydantic schemas + tests, no DB) and **1b data core** (SQLAlchemy models + Alembic), state the reason for the order, and mark ingest as Phase 2. Also corrected two docs claims that were no longer true: ruff and the CI workflow are decided but not installed. No code was written: the coding block was a concepts session on `NameError` vs `ModuleNotFoundError` vs `ValidationError`, why an import executes a module and binds exactly the name you ask for, and `ValidationError` being a single bucket whose diagnosis lives in `[type=...]` (`missing` vs `literal_error`).
- **Files:** `README.md`, `docs/DESIGN.md`, `docs/ROADMAP.md`
- **Decisions:** Contract tests must assert the **reason**, not only the rejection (`pytest.raises(ValidationError, match="Field required")`), with the same bar applied to the existing `heladera` test. The missing-field tests are **regression** tests, not TDD: the behaviour already exists, so there is no RED to observe.
- **Tests:** `uv run pytest -q` → 2 passed (unchanged); the two missing-field tests were not written yet.
- **Next:** type the two missing-field tests (`name` absent, `category` absent) and align the `heladera` test with `match=`; then the block commit (my call); then `Variety`.

---

## 2026-12-01 — The contract finally got tests (and the duplicate `Product` died)

- **What:** First time `schemas/product.py` was covered by tests: `tests/test_product.py` imports `Product` from `schemas.product`; two tests green (a valid product keeps its data; `category="heladera"` raises `ValidationError`). Deleted `models/product.py`, the unvalidated bare class from the first Phase 1a cycle, which duplicated the contract and left the tests green against the wrong object.
- **Files:** `schemas/product.py` (new), `tests/test_product.py`, `models/product.py` (deleted)
- **Decisions:** One live `Product` only — `schemas/` is the contract, `models/` is reserved for ORM models in 1b.
- **Tests:** `uv run pytest -q` → 2 passed.
- **Next:** the two missing-field tests (`name`, `category`); decide whether `name` gets a constraint of its own (e.g. non-empty).

---

## 2026-11-25 — Contract-first kickoff: uv + first Pydantic schema (Product)

- **What:** Decided to start VerduPrecios **contract-first** (API contract before data model), because I am already doing domain modeling in Objetos 1 and want to practice what I am NOT seeing in class: FastAPI/Pydantic, HTTP, validation. Installed `fastapi 0.165.0` + `pydantic 2.14.4` with `uv add`. Created the first contract: `schemas/product.py` with a `Product` Pydantic model (`name: str`, `category: Literal["fruta", "verdura"]`). I hand-typed it, hit real pitfalls, and we fixed them together: (1) file saved in the wrong folder (`tests/schemas/` instead of `schemas/`) → `ModuleNotFoundError`; (2) `Literal["Fruta", "Verdura"]` with capitals → `ValidationError` on lowercase input, learned case-sensitivity; (3) stale module in the REPL → had to exit and re-open `uv run python` for the edit to take effect.
- **Files:** `pyproject.toml` (deps), `uv.lock`, `schemas/product.py` (new)
- **Decisions:** Start **contract-first**, not data-core-first (this shifts the phase order the README/DESIGN currently describe — docs update pending). Product categories closed to exactly `fruta` | `verdura` (reversible later). `schemas/` = contract layer (Pydantic), separate from `models/` = domain layer.
- **Tests:** none yet — verified live in the REPL that `Product(name="papa", category="heladera")` raises `ValidationError`.
- **Next:** write the first contract test (`tests/` — e.g. valid category passes, unknown category is rejected, missing name/category is rejected), then decide whether `name` should also be constrained (e.g. non-empty). Update `README.md`/`docs/DESIGN.md`/`docs/ROADMAP.md` to the contract-first order.

---

## 2026-10-01 — Phase 1a kickoff: uv tooling + first TDD cycle green (Product)

- **What:** Started Phase 1a (domain in pure Python, no DB/ORM yet — deliberate, to avoid splitting focus between domain and SQL in the first sessions). Set up uv tooling (pytest as dev dependency; `.venv` auto-created; interpreter later re-pinned to the installed 3.14 — see decision below). First hand-typed TDD cycle: wrote the failing test (`tests/test_product.py`), hit the real `sys.path` problem (project root not on pytest's module search path → `ModuleNotFoundError: No module named 'models'` even though the folder existed), fixed it with `[tool.pytest.ini_options] pythonpath = ["."]` in `pyproject.toml`, then implemented the minimal `Product` class and reached green.
- **Files:** `pyproject.toml`, `.python-version`, `tests/test_product.py`, `models/__init__.py`, `models/product.py` (+ auto-generated `.venv/`)
- **Decisions:** Phase 1 split — 1a: domain models in pure Python with tests; 1b (later): SQLAlchemy + PostgreSQL + Alembic. Domain terms: Product = the good (papas, manzanas), Variety = the named variant (papa agata, papa spunta); variety name is unique per product. Method agreement: I write all the code myself; the assistant explains concepts and unblocks with the minimal piece only when stuck.
- **Decisions (runtime):** Use the installed interpreter (CPython 3.14) instead of the earlier 3.12 intent: `requires-python = ">=3.14"` (floor) + `.python-version` = `3.14` (pin; uv downloads it automatically for new clones). Reflected in DESIGN.md §8.
- **Tests:** `uv run pytest` → 1 passed (`test_product_holds_name_and_category`)
- **Next:** First repo commit (my call) — `.venv/` already gitignored, green test in place. Then: next TDD cycle growing `Product` coverage (e.g. rejects an unknown or empty category), then `Variety` (name unique per product).

---

## 2026-09-06 — Replan: modular monolith, git cleanup, docs updated

- **What:** Replanned the project with a new direction: real-time fruit & vegetable price tracking
  as a **modular monolith** (Python + FastAPI + Pydantic + PostgreSQL + SQLAlchemy 2.0 + Alembic).
  Phase 1 is now the **data core** (models + migrations). Removed an unrequested AI attempt:
  the repo had no commits, so the staged leftovers were cleaned (index reset, unreachable objects
  pruned — nothing of ours was lost). Updated README, DESIGN and ROADMAP to the new direction.
- **Files:** `README.md`, `docs/DESIGN.md`, `docs/ROADMAP.md`, `.gitignore` (+ private `.gentleman/`)
- **Decisions:** modular monolith (no microservices); layers flow `routers → services → models → db`;
  prices are **timestamped events** (append-only history); no users/verdulerías in Phase 1.
- **Tests:** none yet (docs only).
- **Next:** decide the Phase 1 cut (full catalog vs minimal; ingest as a later phase?) and build
  the first model + the first Alembic migration, hand-typed.

---

## 2026-09-01 — Project kickoff

- **What:** Defined the project (VerduPrecios), repo created, README + docs written.
- **Files:** `README.md`, `docs/DESIGN.md`, `docs/ROADMAP.md`, `docs/PROGRESO.md`, `docs/GLOSARIO.md`
- **Decisions:** MVP = MC prices → cheapest / most expensive / in-season; parse real HTML
  (fixture) in Phase 1; normalize to price/kg; rank at product level; season = calendar + price signal.
- **Tests:** none yet (no implementation yet — docs only).
- **Next:** Stage 1 — Models (start with Product + tests).

---

## How to use this log

For each session, add:

```
## YYYY-MM-DD — Short title
- **What:** what you did in ~30 min.
- **Files:** which files changed.
- **Tests:** what tests passed / were added.
- **Next:** the next small step (or "stopped here").
```
