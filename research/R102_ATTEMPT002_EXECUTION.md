# R102 attempt 002 execution and archive procedure

Use only the exact source revision and `research/R102_ATTEMPT002_CODE_FREEZE_002.json` committed after the final static audit. It supersedes the earlier pre-run freeze, which remains in Git history. From a clean source commit, create the manifest with `python -m scripts.create_r102_attempt002_freeze`, commit only that manifest as its direct child, then verify it:

```sh
python -m scripts.create_r102_attempt002_freeze
git add research/R102_ATTEMPT002_CODE_FREEZE_002.json
git commit -m "Freeze R102 attempt 002 source"
python -c 'from experiments.faustus_r102.generate import verify_freeze; verify_freeze("research/R102_ATTEMPT002_CODE_FREEZE_002.json")'
```

The freeze manifest points to the source commit immediately before its one-commit wrapper; `generate.verify_freeze` accepts only that exact source commit or its direct freeze-manifest child and checks every listed source/protocol hash. Do not alter frozen code while producing inputs, labels, fits, confirmation, or scores.

All commands run from the repository root. Store inputs and outputs under the append-only archive `results/faustus_r102_h3_20261207_attempt002/`. If a command fails after creating output, preserve that directory and its progress files; start a new explicitly numbered attempt for any rerun.

## Ordered commands

```sh
python -m experiments.faustus_r102.generate_attempt002 \
  --out results/faustus_r102_h3_20261207_attempt002/data \
  --freeze research/R102_ATTEMPT002_CODE_FREEZE_002.json

python -m scripts.verify_r102_attempt002_inputs \
  --data results/faustus_r102_h3_20261207_attempt002/data \
  --freeze research/R102_ATTEMPT002_CODE_FREEZE_002.json

python -m experiments.faustus_r102.label_attempt002 \
  --data results/faustus_r102_h3_20261207_attempt002/data

python -m scripts.verify_r102_prefix_targets \
  --data results/faustus_r102_h3_20261207_attempt002/data \
  --out results/faustus_r102_h3_20261207_attempt002/data/prefix_verification.json

python -m experiments.faustus_r102.train_attempt002 \
  --data results/faustus_r102_h3_20261207_attempt002/data \
  --out results/faustus_r102_h3_20261207_attempt002/models \
  --freeze research/R102_ATTEMPT002_CODE_FREEZE_002.json
```

The input verifier runs only before labels, and refuses to pass if target files already exist. The subsequent independent prefix verifier checks the complete input/target/prefix manifests and regex oracle. The trainer refuses to run unless all required audit reports pass and their manifests remain hash-bound. It reads fit and development only and has a file-open guard for confirmation paths.

Run confirmation exactly once, and only when `models/development_screen.json` is `DEV_QUALIFIED`, its selected config is hash-bound, the training screen contains all paired E/P model seeds, and total training has not exhausted the 22,000-second cap:

```sh
python -m experiments.faustus_r102.confirm_attempt002 \
  --data results/faustus_r102_h3_20261207_attempt002/data \
  --models results/faustus_r102_h3_20261207_attempt002/models \
  --freeze research/R102_ATTEMPT002_CODE_FREEZE_002.json \
  --out results/faustus_r102_h3_20261207_attempt002/confirmation

python -m experiments.faustus_r102.score_attempt002 \
  --data results/faustus_r102_h3_20261207_attempt002/data \
  --models results/faustus_r102_h3_20261207_attempt002/models \
  --confirmation results/faustus_r102_h3_20261207_attempt002/confirmation \
  --out results/faustus_r102_h3_20261207_attempt002/score.json
```

The confirmation runner never opens targets. The scorer opens confirmation targets only after the one-time inference archive is complete and hash-verified. Preserve raw predictions, timings, progress, checkpoints, epoch histories, audit reports, environment and all manifests. If the development gate fails or budget is exhausted, do not run confirmation.
