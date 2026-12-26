# R80 saved-target ProbLog replay — attempt003

**Status: `PASS_SAVED_TARGET_PROBLOG_REPLAY_MATCH`.** This replays saved development target strings and saved predictions under ProbLog 2.3.0. It is not a new model fit, a reconstruction of the original train/dev source corpus, or an H1 confirmation run.

## H / T / D / C / U

- **H:** Saved gold and predicted R80 target strings replay to the same solver statuses, probabilities and six seed-level metrics as the prior archived development ledger.
- **T:** Read `predictions_all_six.jsonl` and `verification_full_six_seeds.json` from the prior partial run archive. Reconstruct only gold target records from those rows: 187 records, including 62 QEs, for each of six A/B × seed17/23/41 runs. Re-evaluate both predicted and gold programs for all 372 QEs (744 ProbLog calls).
- **D:** **PASS.** All 1,122 saved prediction rows were indexed; all 372 predicted and 372 gold results matched the saved status and probability at 1e-12 tolerance. All six per-seed metrics matched exactly. Gold programs reproduced all numeric labels and undefined cases. The original continuation gate remains failed; confirmation remains unscored.
- **C:** Prediction rows and the old verification ledger share upstream provenance. The original data manifest and train/dev JSONL are still absent, so this does not independently validate source generation or labels. It cannot fix common upstream errors or establish an architecture result.
- **U:** Python 3.12.14, ProbLog 2.3.0. No model weights, Transformer inference, official test data or confirmation data were accessed. Timing is not an endpoint.

## Reproduction

```bash
python scripts/replay_r80_saved_targets.py \
  --predictions results/r80_quite_h1_run_20261206_attempt001_partial/predictions_all_six.jsonl \
  --saved-verification results/r80_quite_h1_run_20261206_attempt001_partial/verification_full_six_seeds.json \
  --out /tmp/r80_saved_target_replay.json
```

The implementation explicitly treats this as a saved-target replay. It does not fabricate the missing original development corpus or report H1 as confirmed.
