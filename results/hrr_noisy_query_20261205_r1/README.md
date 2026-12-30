# R4c r1: noisy distributed query mechanism diagnostic

Status: **ACCURACY ARCHIVE AUDITED; TIMING INVALID FOR COMPARISON.** R1 ran the frozen protocol on 750 synthetic episodes (3,000 queries) across 3 codebooks, 4 dimensions and 5 cue-noise levels, saving 180,000 method/query/condition predictions. The independent replay audit now passes all rows and all 180 accuracy/interval cells. Preserve this archive unchanged.

At the registered primary descriptive slice (16 facts, 10 dB cue SNR), direct pair-code decoding is 100% for all 12 codebook/dimension combinations. HRR accuracy ranges from 90.4% to 93.6% across the individual settings. Averaging each dimension's three codebook-seed accuracies gives 90.7%, 92.9%, 92.6% and 93.1% for D=512, 1,024, 2,048 and 4,096. The paired episode-bootstrap intervals for HRR minus pair-code decoding are below zero for every primary cell. Across the tested 0–20 dB noise range, the direct pair decoder also scores 100% for every fact count, dimension and seed. HRR accuracy depends on fact load and dimension; at 32 facts it is 63.4%–84.8% across the full sweep. This means the chosen Gaussian vector perturbation did not defeat the 64-way direct codebook lookup, while bundling/interference still limits HRR. It does not establish robustness to noisy language or a general architecture limit.

All symbolic oracle outputs equal gold, and all 64 pair codes have unique exact nearest neighbors across the 12 codebook/dimension combinations. Noise magnitude matches the registered formula within `2.38e-7` maximum absolute ratio error. The corrected independent verifier reconstructed the 750 episodes, replayed 180,000 predictions, recomputed all 180 bootstrap cells and audited timing-record structure: **PASS**. Two initial verifier failures and their correction are described in [AUDIT_HISTORY.md](AUDIT_HISTORY.md).

## Timing boundary failure

R1's stored timing samples are **invalid for relative comparison**. The timed pair-code path only chose the nearest `(subject, relation)` pair index; it omitted constructing/using the episode fact map and looking up the object. The accuracy predictions did include that object lookup. Thus r1 timing unfairly stopped the comparator early. Do not cite the timing values in `summary.json` as a speed result. A corrected r2 timing run includes pair decoding, per-episode fact-map construction and object lookup; it reuses the same deterministic episode stream so its timing fix does not create an independent accuracy sample. R1 remains the canonical raw accuracy archive.

## Reproduction

R1 used runner commit `37d724c8a7750fb223876a2322e6375fa7e13865`; its exact command and environment are in `summary.json`. The later independent audit correction did not alter the runner, episodes, predictions or metrics. From the repository root:

```sh
python scripts/verify_hrr_noisy_query.py --result results/hrr_noisy_query_20261205_r1
(cd results/hrr_noisy_query_20261205_r1 && sha256sum -c SHA256SUMS)
```

Data and raw output checksums remain in `SHA256SUMS`. No H1, H2, H3, energy, language robustness or historical-causation claim follows.
