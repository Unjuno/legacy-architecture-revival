# Local generator runtime availability audit (2026-12-26)

Status: **NO LOCAL PRETRAINED TEXT GENERATOR READY; NO MODEL OR DATA ACCESSED**.

## Method and result

The audit script reads filenames/sizes beneath the repository, `/workspace/library-files`, `/workspace/shared`, and the local Hugging Face cache. It checks Python import availability for Torch, Transformers, Tokenizers, SentencePiece, Safetensors, ONNX Runtime, Accelerate and llama.cpp. It makes no network requests and opens no model weights.

The repository contains 47 model-like files: 44 `.joblib` artifacts from task-specific classical/MLP experiments and three `.pt` RGCN checkpoints. The two additional local roots contain no model-like files. The Hugging Face cache directory exists but has no snapshots or model configuration/tokenizer files. The required text-generation runtime imports are absent: `torch`, `transformers`, `tokenizers`, and `sentencepiece` are unavailable. No local pretrained text generator is ready to run.

The existing R80 protocol specifies `google/flan-t5-small` at pinned revision `0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab`, but its runner requires local model files and the exact registered task data are missing from the current checkout; the R80 availability report records the missing data/dependency blockers. Therefore R80 artifacts were not repurposed and no external model/API was used for R113–R116. Small MLPs trained from project-generated classical targets remain the available structural/function-table predictors; they are not described as pretrained generative models.

## Reproduction

```sh
python scripts/audit_local_generator_runtime.py --out results/local_generator_runtime_availability_20261226_attempt001/runtime_audit.json
```

Raw inventory: [runtime_audit.json](../results/local_generator_runtime_availability_20261226_attempt001/runtime_audit.json). Related prior blocker: [R80 environment availability](../results/r80_revalidation_20261226_attempt002/README.md). This is a point-in-time local inventory, not a claim that a public model cannot be downloaded or that a future locally provisioned runtime is impossible.
