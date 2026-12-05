# R4c r2: corrected full-path timing diagnostic

Status: **ACCURACY AUDIT PASS; COMPLETE-PATH TIMING RECORDED; NARROW HYPOTHESIS FAILS.** R2 corrects the r1 timing boundary. It uses the same 750 generated episodes as r1 (identical data SHA-256 `3986bbacfa698f23093c2fbfbfa32db8a371dc5c0a40dbb33382239ab0610b5c`), so it is a timing remeasurement, not an independent accuracy sample. R1 timing values remain invalid and are excluded.

## Registered question and observed accuracy

R4c asked whether increasing Gaussian noise on a distributed query key degrades both HRR unbinding and direct pair-code decoding. The result is **mixed and fails that narrow joint prediction**. For 16 facts and 10 dB SNR, HRR exact accuracy ranges from 90.4% to 93.6% across codebook/dimension cells; the precomputed direct pair-code decoder is 100.0% in every cell. Direct pair-code accuracy remains 100.0% for every tested fact count, dimension, codebook seed and noise level from 0 to 20 dB. HRR shows stronger load/dimension effects: at 32 facts its accuracy ranges from 63.4% to 84.8% across the sweep. At D=512 and 32 facts, accuracy drops from 75.6% on clean cues to 63.4% at 0 dB; at larger dimensions the cue-noise effect is small over this range. Each of the 180 metric cells has a 2,000-resample episode-bootstrap interval; the 16-fact/10-dB paired HRR-minus-pair interval is strictly below zero for all 12 seed/dimension cells.

This supports a narrow observation: one-hop HRR retrieval in this setup is limited by superposition/load and is somewhat noise-sensitive at the lowest tested dimension and highest load. A 64-entry pair-code table cleanly decodes this controlled vector noise through 0 dB, then retrieves the object from the episode fact map. That direct control costs more persistent index bytes but has higher accuracy and much lower measured latency. Gaussian vector perturbation is not a proxy for noisy text or semantic uncertainty.

## Corrected full-path timing

Timing starts from the supplied query vector. Each episode's four cues are precomputed. HRR time includes memory construction from facts, correlation/unbinding and entity-codebook cleanup. Pair-decoder time includes nearest pair-code selection, per-episode fact-map construction and object lookup; pair-code-table construction is measured separately as a one-time cost. The exact symbolic dictionary timing is measured on clean symbol keys and serves as an upper bound. A timed pass covers 250 16-fact episodes / 1,000 queries. Each value below is the mean across three codebook-seed medians; repetitions and individual seed timings are in `summary.json`.

| Dimension | HRR, 10 dB | Pair decoder, 10 dB | Exact dictionary, clean key | Pair table build, one-time | HRR codebooks | Pair-code table | HRR episode vector | 16-fact packed triples |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 512 | 190.20 ms | 3.92 ms | 0.31 ms | 1.57 ms | 40,960 B | 131,072 B | 2,048 B | 48 B |
| 1,024 | 240.63 ms | 5.41 ms | 0.27 ms | 2.01 ms | 81,920 B | 262,144 B | 4,096 B | 48 B |
| 2,048 | 372.40 ms | 10.68 ms | 0.30 ms | 2.79 ms | 163,840 B | 524,288 B | 8,192 B | 48 B |
| 4,096 | 673.82 ms | 19.68 ms | 0.28 ms | 5.22 ms | 327,680 B | 1,048,576 B | 16,384 B | 48 B |

These times are single-host Python/NumPy/OpenBLAS CPU measurements with one thread, five repetitions after a discarded full pass, and unpinned clocks. The HRR and pair routes receive the same precomputed cue vectors. They are software-path measurements, not architecture-independent speed claims. The symbolic payload uses three one-byte IDs per triple; it excludes Python dictionary/container overhead. The pair table is precomputed and stores all 64 D-dimensional pair codes. No energy was measured.

## Independent audit and reproduction

The independent verifier reconstructs the registered 750 episodes, regenerates all codebooks/noise, and replays 180,000 predictions. It independently checks the 180 accuracy/interval cells, 60 timing series, all 64 unique pair codes for each of 12 codebook/dimension settings, and the registered noise norm. Audit: **PASS**. All archive checksums pass.

R2 runner commit: `9e845d9334dabac97e27a8045c5483189cf9b8b5`; runner SHA-256: `9952b564778d7d9d57e6056e23b24c4036518902561b0ee0113a1cdebea95ba9`; verifier SHA-256: `853c3798dcfd268392d12f7fc4b22e92b3f7e7733445c2da0267878b54ff92ef`. From the repository root:

```sh
python experiments/hrr_memory/hrr_noisy_query.py \
  --out results/hrr_noisy_query_20261205_r2 \
  --registered-commit 9e845d9334dabac97e27a8045c5483189cf9b8b5
python scripts/verify_hrr_noisy_query.py --result results/hrr_noisy_query_20261205_r2
(cd results/hrr_noisy_query_20261205_r2 && sha256sum -c SHA256SUMS)
```

Python 3.12.14; NumPy 2.3.5; threadpoolctl 3.6.0; AMD EPYC 9V74; Linux 6.18.64; OpenBLAS 0.3.30, one thread. The machine exposed no pinned-clock condition. R1's timing defect and audit correction are documented in [r1 README](../hrr_noisy_query_20261205_r1/README.md) and [audit history](../hrr_noisy_query_20261205_r1/AUDIT_HISTORY.md).

## Interpretation boundary

The original R4 closed-vocabulary experiment and R4c's controlled noisy vector query both favor direct symbolic/key-indexed retrieval for this small one-hop task. R4c does not assess natural text, learned representation construction, attention-free deployment, a trained neural baseline, broader vocabularies, energy, or historical explanations. It is not an H1, H2, or H3 decision and cannot establish that HRR is intrinsically inferior in other workloads.
