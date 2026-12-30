# Local generator runtime availability — attempt001

**Disposition: `NO_LOCAL_PRETRAINED_TEXT_GENERATOR_READY`.** The read-only inventory found no HF model snapshots/config/tokenizer files and the runtime lacks Torch, Transformers, Tokenizers and SentencePiece. Existing repository weights are experiment-specific `.joblib` models and three RGCN `.pt` checkpoints, not a ready text generator. No network call, model download, external API, or data access occurred.

See the [research audit](../../research/LOCAL_GENERATOR_RUNTIME_AVAILABILITY_AUDIT_20261226.md) and [raw inventory](runtime_audit.json). Reproduce with `python scripts/audit_local_generator_runtime.py --out results/local_generator_runtime_availability_20261226_attempt001/runtime_audit.json`.
