# R8 WebNLG+ relation representation feasibility

This is a validation-only feasibility screen for the preregistered [R8 protocol](../../research/R8_WEBNLG_SEMANTIC_PARSING_PLAN.md). Attempts r1/r2 are preserved as invalid; the complete valid r3 candidate screen is archived at [`results/webnlg_relation_h1_feasibility_20261204_r3/`](../../results/webnlg_relation_h1_feasibility_20261204_r3/). All three B seeds predicted zero positive relations at the frozen threshold and the candidate gate failed; independent verifier attempt 3 passes after two preserved verifier-only corrections. The runner fetches only pinned official English `train` and `dev` XML files; it has no test-split path. WebNLG data terms are CC BY-NC-SA 4.0; see the [source audit](../../research/R8_WEBNLG_CANDIDATE_AUDIT.md). Do not tune on the viewed dev set.

The task is conditional relation extraction: entity inventory and exact mention spans are supplied from the annotated graph. It does not measure entity linking, full semantic parsing, H1 confirmation, H2, or H3. A validation feasibility advance only authorizes a separate preregistered confirmation.

## Environment

The reference CPU environment used for the current code screen has Python 3.12, PyTorch 2.6 CPU, Transformers 4.46, and scikit-learn 1.6. Exact direct package pins are in `requirements.txt`. The pinned DistilBERT model is fetched from Hugging Face at the immutable revision in the protocol; no remote inference endpoint is used. Energy is not measured.

## Commands

Check code fixtures before any dataset payload access:

```sh
.venv-r7/bin/python experiments/webnlg_relation_h1/run_feasibility.py --self-check
```

After the corrected runner and verifier are committed, first run the model-free profile to verify full inventory and quantify pair volume, then start a fresh empty result directory from that clean commit. Do not reuse the incomplete r1 cache:

```sh
.venv-r7/bin/python scripts/profile_webnlg_r8_sample.py \
  --out results/webnlg_relation_h1_sample_profile_20261204_r4
.venv-r7/bin/python experiments/webnlg_relation_h1/run_feasibility.py \
  --run results/webnlg_relation_h1_feasibility_20261204_r3 \
  --registered-commit <REGISTERED_COMMIT> \
  --reuse-source-cache results/webnlg_relation_h1_sample_profile_20261204_r4/source_cache
.venv-r7/bin/python scripts/verify_webnlg_relation_h1.py \
  --run results/webnlg_relation_h1_feasibility_20261204_r3
```

The archive is non-overwriting and includes selected licensed input rows, exact source file hashes, fp16 checkpoint shards capped at 80 MiB, all development predictions, path traces, timing/environment, audit output and a per-file checksum manifest. Predictions and runtime are measured on the in-memory fp32 model; the runner and verifier both require exact saved-label replay from the fp16 shards. Report fp32 parameter bytes separately from serialized checkpoint bytes. It must include the upstream attribution and CC BY-NC-SA 4.0 data notice. A failing feasibility gate is preserved and does not unlock any test payload.
