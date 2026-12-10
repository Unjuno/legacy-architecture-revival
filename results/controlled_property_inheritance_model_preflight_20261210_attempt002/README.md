# Controlled property-inheritance pinned-model preflight — attempt 002

**Status: `PASS_DATA_FREE_RESOURCE_PROFILE` (narrow); H1/H2/H3: `NOT_RUN`.** This is a fresh execution of the already registered data-free CPU preflight plan on 2026-12-10. It does not replace or overwrite attempt001.

## H / T / D / C / U

- **H:** The pinned MiniLM and FLAN-T5-small artifacts load and execute the frozen synthetic-input forwards on the available CPU host within the preflight limits.
- **T:** Run `scripts/profile_controlled_property_models.py --report results/controlled_property_inheritance_model_preflight_20261210_attempt002/model_profile.json --threads 5`. The script downloads only the pinned revisions into a temporary directory, checks each weight file against the preflight Hub LFS SHA-256, runs isolated CPU workers on synthetic in-memory inputs, retains only token counts and output hashes, and deletes temporary model files.
- **D:** PASS if both weights match, both CPU workers complete, total process CPU is below 21,600 seconds, and parent and worker peak RSS are below 12 GiB.
- **C:** This tiny profile does not exercise fitted models, full registered workloads, extraction correctness, all integrated runner paths, end-to-end replay, or sustained host contention.
- **U:** It establishes resource feasibility only for the measured smoke inputs. It is not a full study-budget pass, model-adequacy result, speedup claim, or H1/H2/H3 result.

## Measurements

| Item | Result |
|---|---:|
| MiniLM weight | 90,868,376 bytes; SHA-256 `53aa51172d142c89d9012cce15ae4d6cc0ca6895895114379cacb4fab128d9db` |
| FLAN-T5-small weight | 307,867,048 bytes; SHA-256 `495fa51e204676f1a857a9fc13c4c89f3f5ba9f480b898cebca02add25e6d749` |
| Total process CPU | 23.992288 s |
| Total wall time | 27.716080 s |
| Parent peak RSS | 351,796 KiB |
| Maximum isolated worker peak RSS | 634,512 KiB |
| MiniLM 16-entity median forward | 0.073843 s |
| MiniLM 64-entity median forward | 0.161801 s |
| FLAN-T5-small, one question median forward | 0.166095 s |
| CUDA | unavailable; both workers used CPU |

Runtime details and full repeated timings are in [`model_profile.json`](model_profile.json). Empirical p95 is based on five repeats and is descriptive only. Profile outputs retain token counts/hashes, never generated answer text.

The observed batch sizes were 24 facts (312 padded input token IDs) and 96 facts (1,248 padded input token IDs) for MiniLM; FLAN used 249 input tokens. Runtime versions were Python 3.12.14, PyTorch 2.6.0+cpu, Transformers 4.46.3, and NumPy 2.3.5 on Linux x86-64.

## Reproduction

From the repository root, run the command above with an unused output path under this attempt directory. Verify the immutable artifacts with:

```sh
sha256sum -c results/controlled_property_inheritance_model_preflight_20261210_attempt002/SHA256SUMS
```

No registered examples, annotations, labels, training, task scores, or confirmation data were accessed. The broader resource profile in Amendment 007B remains the existing study-scale projection; this run only revalidates pinned model loading and the narrow frozen forward workload in the current environment. The integrated five-seed runner still requires independent exact-commit source review before registered data generation.
