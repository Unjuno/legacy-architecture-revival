# R75 caller-level gate verification — attempt 002

Status: **PASS_CALLER_REFUSAL / NO OUTPUTS CREATED / NO DATA GENERATED** (2026-12-07).

## H / T / D / C / U

- **H:** In the locked R75 environment, the development generator and H1 runner reject unreviewed r7 before data/model reads or output creation.
- **T:** The disposable Python 3.12.14 venv `/tmp/r75_locked_env_006` was synchronized with hash verification against the repository's `experiments/faustus_r75/requirements-lock.txt`. Source commit at execution: `acefc0f` (plan 006). The generator was called with r7 and output `/tmp/r75_caller_gate_gen_acefc0f`; the H1 runner used the same r7, nonexistent development/model placeholders, and output `/tmp/r75_caller_gate_run_acefc0f`. Neither output existed beforehand.
- **D:** **PASS_CALLER_REFUSAL.** Both commands exited 1. The generator raised `generation blocked by registry gate` with `FAIL_DO_NOT_GENERATE`; the runner raised `R75 runner blocked: template registry has not passed human review and freeze audit`. Both output paths remained absent. Unlike attempt 001, the runner imported pinned ONNX Runtime and reached the registry gate.
- **C:** This confirms the negative development path only. It does not exercise a passing registry, confirmation workflow, archive-verification gates, or model execution. The runner stopped before reading the nonexistent development/model placeholders.
- **U:** One host, one r7 input. No task rows, labels, fits, predictions, corpus, or model assets were generated or read. Exact stderr/stdout and the venv package listing are archived.

Attempt 001's environment failure remains preserved separately. Reproduction uses the frozen [plan 006](../../../research/R75_CALLER_GATE_VERIFICATION_PLAN_006.md) and exact locked requirements. Source hashes are in [`SOURCE_SHA256SUMS`](SOURCE_SHA256SUMS).

## Reproduction commands

```bash
uv venv --python python3.12 --system-site-packages /tmp/r75_locked_env_006
uv pip sync --python /tmp/r75_locked_env_006/bin/python --require-hashes --no-cache experiments/faustus_r75/requirements-lock.txt
/tmp/r75_locked_env_006/bin/python scripts/generate_faustus_r75_data.py \
  --generate-development \
  --registry experiments/faustus_r75/template_registry_candidate_v8_r7.json \
  --output /tmp/r75_caller_gate_gen_acefc0f
/tmp/r75_locked_env_006/bin/python scripts/run_faustus_r75_h1.py \
  --stage development \
  --registry experiments/faustus_r75/template_registry_candidate_v8_r7.json \
  --development /tmp/r75_caller_gate_missing_dev_acefc0f \
  --model-dir /tmp/r75_caller_gate_missing_model_acefc0f \
  --output /tmp/r75_caller_gate_run_acefc0f
```

Both commands exited 1 at the registry gate. The two output paths remain absent. The pinned runtime versions include Python 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0, ONNX Runtime 1.32.0, and tokenizers 0.23.3.
