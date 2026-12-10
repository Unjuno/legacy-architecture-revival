# R28 SDM exploratory mechanics screen r1

**Status: exploratory run; independent mechanics audit PASS; no confirmatory or architecture claim.** The run began before the protocol and code were committed. It is retained as an exploratory artifact and is not called preregistered. The exact run command was:

```bash
python -m experiments.sdm_r28.run --out results/sdm_mechanics_20261205_r1 --repeats 1
python scripts/verify_sdm_r28.py --run results/sdm_mechanics_20261205_r1
```

The overall research goal remains active.

## Question and scope

This synthetic diagnostic asked whether literal binary Kanerva SDM retrieves stored random values under key corruption and how its behavior changes with memory load and activation radius. It does not test learned representations, natural-language inputs, H1/H2/H3, application-level accuracy, or historical failure causes.

Five independently seeded key/value episodes, three address-bank seeds per episode, loads 32/128/512, 8,192 hard locations with 64-bit addresses, activation radii 18/22/26, and exact key corruption levels 0/4/8/16 bits produced 120,960 prediction rows. The matched nearest-Hamming comparator has access to the same stored key/value pairs. A clean exact-key lookup is also retained as the no-corruption diagnostic.

## Findings

The independent verifier regenerates every key, value, address bank, and corrupted query from the registered seeds; replays every SDM write/read using separate counter-update code; verifies the exact nearest-Hamming result and clean dictionary; and checks each prediction identity exactly once. It passes all 120,960 records. Checksums for the source archive are in `SHA256SUMS`; audit output is `independent_audit.json`.

Selected exact-value accuracy (descriptive pooled fractions; no confirmatory interval is claimed):

| Stored pairs | Radius | 0 flips | 4 flips | 8 flips | 16 flips | Nearest-Hamming range |
|---:|---:|---:|---:|---:|---:|---:|
| 32 | 18 | 91.5% | 59.4% | 32.3% | 5.4% | 100% |
| 32 | 22 | 100% | 100% | 90.0% | 5.2% | 100% |
| 32 | 26 | 0.6% | 0.0% | 0.0% | 0.0% | 100% |
| 128 | 18 | 91.6% | 56.0% | 30.2% | 6.9% | 99.6–100% |
| 128 | 22 | 100% | 53.8% | 2.7% | 0.0% | 99.6–100% |
| 128 | 26 | 0.0% | 0.0% | 0.0% | 0.0% | 99.6–100% |
| 512 | 18 | 87.7% | 45.1% | 23.2% | 4.3% | 98.7–100% |
| 512 | 22 | 41.5% | 0.0% | 0.0% | 0.0% | 98.7–100% |
| 512 | 26 | 0.0% | 0.0% | 0.0% | 0.0% | 98.7–100% |

SDM shows a narrow capacity/robustness tradeoff: increasing radius helps noisy-query coverage at low load but creates destructive value interference as more keys share neighborhoods. Small-radius reads are also empty on some queries (all counts are in the audit JSON). The exact nearest-neighbor route dominates this particular random-key task, although its behavior is not a suitable stand-in for semantic input encoding.

## What this does not show

- No confidence intervals or inferential PASS were registered before generation; the above cells are descriptive exploratory evidence.
- The saved timing series are **INVALID_FOR_COMPARISON**. The initial full-path SDM timer rebuilt counters but its query loop counted active locations instead of computing and decoding the output vector. The per-query timers do include SDM output computation, but they exclude write/build and are not a comparable full path. Do not quote timing ratios.
- Peak RSS, energy, pinned clocks, hardware parallelism, file loading, and a semantic encoder were not measured. Reported CPU execution used a single NumPy thread on an AMD EPYC 9V74 host, Python 3.12.14, NumPy 2.3.5.
- The archive is 74 MB and predictions alone are 72,663,506 bytes. This run is a synthetic mechanism screen, not an efficiency demonstration.
- The original protocol/source/code were not committed before this run. r1 is kept as exploratory; it must not be relabeled as preregistered after the fact.
- The run manifest records initial runner SHA-256 `1d593edfebdda406ab55c3f43df6ec91b01ce292d805c34a57b4e602e9150c8c`; the independent verifier file hash at audit time was `ea4417a36684ee5681ddf017c8f10faa2346c7f50587aaeacef585cac5930138`. The source files were not copied into r1 and have since been corrected; these hashes identify the lost original files but do not make them independently retrievable.

## Next step

Freeze and commit a corrected r2 protocol, runner, and independent verifier before using fresh episode/address seeds. Correct timing must include counter construction, neighborhood readout, output threshold/decode, and a matched nearest-neighbor return path; preserve current timings with their invalid label. If a fresh r2 confirms the strong load/noise sensitivity, move to a separate H1 experiment only if an offline learned binary key representation has a defensible, rights-cleared task and a credible modern comparator. Neither r1 nor a future synthetic r2 will establish an historical cause.

## Subsequent status (additive)

The frozen r2 protocol was committed before fresh-seed generation and completed. Its independent audit reproduces the narrow load/noise pattern. Corrected timing still favors nearest-Hamming lookup; see the [r2 report](../sdm_mechanics_20261205_r2/README.md). This update does not change r1's exploratory status or make its timing valid.
