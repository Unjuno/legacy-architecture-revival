# R8 WebNLG+ relation representation feasibility

This is a validation-only feasibility screen for the preregistered [R8 protocol](../../research/R8_WEBNLG_SEMANTIC_PARSING_PLAN.md). It has **not been run**. The scripts fetch only the pinned official English `train` and `dev` XML files; there is no test-split path in the runner. WebNLG data terms are CC BY-NC-SA 4.0; see the [source audit](../../research/R8_WEBNLG_CANDIDATE_AUDIT.md).

The task is conditional relation extraction: entity inventory and exact mention spans are supplied from the annotated graph. It does not measure entity linking, full semantic parsing, H1 confirmation, H2, or H3. A validation feasibility advance only authorizes a separate preregistered confirmation.

## Environment

The reference CPU environment used for the current code screen has Python 3.12, PyTorch 2.6 CPU, Transformers 4.46, and scikit-learn 1.6. Exact direct package pins are in `requirements.txt`. The pinned DistilBERT model is fetched from Hugging Face at the immutable revision in the protocol; no remote inference endpoint is used. Energy is not measured.

## Commands

Check code fixtures before any dataset payload access:

```sh
.venv-r7/bin/python experiments/webnlg_relation_h1/run_feasibility.py --self-check
```

After the runner and verifier are committed, start a fresh empty result directory from that clean commit. The first attempt r1 and its source API interruption are preserved; this restart reuses its pinned train/dev files only after verifying all sizes and SHA-256 hashes:

```sh
.venv-r7/bin/python experiments/webnlg_relation_h1/run_feasibility.py \
  --run results/webnlg_relation_h1_feasibility_20261204_r2 \
  --registered-commit <REGISTERED_COMMIT> \
  --reuse-source-cache results/webnlg_relation_h1_feasibility_20261204_r1/source_cache
.venv-r7/bin/python scripts/verify_webnlg_relation_h1.py \
  --run results/webnlg_relation_h1_feasibility_20261204_r2
```

The archive is non-overwriting and includes selected licensed input rows, exact source file hashes, models, all development predictions, path traces, timing/environment, audit output and a per-file checksum manifest. It must include the upstream attribution and CC BY-NC-SA 4.0 data notice. A failing feasibility gate is preserved and does not unlock any test payload.
