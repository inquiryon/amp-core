# Changelog

## 0.0.2

- **Behavior change: fail-closed missing input under `allow_when`.** For hard criteria the
  fallback is now the value that triggers (`block_when` -> true, `allow_when` -> false), so a
  missing/null/malformed input, a compute error, or an unavailable/failing LLM routes to
  `require_human` under both semantics. Previously `allow_when` hard criteria failed open.
- Hard hybrid criteria now use that fail-closed fallback for the LLM half, and for the compute
  half when its formula is non-empty. A hard hybrid whose params lack `command` now triggers
  instead of skipping the LLM.
- Soft criteria are unchanged.
