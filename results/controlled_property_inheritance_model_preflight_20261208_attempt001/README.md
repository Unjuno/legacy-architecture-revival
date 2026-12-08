# Controlled property-inheritance model resource preflight 001

**Status: `PASS_DATA_FREE_RESOURCE_PROFILE` (narrow); full study budget: `UNCERTAIN / NOT CLEARED`.**

The pinned MiniLM-L6-v2 and FLAN-T5-small weight files downloaded and matched their preregistered SHA-256 hashes. Both loaded on the available five-thread CPU host and completed the planned synthetic-input forward passes. This is only a data-free load/forward resource check. No registered examples were generated, no annotations or labels were read, no task metric was calculated, and H1/H2/H3 remain `NOT_RUN`.

## Measurements

| Model / path | Input | Median forward latency | Empirical p95 | Peak worker RSS | Weight bytes |
|---|---:|---:|---:|---:|---:|
| MiniLM encoder, 16 entities | 24 fact sentences, batch 24 | 0.076880 s | 0.083468 s | 406,684 KiB | 90,868,376 |
| MiniLM encoder, 64 entities | 96 fact sentences, batch 96 | 0.242032 s | 0.257975 s | 406,684 KiB | 90,868,376 |
| FLAN-T5-small direct route | 24 facts + 1 query, 249 input tokens, greedy ≤8 new tokens | 0.185959 s | 0.220849 s | 633,928 KiB | 307,867,048 |

Total profile cost was 27.882628 process CPU-seconds and 29.076030 wall-seconds. Parent peak RSS was 361,340 KiB. CUDA was unavailable. Runtime versions: Python 3.12.14, PyTorch 2.6.0+cpu, Transformers 4.46.3, NumPy 2.3.5. Forward measurements used one warmup and five timed repeats. The empirical p95 from five observations is descriptive, not a stable tail-latency estimate.

## Interpretation and limits

The registered resource gate's narrow conditions passed: exact pinned model files, CPU load/forward, and measured profile cost/memory well below its hard cap. **This does not clear the complete study's 21,600 CPU-second budget.** The probe covered only one 16-entity FLAN input and MiniLM batches of 24 and 96 facts. It did not measure registered-scale batch scheduling, the model fit, extraction for every KB, a full query workload, the direct teacher over a dataset, end-to-end routes, or update costs. Straight-line extrapolation would be particularly unreliable because batching and repeated-query reuse change per-example cost. Do not call this a study-wide budget pass or use it to infer efficiency.

The archived profile JSON is the raw measurement record. Model outputs were retained only as token counts and hashes; downloaded weights were temporary and deleted after the profile. `SHA256SUMS` binds the raw report and this readme. No historical results were overwritten.

## H / T / D / C / U

- **H:** The exact pinned MiniLM and FLAN-T5-small artifacts can load and perform the frozen minimal CPU forward workloads within the local resource envelope.
- **T:** Download pinned revisions, verify weight hashes, then run isolated CPU workers on a tiny in-memory synthetic world; do not read annotations.
- **D:** Both hashes match; both workers pass; total measured process CPU <21,600 s and parent/worker RSS <12 GiB.
- **C:** Hub/runtime compatibility, memory pressure, and CPU contention could affect load; tiny inputs do not represent registered-scale batching or fitting.
- **U:** No accuracy, extraction adequacy, complete-path latency, throughput, study-scale cost, or H1/H2/H3 evidence. Historical failure causes remain untested.

## Next step

Before generating registered data, freeze a second data-free scale profile that measures MiniLM feature extraction and FLAN direct/extraction calls using the intended batch schedule at the exact per-seed world/query counts, plus at least one real training-fit step and a defensible fit-time projection. If the 21,600 CPU-second limit cannot cover the registered five-seed study, record a pre-data sample-count amendment with a justified reduced design or register `NOT_RUN_BUDGET_EXCEEDED`; do not silently shrink it. Then freeze the fit/scorer/serving path and independent replay before generating train/development data.
