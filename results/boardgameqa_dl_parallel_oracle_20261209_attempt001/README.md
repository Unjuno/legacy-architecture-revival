# Ground `DL(∂_{||})` oracle mechanics — attempt 001

Status: **`PASS_MECHANICS_ONLY`; FINITE-GROUND AUTHORED FIXTURES ONLY.**

## H / T / D / C / U

- **H:** A transparent implementation of the positive ground `Δ`, `λ`, and `∂_{||}` closure rules can reproduce hand-calculated fixture closures and query labels.
- **T:** Run the prototype on nine authored fixtures covering facts, ordinary defeasible inference, strict chaining, priority, symmetric unresolved conflict, team defeat, ambiguity propagation, and finite-domain witness/no-witness grounding. Compare the full three closure sets with fixture-known answers.
- **D:** Pass if every fixture's `Δ`, `λ`, and `∂_{||}` sets and three-way answer equal its hand-written expectation. The gate is mechanics only; it does not validate the whole formalism or benchmark labels.
- **C:** The source equations may have been misread, the fixture expectations may share the same error, and the implementation is not compared to an exact independent `DL(∂_{||})` engine. Silkie cross-checks only related Billington variants at the final-label level.
- **U:** No negative proof tags, non-ground rule parser, generic existential semantics, defeater-specific fixture, conformance suite, performance profiling, or BoardgameQA data were used. The body-variable grounding adapter is illustrative only.

## Result

All **9/9** fixture closure triples and labels match their hand-written expectations. Iteration counts for Δ/λ/∂ closure are recorded in [closure_report.json](closure_report.json). This is `PASS_MECHANICS_ONLY`, not a semantic-oracle PASS, H1/H2/H3 result, efficiency measurement, or evidence about historical failure causes.

Fixtures F1–F7 also received a separate outcome-only cross-check against pinned `mpomarlan/silkie` (BSD-2-Clause), archived in [attempt003](../boardgameqa_silkie_fixture_crosscheck_20261209_attempt003/README.md). That implementation uses related Billington variants and does not expose the same closures, so it provides corroboration for simple outcomes rather than exact independent validation.

## Reproduction and artifacts

```bash
python scripts/check_boardgameqa_dl_parallel_fixtures.py \
  > /tmp/boardgameqa_dl_parallel_closures.json
```

- Implementation: [oracle.py](../../experiments/boardgameqa_dl_parallel/oracle.py)
- Fixture runner: [check_boardgameqa_dl_parallel_fixtures.py](../../scripts/check_boardgameqa_dl_parallel_fixtures.py)
- Raw output: [closure_report.json](closure_report.json)
- File hashes: [SHA256SUMS](SHA256SUMS)
- Environment: Python 3.12.14, standard library only.

No benchmark payload, model, or external solver was used in this run. Do not call this prototype a validated BoardgameQA oracle until formal-source review covers the unsupported syntax and label-generation correspondence.
