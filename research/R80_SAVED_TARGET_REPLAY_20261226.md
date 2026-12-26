# R80 archived development target replay

This is a read-only audit of already-generated development predictions, not a new R80 model experiment. The original development source JSONL and model weights are absent from the checkout. The saved six-seed prediction archive does retain each gold premise/QE target, predicted target, expected answer, method, seed and query identity. Reconstruct only the development target records from those saved rows and re-execute both predicted and gold programs under pinned ProbLog 2.3.0. Do not fit a model, regenerate predictions, access confirmation/test data, change thresholds, or treat reconstructed targets as original-source recovery.

## H/T/D/C/U

- **H:** The archived gold and predicted targets, when independently re-solved, reproduce the saved per-query solver status/probability and per-seed development metrics for all 6 method/seed pairs.
- **T:** Use exactly `predictions_all_six.jsonl` (1,122 rows) and `verification_full_six_seeds.json` from the partial R80 run archive. Deduplicate the 187 gold development records by group/subnetwork/kind/record index, verify all 62 are QEs, then replay each of 62 QEs for each of six pairs, evaluating both gold and predicted programs (744 solver calls). Cross-check all saved query fields and every archived per-seed metric. No original train/dev file is synthesized or treated as source data.
- **D:** `PASS_SAVED_TARGET_PROBLOG_REPLAY_MATCH` only if all 372 predicted and 372 gold runs match the saved status and probability within absolute/relative tolerance 1e-12, all 6 per-seed metrics match exactly, and the gold targets are all correct under the archived answer criteria. Any mismatch is `FAIL_REPLAY_DISAGREEMENT`; missing rows or solver errors not present in the ledger are `INCOMPLETE`.
- **C:** Saved prediction rows and saved verifier share upstream provenance. This replay cannot catch common mistakes in original data generation, architecture, labels, or the previous verifier; it is not a fresh source-data or model reproduction. It cannot support H1 confirmation or H2/H3.
- **U:** Solver package/version is pinned to 2.3.0; functional oracle is deterministic for these finite programs. Machine timing is not an endpoint. The independent unit is the 62 development QEs, but no confidence interval is needed for deterministic replay identity. The R80 official-confirmation gate stays closed.

## Reproduction

```bash
python scripts/replay_r80_saved_targets.py \
  --predictions results/r80_quite_h1_run_20261206_attempt001_partial/predictions_all_six.jsonl \
  --saved-verification results/r80_quite_h1_run_20261206_attempt001_partial/verification_full_six_seeds.json \
  --out /tmp/r80_saved_target_replay.json
```
