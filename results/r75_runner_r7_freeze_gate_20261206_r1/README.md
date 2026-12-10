# R75 runner v8 r7 freeze-gate probe — attempt 001

Status: **EXPECTED REFUSAL / FREEZE GATE ACTIVE / NO DATA OR MODEL ASSET OPENED** (2026-12-06).

## H / T / D / C / U

- **H:** The R75 H1 runner rejects the current draft r7 registry at its human-review freeze gate before attempting to verify a development archive or open pinned model assets.
- **T:** Invoke the registered development stage using the exact r7 registry, deliberately nonexistent development/model paths, and a fresh output path. Preserve process output and exit code.
- **D:** Expected result is nonzero exit with the specific “template registry has not passed human review and freeze audit” error; the nonexistent archive/model paths are not reached and the output path remains absent.
- **C:** This is a fail-closed guard probe, not an evaluation. It does not test other malformed registries, valid frozen registries, corpus correctness, or access controls outside this call path.
- **U:** It establishes no template semantics, model behavior, H1/H2/H3, performance, or historical cause. The environment libraries are imported by the runner module before `main`; the probe verifies ordering of data/model asset access, not process startup independence from those installed libraries.

## Observed result

The runner exited **1** with:

```text
RuntimeError: R75 runner blocked: template registry has not passed human review and freeze audit
```

stdout was empty. The designated output directory was absent after the attempt. Both supplied development and model directories were intentionally nonexistent; the runner checks the r7 registry first, before `verify_archive(...)` and `load_model(...)` in its scored path. The full stdout, stderr, and exit code are saved in this archive. The current registry SHA-256 is `3e9e1ddca1e0c41dbea473c2459bd5e96409d539ebe9f81420d7e041ca78dd50`.

## Reproduction

Run from repository root; `/tmp/R75_NONEXISTENT_DEVELOPMENT_ARCHIVE`, `/tmp/R75_NONEXISTENT_MODEL_ASSETS`, and `/tmp/r75_r7_freeze_gate_probe_output` must not exist before the probe.

```bash
/tmp/r75env/bin/python scripts/run_faustus_r75_h1.py \
  --stage development \
  --registry experiments/faustus_r75/template_registry_candidate_v8_r7.json \
  --development /tmp/R75_NONEXISTENT_DEVELOPMENT_ARCHIVE \
  --model-dir /tmp/R75_NONEXISTENT_MODEL_ASSETS \
  --output /tmp/r75_r7_freeze_gate_probe_output
```

The nonzero exit is the registered expected outcome for this draft registry. No benchmark examples, train rows, validation rows, confirmation data, model outputs, or fitted heads were created. The 140 independent semantic decisions remain pending; registry status remains `FAIL_DO_NOT_GENERATE`.
