# R84 fit/development screen — 2026-12-07 r1

## Decision

**Data/oracle audit: PASS. H3 confirmation: NOT_RUN_INADEQUATE_BASELINE.** The registered protocol required each of three MLP seeds to reach at least 95% development accuracy before confirmation could be generated. The observed accuracies were 69.256%, 69.166%, and 68.419%. Confirmation data were not generated or opened. This is not an H3 FAIL and does not show a marker efficiency advantage; the required neural comparator was inadequate, so the mechanism comparison was not adjudicated.

H1, H2, FAUSTUS natural-language representation acquisition, historical failure causes, and the overall research goal remain untested/unresolved by this screen.

## Data and audit

The project-authored CC0 synthetic archive contains 1,000 fit and 1,000 development theories, five fixed generator-seed clusters of 200 per split, and 32 queries per theory (32,000 per split). Fit and dev use proof depths 1–4. Data hashes are recorded in `generation_manifest.json` and `SHA256SUMS`. The committed run code lock is copied to `run_code_lock.json`; its scope covers the frozen protocol/amendments, scripts, environment, and dependencies while excluding mutable progress/result indexes.

Independent audit recomputed every label with stdlib BFS, verified query strata/counts and checksums, and checked split graph disjointness. Result: `PASS_DATA_AUDIT`; 0 candidate graph pairs remained after WL-hash filtering. Model archive integrity and all development predictions also passed independent checks, including fresh-process NumPy prediction replay for 32,000 predictions per seed.

## Development screen

| Seed | Fit accuracy | Dev accuracy | Gate |
|---:|---:|---:|---|
| 17 | 100.000% | 69.256% | Fail |
| 29 | 100.000% | 69.166% | Fail |
| 43 | 99.997% | 68.419% | Fail |

The exact marker executor answered all 32,000 development queries correctly. The registered adequacy gate failed for all MLP seeds. No model selection or tuning was performed on dev.

A post-gate descriptive breakdown (exploratory only) shows seed accuracies of 82.8–85.4% across positive depth strata and 52.7–56.0% on unreachable negatives. This locates most observed errors in the negative stratum for this comparator/split; it does not identify a cause and was not used to change the gate or train a replacement.

## Reproduction

From the repository root, with the recorded Python 3.12.14, NetworkX 3.7, NumPy 2.3.5, Torch 2.6.0+cpu environment:

```bash
python experiments/r84_marker_reachability/verify_data.py \
  --archive results/r84_fit_dev_20261207_r1 \
  --code-lock results/r84_fit_dev_20261207_r1/run_code_lock.json \
  --models results/r84_fit_dev_20261207_r1/models \
  --dev-results results/r84_fit_dev_20261207_r1/dev_evaluation \
  --report /tmp/r84-replay-audit.json
```

The raw data, checksums, generation manifest, three model exports, training manifest, per-query development predictions, prediction manifest, independent audit reports, and the descriptive diagnostic are preserved in this archive. The exploratory diagnostic script is `experiments/r84_marker_reachability/summarize_dev.py`.

## Next action

Do not generate R84 confirmation from this screen. Any replacement comparator or altered workload needs a new preregistered protocol and fresh fit/development data; the current dev split is closed to tuning. Preserve this screen as a negative adequacy result and reassess the next candidate before another confirmation-gated cycle.
