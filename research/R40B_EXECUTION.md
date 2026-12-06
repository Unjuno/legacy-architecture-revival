# R40b execution and reproduction

R40b is an H2-only, one-time confirmation on the official bAbI Task 3 test member. Follow [the preregistration](R40B_H2_TEST_CONFIRMATION_PREREGISTRATION.md) and [environment amendment](R40B_SOURCE_AMENDMENT_001.md). Do not decode, preview or score the test member before the code freeze and committed `input_manifest.json`.

## Reconstruct the pinned CPU environment

```bash
python -m venv .venv-r40b
.venv-r40b/bin/pip install -r experiments/babi_task03_h1_h2_h3/requirements-lock.txt
curl -L --fail -o /tmp/en_core_web_sm-3.8.0-py3-none-any.whl https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl
sha256sum /tmp/en_core_web_sm-3.8.0-py3-none-any.whl
.venv-r40b/bin/pip install /tmp/en_core_web_sm-3.8.0-py3-none-any.whl
```

The expected model wheel SHA-256 is `1932429db727d4bff3deed6b34cfc05df17794f4a52eeb26cf8928f7c1a0fb85`. R40b checks this pinned revision and a canonical model tree digest excluding generated `__pycache__` bytecode; the original R40 environment digest included path-dependent bytecode and is retained unchanged.

## Pre-score code freeze and input hash

Before any test member read:

1. Verify the code manifest: `sha256sum -c research/R40B_SOURCE_SHA256SUMS.txt` (from repository root).
2. Run synthetic-only guards: `python scripts/smoke_r40b_h2_worker.py --output /tmp/r40b-worker-smoke-new` and `python scripts/smoke_r40b_h2_analysis.py --output /tmp/r40b-analysis-smoke-new`. These use only project-authored fixtures; choose fresh output paths.
3. Commit the R40b source manifest and scripts. The working tree must be clean.
4. Hash the test member as bytes only: `.venv-r40b/bin/python scripts/freeze_r40b_test_input.py`.
5. Commit `results/r40b_h2_test_confirmation_20261206_r1/input_manifest.json` and its provenance before scoring. The manifest must say `decoded_or_parsed: false` and `scored: false`.

## One-time score, replay and decision

Run once, with no concurrent timed workloads:

```bash
.venv-r40b/bin/python scripts/run_r40b_h2_confirmation.py
.venv-r40b/bin/python scripts/verify_r40b_h2_confirmation.py
.venv-r40b/bin/python scripts/analyze_r40b_h2_confirmation.py
.venv-r40b/bin/python scripts/verify_r40b_bootstrap.py
```

The runner launches D and each frozen C seed in separate fresh processes. C workers verify the frozen environment through package metadata and the canonical model tree without importing spaCy. They save per-query answers and timings. The replay independently reparses the test source, recomputes D/C events and answers, checks row coverage, accuracy, timing summaries and runtime-module claims. The bootstrap verifier independently recomputes the stored 10,000 paired story-cluster draws. The analyzer applies the frozen H2 criteria and distinguishes PASS, FAIL, UNCERTAIN and NOT_RUN.

The runner writes a fail-closed `attempt.json` before starting. If scoring is interrupted or any route output appears without a completed profile, preserve the attempt and do not rerun the test. Commit raw source bytes, per-route predictions, timing samples, worker/resource records, replay, draws, environment, reports and checksums. Energy was not measured unless a hardware meter becomes available.
