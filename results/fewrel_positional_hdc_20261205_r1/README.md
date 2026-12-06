# R23 position-bound HDC train-only result

Status: **INDEPENDENT AUDIT PASS; H1 FAIL for this registered representation.** This is a train-only result on FewRel 1.0. The public validation split and hidden test were not downloaded or accessed. It does not establish general HDC limitations, H2, H3, or historical failure causation.

## Preregistered comparison

R23 changed only the instance representation while holding 5-way/5-shot class-prototype bundling and cosine retrieval fixed. A is the R22 SHA256-hashed word/character n-gram HDC representation. B is deterministic bipolar token hypervectors cyclically permuted by original token position, with head/tail spans collapsed to role tokens with distinct offsets, bundled over the sentence. The exact frozen protocol and source are committed at `7ad4896`; the protocol required excluding all 885 source IDs from R22. It generated 120 episodes (four seed clusters × 30), 50 queries per episode.

## Result

| Measure | A: lexical n-gram HDC | B: role/position HDC |
|---|---:|---:|
| Mean episode accuracy | 63.18% | 29.98% |
| Queries | 6,000 | 6,000 |
| Encoded feature vectors | 8,165 | 8,165 |
| Encoding wall time | 6.89 s | 4.12 s |
| Episode prototype/query wall time | 0.098 s | 0.094 s |
| Peak process RSS (whole run) | 1,603,684 KiB | 1,603,684 KiB |
| In-memory vector arrays (float32) | 326.6 MB | 326.6 MB |

Paired episode accuracy difference B−A is **−33.20 percentage points**. The 10,000-resample hierarchical bootstrap (seed 20261205; resample four seed clusters, then episodes within clusters) gives 95% CI **[−35.73, −30.50] pp**. B is below the absolute 50% H1 floor and the interval is below the preregistered +5 pp effect threshold. Therefore H1 is **FAIL** for this position/role-bound encoder. The independent verifier reconstructed the source exclusions, episode manifest, both representation paths and all 12,000 method/query predictions without importing the runner; all predictions match. A post-hoc descriptive per-relation analysis is archived separately; it was not used to change the frozen decision.

The B token hypervector cache occupies 801,840,000 bytes in this implementation, in addition to 326,600,000 bytes of per-instance float32 vectors. This dominates the measured memory footprint. A’s n-gram vector construction is slower in this CPU/NumPy implementation, but B has substantially lower accuracy and a large token codebook; this is not an efficiency advantage or H2 result. Timings are a single unpinned pass in one Python process (AMD EPYC 9V74, Linux x86_64, Python 3.12.14, NumPy 2.3.5), without warmup or batch sweep; the runner did not constrain threads, and the whole-run peak RSS combines both methods and the codebook. Environment inventory was collected post-run and is explicitly marked as such. These measurements are descriptive and cannot support a comparative efficiency decision. Hardware-level energy and clock conditions were unavailable.

## Interpretation and limits

The result rejects the registered random token-ID plus positional permutation/bundling representation on this FewRel train-only episode sample. The design discards the entity surface tokens inside each mention and uses random, non-semantic token vectors. The much stronger n-gram result is consistent with useful local lexical/collocation overlap in this task, but the experiment does not isolate that cause. Do not post-hoc add mention tokens, change position encoding, or tune on these episode IDs. A materially different encoder requires a new preregistration and fresh evaluation split. H1’s broader claim, H2 attention-free performance preservation, H3 against an adequately tuned neural comparator, public-validation behavior, and hidden-test performance are **NOT_RUN**.

## Post-hoc descriptive analysis and protocol deviations

The frozen runner did not save similarity margins, so tie frequency is **NOT_RECORDED**. Per-relation confusion counts and precision/recall/F1 were derived post hoc from the archived class labels and audited predictions in `descriptive_analysis.json`; they do not alter H1. The protocol also proposed warmups, batch-size sweeps, and method-isolated memory; the one-pass runner did not collect these. Timing and memory conclusions therefore remain descriptive only.

## Reproduction and provenance

- Data: author-pinned FewRel `train_wiki.json`; Git blob `4fee283724b455bab1fcbf76bfdef02283bb44f5`; SHA-256 `8e9e58a05d559be773cbe18a8d4a16ba17e6d397663f9f05a056f894a94b92c1`; CC BY-SA 4.0 (cite Han et al. 2018, DOI 10.18653/v1/D18-1514). Raw sentence data are not committed.
- Runner: [`experiments/r23_fewrel_position_hdc/runner.py`](../../experiments/r23_fewrel_position_hdc/runner.py).
- Independent verifier: [`scripts/verify_r23_fewrel_position_hdc.py`](../../scripts/verify_r23_fewrel_position_hdc.py).
- Preregistration: [`research/R23_FEWREL_POSITIONAL_HDC_PLAN.md`](../../research/R23_FEWREL_POSITIONAL_HDC_PLAN.md).
- Machine-readable raw predictions/episodes: `train_only.json`; independent report: `independent_audit.json`; post-hoc per-relation metrics/confusion: `descriptive_analysis.json`; post-run hardware note: `environment_addendum.json`.
