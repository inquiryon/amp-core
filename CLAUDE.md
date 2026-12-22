# amp-core (inquiryon-amp-core)

The public governance kernel for AMP: a versioned policy schema, deterministic policy evaluation (`run_eval_policy`), a constrained expression interpreter, the transport-neutral `DecisionProvider` contract, and policy stores.
Python 3.10+, **zero runtime dependencies** (an optional `schema` extra adds `jsonschema`). Other packages build on it; this repo stays small and standalone. Start with `README.md` and `CONTRIBUTING.md`.

## Commands
```bash
pip install -e ".[dev]"      # pytest, jsonschema, tomli
pytest -q                    # the whole suite (a few seconds)
bash scripts/check_release_hygiene.sh .     # must pass before anything is pushed
```
CI (`.github/workflows/ci.yml`) runs `pytest` on Python 3.10 and 3.12 and the hygiene script.

## Hard rules
1. **No new runtime dependency, and no web, database, billing, identity or analytics code.** `tests/test_architecture_rules.py` fails the build on forbidden imports (Flask, database drivers, `requests`, `stripe`, cloud SDKs, ...). Do not edit that list to make a change pass.
2. **Deterministic and fail-closed.** Inject `Clock` and `IdGenerator` for reproducible tests; a hard criterion that cannot be evaluated resolves to human review; a provider failure, timeout or invalid output falls back to `require_human`; a provider cannot override a
   non-overridable policy outcome.
3. **Policy expressions never run arbitrary Python.** The interpreter in `inquiryon_amp_core.expr` is an AST whitelist; changes need tests in `tests/test_expr_safety.py` for escapes and resource abuse.
4. **Behaviour is pinned by characterization fixtures** (`tests/fixtures`, `test_characterization_parity.py`). A behaviour change ships as an explicit, separately fixtured decision, with the parity tests updated deliberately and the change described in the commit (and a `CHANGELOG.md` entry once the repo has one; `CONTRIBUTING.md` asks for it). The `DecisionProvider` interface and `conformance.py`
   are a public contract: downstream implementations are tested against them.
5. **Public hygiene.** No secrets, internal URLs or host names, personal or customer identifiers (real or realistic) anywhere, including tests, fixtures and docs. `scripts/check_release_hygiene.sh` enforces it; read the patterns before adding fixtures.
6. **Commits need a DCO sign-off:** `git commit -s`. Messages are clean, with no AI attribution lines. Push only when the owner asks.

## Layout
`src/inquiryon_amp_core/`: `evaluator.py` (evaluation, hard/soft aggregation, `block_when` / `allow_when`), `expr/` (the interpreter), `providers.py` (`DecisionProvider` and safety wrapper), `stores.py` (in-memory and file stores),
`interfaces.py` (extension points: audit sink, clock, ids, work item store, identity, notification, callbacks), `schema.py` and `contracts/schemas/v0.json` (language-neutral JSON Schemas), `conformance.py` (provider conformance suite).
Tests: `tests/` (evaluator, expressions, providers, stores and schema, architecture rules, characterization parity).
