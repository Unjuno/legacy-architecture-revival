# R80 QUITE H1

R80 compares pretrained versus random-initialized T5-small parsing into one fixed ProbLog 2.3.0 reasoning path. The registered protocol is [`research/R80_QUITE_H1_PRETRAINED_PGM_PROTOCOL.md`](../../research/R80_QUITE_H1_PRETRAINED_PGM_PROTOCOL.md). H2 and H3 are not part of R80.

The frozen code has two stages. First create fit plus HAILFINDER development examples:

```sh
python experiments/r80_quite_h1/build_data.py --stage development \
  --registered-commit <commit> --out results/r80_quite_h1_development_20261206_r1
```

Then run the committed CPU model pipeline and independent ProbLog replay:

```sh
python experiments/r80_quite_h1/run_h1.py --registered-commit <commit> \
  --data-dir results/r80_quite_h1_development_20261206_r1 \
  --model-dir <local-pinned-model-snapshot> --out results/r80_quite_h1_run_20261206_r1 \
  --threads 2
python experiments/r80_quite_h1/verify_h1.py \
  --data-dir results/r80_quite_h1_development_20261206_r1 \
  --run-dir results/r80_quite_h1_run_20261206_r1
```

`<commit>` must be the clean commit containing these scripts and protocol. The data builder and runner refuse dirty or mismatched revisions. The runner writes per-example generations, seed summaries, full answer-path results, source/model digests and development-gate decision; the verifier independently replays each saved program through ProbLog and checks the reported metrics. For a multi-turn workflow, select one model/seed per clean output directory with `--method A_random_t5|B_pretrained_flan_t5 --seed 17|23|41`; the default runs the full six-cell screen. Epoch completion loss/time is printed. The trained checkpoints are not archived; their deterministic reconstruction recipe, training configuration, base model revision and resulting state hashes are retained. This does not independently reproduce neural generation unless the training run is repeated.

See the protocol for the frozen design and execution amendment. Attempt001 completed the six-seed development screen and failed the registered adequacy gate; confirmation was not created or accessed and H1 confirmation remains NOT_RUN. See [complete attempt archive](../../results/r80_quite_h1_run_20261206_attempt001_partial/README.md). This is not an architecture-wide result, and no performance or efficiency advantage is claimed. A later [saved-target replay (attempt003)](../../results/r80_saved_target_replay_20261226_attempt003/README.md) independently re-executed 744 gold/predicted ProbLog calls from archived target strings and matched all six saved seed ledgers; this still does not recreate the absent source split or authorize confirmation.
