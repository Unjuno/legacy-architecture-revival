# R70 lifecycle extraction-cost correction (post hoc)

**Status: `DESCRIPTIVE_CORRECTED_EXTRACTION_SENSITIVITY`.** This addendum corrects the extraction-cost claim in R70 lifecycle r2. It reads only archived training summaries, extracted-rule metadata, extraction audits, and confirmation timing summaries. It does not load model checkpoints, open prediction rows, regenerate data, or rescore confirmations. R70's preregistered H2/H3 PASS decisions and serving-only results are unchanged.

## Correction

The R70 archive does contain `extraction_wall_seconds` in each program's `train/program_<seed>/extraction/extracted_rules.json`. I previously missed those fields while reviewing the archive and incorrectly described extraction cost as unrecorded in [R70 scope/replay audit](../../../research/R70_SCOPE_AND_REPLAY_AUDIT.md) and lifecycle r2. The archived extractor times one batch that probes, compiles, and writes the tables for all three teacher seeds of a program:

| Program seed | Archived extraction time for all 3 tables |
|---:|---:|
| 6803 | 0.033445 s |
| 6827 | 0.034613 s |
| 6841 | 0.034465 s |

The three-seed batch is verified against each seed table's archived SHA-256 and the passing extraction audit. A separate per-seed duration was not saved. I therefore report the zero-extraction scenario and a conservative scenario that charges the full three-seed batch to each deployed seed; I do not fabricate per-seed times.

## Corrected lifecycle scenarios

Each request is one complete graph-cluster workload containing Q individual queries. For H3, the calculation charges teacher fitting plus extraction and marker loading against direct MLP fitting/loading. For H2, common teacher fitting cancels; only marker extraction/loading is incremental against teacher serving. Reported ranges span the nine program×seed cells and are descriptive point calculations, not confidence intervals.

| Q | H3 prior zero-extraction scenario | H3 full 3-seed batch charged per seed | H2 zero-extraction scenario | H2 full 3-seed batch charged |
|---:|---:|---:|---:|---:|
| 128 | 169,600–435,684 cluster requests; median 245,944 | 169,647–435,733; median 245,992 | 0 requests | 2–3 requests; median 3 |
| 256 | 83,767–216,413; median 122,664 | 83,790–216,437; median 122,688 | 0 requests | 1–2 requests; median 1 |

H3's conservative extraction charge changes the median estimate by only 48 requests at Q=128 and 24 at Q=256, because teacher fitting dominates the offline delta. The H2 full-batch charge suggests roughly 384 individual query answers at Q=128 (median) or 256 at Q=256 (median) to recover extraction cost in this scenario; actual per-seed extraction amortization is likely lower, but was not recorded separately. These lifecycle scenarios do not account for raw-text extraction or knowledge updates, which remain outside R70.

## Limits

- This is a post-hoc reinterpretation of a saved offline metric, not a new registered hypothesis or deployment benchmark.
- Extraction timing is a single batch measurement per program on the archived CPU environment; there are no repeats or uncertainty intervals.
- The extractor uses 16 synthetic graph probes and produces 16 one-step rules; this does not measure language extraction, semantic disambiguation, or general knowledge acquisition.
- The timings are backend/host-specific, and the three-seed batch attribution is intentionally conservative.
- This correction does not change R70's registered serving-time H2/H3 outcomes.

## Reproduction

From the repository root:

```bash
python scripts/analyze_r70_lifecycle_amortization_r3.py \
  --archive results/r70_new_program_20261206_r1 \
  --output results/r70_lifecycle_amortization_20261206_r3/summary.json
```

The machine-readable report hashes every consumed summary and extracted table. R2 remains immutable as the earlier analysis state; this r3 report supersedes only its statement that extraction was unavailable. See [`summary.json`](summary.json), [`r2 report`](../r70_lifecycle_amortization_20261206_r2/README.md), and [`scope/replay audit`](../../../research/R70_SCOPE_AND_REPLAY_AUDIT.md).
