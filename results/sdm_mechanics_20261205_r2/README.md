# R28 original binary SDM fresh-seed replication r2

**Independent mechanics audit PASS; pilot-pattern replication PASS; no H1/H2/H3 or historical-cause claim.** This is a synthetic associative-memory replication of the exploratory r1 pattern under fresh seeds. It is not an application benchmark or evidence that a modern representation revives SDM.

## Frozen execution and audit

The protocol, runner, and first verifier version were committed at `7f3dfd1` before r2 generation. r2 command:

```bash
python -m experiments.sdm_r28.run --seed-set r2 --out results/sdm_mechanics_20261205_r2 --repeats 3
python scripts/verify_sdm_r28.py --run results/sdm_mechanics_20261205_r2
python scripts/analyze_sdm_r28_archive.py --run results/sdm_mechanics_20261205_r2
```

The supplementary bit-accuracy and logical-work calculations are reproducible with the tracked [archive analyzer](../../scripts/analyze_sdm_r28_archive.py); its hash is recorded in `analysis.json`.

Configuration: 64-bit keys, 256-bit values, loads 32/128/512, 8,192 uniformly random binary hard locations, radii 18/22/26, and exact query corruption of 0/4/8/16 key bits. Five new episode seeds crossed with three new address-bank seeds yielded 120,960 predictions. The complete configuration, raw inputs, raw predictions, timing samples, environment, checksums, and audit history are retained here.

The final independent verifier uses independently restated constants and generators, independently corrupts keys and computes nearest-Hamming retrieval, and separately rebuilds every SDM counter and output. It also reads every saved input file and compares it to its independently regenerated value. All 120,960 query/method identities and all source archive hashes pass. The audit uses 10,000 crossed episode-seed × address-bank bootstrap resamples (seed 20261206); query rows are nested within those clusters. Attempt history and superseded audit output are retained in [`AUDIT_HISTORY.md`](AUDIT_HISTORY.md).

**Recorded deviations:** the committed protocol requested that all raw inputs be generated before inference; the runner instead generated and saved each episode/address block immediately before evaluating that block. All seeds/generation rules were fixed, later blocks were not selected or changed based on earlier outcomes, and the independent verifier regenerated every saved input. The supplementary bit-accuracy/logical-work analyzer was written after the run and is descriptive only; it did not affect the registered exact-accuracy thresholds or replication decision. These deviations remain part of the result record.

## Registered pilot-pattern decision

At the primary load-128/radius-22 cell, SDM exact-value accuracy was:

| Flipped key bits | SDM exact accuracy | Crossed cluster 95% interval | Nearest-Hamming accuracy |
|---:|---:|---:|---:|
| 0 | 100.0% | [100.0%, 100.0%] | 100.0% |
| 4 | 53.6% | [50.4%, 56.8%] | 100.0% |
| 8 | 3.1% | [2.2%, 4.5%] | 100.0% |
| 16 | 0.0% | [0.0%, 0.0%] | 99.8% [99.4%, 100.0%] |

The clean load-128 minus load-512 SDM accuracy difference at radius 22 is **58.3 percentage points** (95% crossed-cluster CI [56.3, 60.0]). The registered primary thresholds and nearest-neighbor floor all pass; decision: `PASS_PILOT_PATTERN_REPLICATION`. This means the r1 synthetic behavioral pattern reproduced. It does not mean the SDM is accurate or efficient enough for the project goal.

Radius and load interact strongly. At load 32/radius 22, exact accuracy is 100% clean, 100% with 4 flips, 85.6% with 8, and 7.9% with 16. At load 512/radius 22, it is 41.7% clean and 0% after any tested corruption. At radius 26, SDM exact accuracy is 0–1% for every load, including clean queries, consistent with strong superposition interference. Radius 18 has lower overlap but more empty reads; at load 512 it leaves 612–652 of 7,680 queries empty per corruption condition. Detailed metrics and intervals are in `independent_audit.json`.

Bit accuracy can hide exact-value failure: at load 128/radius 22, SDM's bit accuracy among nonempty reads is 99.5% for 4 flips, 94.6% for 8, and 73.6% for 16, despite exact-value accuracy of 53.6%, 3.1%, and 0.0%, respectively. The nearest-Hamming bit accuracy is 99.9–100%. Empty reads are reported separately; bit-accuracy analysis excludes them.

## Corrected runtime and storage diagnostics

The r2 timing path starts with in-memory binary episode pairs and preloaded hard-location addresses. It includes SDM counter construction, full neighborhood readout, summation, and 256-bit output thresholding for every stored key. The paired nearest-Hamming route scans the stored keys and returns each full 256-bit value. It excludes file I/O, a natural-language or learned encoder, and data loading; this is the associative-memory operation path on one CPU, not total task inference.

At load 128/radius 22, median of 15 episode/bank cells for a batch of 128 stored-key queries was **100.59 ms for SDM** versus **1.49 ms for nearest-Hamming** (about 1,272 vs 85,900 queries/s). The paired SDM/nearest time ratio was 66.34× (95% crossed-seed bootstrap interval 62.71–71.27×). At load 512/radius 22, SDM remained slower: median full batch times 409.86 ms vs 13.40 ms, ratio 30.40× (95% CI 29.87–31.57×). These timings use NumPy 2.3.5 on Python 3.12.14, AMD EPYC 9V74 host, one configured software thread, Linux x86_64; clocks were not pinned, energy was not measured, and accelerator/SIMD hardware comparisons were not made.

At load 128, packed SDM addresses plus int16 counters occupy 4,259,840 bytes (64 KiB addresses plus 4 MiB counters), compared with 5,120 bytes of packed nearest-Hamming key/value payload. At load 512 those payloads are 4,259,840 bytes vs 20,480 bytes. Hash/index overhead is excluded from the nearest payload; the actual Python object or deployment layout will differ. Whole-process peak RSS was 47,140 KiB and includes retained inputs, predictions, imports and all methods; it is not a method-only memory figure.

The logical workload estimate at load 128/radius 22 is 524,288 address-bit positions checked per SDM query plus about 17,695 counter additions per read; construction checks 67,108,864 address-bit positions and performs about 2.27 million counter additions per episode. Brute-force nearest-Hamming checks 8,192 key-bit positions/query and returns 256 value bits. These are algorithmic counts inferred from the executed loops and observed active-cell counts, not hardware instruction counters.

Therefore, on this synthetic random-key task, SDM's small-radius behavior demonstrates a robustness/load tradeoff, while this implementation is substantially slower and larger than direct nearest-Hamming lookup. No H3 decision was registered for this run; the measured numbers are a bounded baseline comparison, not a general architecture ranking.

## Interpretation and next research step

This result supports only the narrow statement that the classic fixed-address, superposed-counter mechanism can retrieve clean low-load random associations and loses fidelity under key corruption and increased overlap. The exact nearest-Hamming comparator dominates because it preserves each association separately. This does not rule out useful learned address geometries, but any learned online encoder must be charged to deployment cost and compared against the full light retrieval path. The next candidate should use a licensed, semantically meaningful associative task and preregister H1 (fixed SDM with modern learned addresses), H2 (encoder-free transfer or complete encoder charge), and H3 (SDM versus a competent lightweight retrieval baseline) independently. r2 is not historical-causation evidence.
