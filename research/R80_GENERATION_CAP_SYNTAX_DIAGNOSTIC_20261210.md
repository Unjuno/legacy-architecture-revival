# R80 generation-cap versus compiler failures (2026-12-10)

Status: **POSTHOC, DEVELOPMENT-ONLY DIAGNOSTIC; NOT H1/H2/H3**. This audit reads only the six saved HAILFINDER development generations from R80 attempt001. The dev set was already opened and is not confirmation. No model was fitted, no thresholds changed, and no new data were accessed.

## H / T / D / C / U

- **H:** The 256-token generation ceiling may explain at least part of the R80 generated-program failures.
- **T:** For every one of the 1,122 saved component generations, compile its generated text individually through the archived ProbLog 2.3.0 environment and cross-tabulate status by sequence length. Runner calls `generate(max_new_tokens=256)` and records output sequence length including the T5 decoder-start token; length >=257 is treated as reaching the configured allowance. Token IDs were not saved, so reaching the allowance does not establish whether EOS was emitted at the boundary.
- **D:** The ceiling is a sufficient explanation only if below-limit generations are otherwise compiler-valid and the downstream component-combination failures are absent. **Outcome: REJECTED as a sufficient explanation.** It may still contribute to some records.
- **C:** The main failure may arise from incorrect learned symbol/structure mappings, poor fit, incompatible independently generated components, generation length, target noise, or multiple causes. Standalone compilation is weaker than semantic or full-route validity.
- **U:** This is a posthoc descriptive analysis of one already-opened public development network, not a causal intervention. It does not identify the training failure mechanism, establish generalization, or test any architecture-wide limit.

## Results

Across 1,122 generations, 215 reached the configured sequence-length allowance; all 215 failed standalone ProbLog construction (200 `ParseError`, 12 `UnmatchedCharacter`, one `UnexpectedCharacter`, two `GroundingError`). Among the 907 below-limit generations, 784 still failed construction (`ParseError` 353, `UnmatchedCharacter` 333, `UnknownClause` 93, `GroundingError` 5); 123 built successfully in isolation. Thus the cap alone cannot explain the aggregate failure.

The parent attempt independently found all 372 joined answer routes unusable across six method/seed cells: each cell has 0/60 numeric-correct answers and 0/60 solver-valid numeric queries. Some individually constructible premise or QE generations therefore did not yield a compatible answer path when paired. This supports keeping output syntax/termination and cross-component symbol/semantic alignment as separate failure dimensions. It does **not** show that either one caused training failure.

## Reproduction and provenance

```sh
/tmp/legacy-r80-verify-venv/bin/python experiments/r80_quite_h1/audit_generation_cap_vs_syntax.py \
  --run-dir results/r80_quite_h1_run_20261206_attempt001_partial \
  --out results/r80_generation_cap_syntax_audit_20261210_attempt001/audit.json
```

The aggregate report contains no generated source text or identifiers. It records source/output hashes, method/seed/type cells, cap counts and standalone ProbLog construction status. The run is exploratory because the question was posed after observing the all-route failure. Confirmation and official test remain unopened. See [attempt001](../results/r80_generation_cap_syntax_audit_20261210_attempt001/README.md) and [original screen](../results/r80_quite_h1_run_20261206_attempt001_partial/README.md). The overall research objective remains ACTIVE / NOT COMPLETE.
