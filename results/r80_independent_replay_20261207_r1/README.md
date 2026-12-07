# R80 independent replay audit r1

Date: 2026-12-07. **Independent saved-prediction/ProbLog replay; no model retraining and no confirmation/test scoring.**

## Result

`INDEPENDENT_REPLAY_PASS`. The committed R80 verifier `verify_h1_gate_schema_v2.py` independently replayed all 1,122 saved prediction rows (six model/seed runs) through ProbLog 2.3.0 for 372 development query executions. It reproduced every saved per-seed metric and registered gate. All 372 gold-program outcomes matched their targets exactly. Every model seed scored 0/60 numeric accuracy, 0/60 solver-valid numeric queries, and 0/2 undefined-posterior cases correctly. B's three seeds therefore fail the frozen 95% solver-validity adequacy gate; continuation to confirmation is false. No confirmation or official test data were created, accessed, or scored. H1 confirmation remains `NOT_RUN`; H2/H3 remain `NOT_TESTED`.

Per-seed solver errors:

| Method | Seed | Numeric accuracy | Solver valid | Error counts over 62 QEs |
|---|---:|---:|---:|---|
| Random T5-small | 17 | 0/60 | 0/60 | 62 `UnmatchedCharacter` |
| Random T5-small | 23 | 0/60 | 0/60 | 44 `ParseError`, 18 `UnmatchedCharacter` |
| Random T5-small | 41 | 0/60 | 0/60 | 38 `ParseError`, 24 `UnmatchedCharacter` |
| Pretrained FLAN-T5-small | 17 | 0/60 | 0/60 | 44 `ParseError`, 18 `UnmatchedCharacter` |
| Pretrained FLAN-T5-small | 23 | 0/60 | 0/60 | 44 `ParseError`, 18 `UnmatchedCharacter` |
| Pretrained FLAN-T5-small | 41 | 0/60 | 0/60 | 20 `ParseError`, 42 `UnmatchedCharacter` |

## Reproduction

The saved-prediction archive uses the filename `predictions_all_six.jsonl`; the verifier interface expects `predictions.jsonl`. For this replay, files were copied (not modified) into a temporary run directory under the expected interface names. The verifier wrote only its report in that temporary directory. The source archive remains unchanged.

```bash
uv venv /tmp/legacy-r80-verify-venv --python 3.12
uv pip install --python /tmp/legacy-r80-verify-venv/bin/python \
  -r experiments/r80_quite_h1/requirements-lock.txt
mkdir -p /tmp/r80-verify-run
cp results/r80_quite_h1_run_20261206_attempt001_partial/summary.json \
  /tmp/r80-verify-run/summary.json
cp results/r80_quite_h1_run_20261206_attempt001_partial/predictions_all_six.jsonl \
  /tmp/r80-verify-run/predictions.jsonl
/tmp/legacy-r80-verify-venv/bin/python \
  experiments/r80_quite_h1/verify_h1_gate_schema_v2.py \
  --data-dir results/r80_quite_h1_schema_archive_20261206_r2 \
  --run-dir /tmp/r80-verify-run
```

The R80 development data source files in archive r2 match the run manifest hashes: train `c5e57edb750d9103b89753e08c495d35beec595643afb289b39b4ceba9a88f9d`, development `33094aaf48939741095d1bf6dd0d1ef3d1170d9c61ad3448cb7527f84f175ace`. Prediction SHA-256 is `38f2d0dbf6fb33ad8b5a6e2caafb64daf2c886909bf6a18fb7216e31d159c89d`. The newly generated full replay report SHA-256 is `f6b2db002b4a0699eafe03502a2caacda039bc2621a0537307b966e167b7637b`; its data-manifest hash is for archive r2 and thus differs from the original execution manifest, while the train/dev payload hashes agree.

## Environment and limitations

Replay environment: Linux x86_64, Python 3.12.14, NumPy 2.5.5, ProbLog 2.3.0, using the pinned `experiments/r80_quite_h1/requirements-lock.txt`. This validates answer-path replay and gate arithmetic only. It does not repeat any neural generation, establish training-cause attribution, estimate architecture-level efficiency, or support historical-cause claims. One development network gives only low-resolution uncertainty; the stored 0–0 bootstrap diagnostic is not confirmatory evidence.

Full per-query and per-seed replay evidence is in [`verification.json`](verification.json). The original partial archive, initial verifier schema failure, and earlier corrected verifier output remain preserved unchanged.
