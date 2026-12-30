# Controlled property-inheritance model resource preflight 001

Registered 2026-12-08 before downloading model weights or running a model forward pass. This profile is data-free and is not H1/H2/H3 or a model-adequacy test.

## H / T / D / C / U

- **H:** The exact public Apache-2.0 MiniLM and FLAN-T5-small revisions identified in the study preregistration can be loaded on the five-core CPU host and process a representative frozen synthetic fixture within the 21,600 process-CPU-second / 12-GiB peak-RSS study cap.
- **T:** Download only the pinned revisions and tokenizer/config files to a temporary local directory, verify `model.safetensors` SHA-256 against the preflight Hub LFS metadata, then launch isolated CPU workers. MiniLM processes one complete 16-entity and one 64-entity fact list as a batch using tokenizer truncation at 64 tokens and attention-mask mean pooling; five timed forwards after one warmup per scale. FLAN-T5-small gets the complete 16-entity fact list plus the first fixed-form query in the exact prompt frozen in the script, max input 512 tokens, deterministic greedy decoding, max 8 new tokens; one warmup plus five timed runs. It writes only token counts/output-token digest, never generated answer text. The fixture uses generator seed 11, train partition, world index 0 and is held in memory; no annotations, labels, optimizer, training, or task accuracy are read or recorded.
- **D:** `PASS_DATA_FREE_RESOURCE_PROFILE` only if both model files match pinned LFS SHA-256, both models load successfully on CPU without CUDA, each isolated peak RSS is <12 GiB, and total measured process CPU for download/load/forwards is <21,600 s. Record wall/process CPU, per-model load and forward times, input token counts, local artifact hashes and bytes, Python/library versions, thread settings, and host details. A source/download/load failure is `NOT_RUN_SOURCE_OR_RUNTIME_BLOCKED`; a budget breach is `NOT_RUN_BUDGET_EXCEEDED`. No performance gate for H1/H2/H3 is tested here.
- **C:** Hub/API availability at the prior metadata check may have changed; tokenizer/runtime incompatibility, missing files, or CPU contention can invalidate a previous size-based estimate. A synthetic fixture can understate full dataset length or training cost.
- **U:** This does not measure fine-tuning, relation extraction quality, direct answer accuracy, full study time, end-to-end speedup, or architecture efficiency. Model weights are deleted with the temporary directory after the profile; hashes and metadata remain archived.

## Data and budget boundary

No registered train/development/confirmation data are generated. The temporary profile world is a mechanics fixture only, and only `inputs.story`/`inputs.questions` are passed to the models. Do not use output token text to tune prompts. If the recorded cost projects the frozen initial dataset over budget, amend sample counts before generating any registered partition.

## Resource-gate clarification

The archived [model preflight 001](../results/controlled_property_inheritance_model_preflight_20261208_attempt001/README.md) passes only the pinned-artifact CPU load and tiny forward gate. It does **not** clear the 21,600 CPU-second full-study cap. Study-scale batching, fitting, direct-teacher inference, extraction, and complete serving paths remain unprofiled. Before any registered data generation, complete the separately registered [scale and fit budget profile](CONTROLLED_PROPERTY_INHERITANCE_SCALE_BUDGET_PLAN_001.md), freeze the actual study counts, and record any pre-data amendment. No result from the tiny smoke may be extrapolated as an efficiency claim.
