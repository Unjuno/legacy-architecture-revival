# NatLog full-path preflight amendment001 — rerun after comparator error

Date: 2026-12-10. Status: **PREDECLARED BEFORE ATTEMPT002; NO NEW ROUTE OUTPUT.** Attempt001 is preserved as `FAIL_RUNNER_ERROR_NO_CASE_RESULT`; its Python runner accessed `observed["relation"]` while the stage record uses `composed_relation`, raised `KeyError`, and emitted no case JSON.

Attempt002 reuses the exact two sentence pairs, synthetic extension sets, expected signs/relations/answers, parser asset, five-label table, route order, and pass threshold from [the original plan](NATLOG_FULL_PATH_SYNTHETIC_PREFLIGHT_20261210.md). It changes only the output comparator to compare the registered expected key `relation` against `composed_relation` in the observed result. The original runner and error are retained in [attempt001](../results/natlog_fullpath_synthetic_20261210_attempt001/README.md). No case, label, threshold, resource boundary, or adapter behavior is changed. This is a new exploratory rerun, not a retroactive alteration of attempt001.

**H:** The same two full synthetic paths terminate and produce the registered UP/`@`/YES and DOWN/`A`/NO outputs.

**T:** Run a separately named frozen runner with only the comparator key corrected; capture both complete outputs and per-stage timings.

**D:** `PASS_ROUTE_WIRING_ONLY` requires both cases and all previously registered stage expectations to match. Any mismatch or runner error is FAIL; setup failure is NOT_RUN. No efficiency conclusion follows.

**C/U:** Same as the original plan: authored two-case inputs and supplied gold lexical sets can make the route look more complete than it is; this does not measure linguistic coverage, learned representation, benchmark accuracy, runtime advantage, or historical fidelity.
