# R81 controlled typed-IR diagnostic

R81 compares a pinned pretrained FLAN-T5-small route that emits ProbLog directly (A) with the same model/training recipe emitting typed JSON IR followed by deterministic ProbLog compilation (B). ProbLog 2.3.0 stays fixed. This is a synthetic H1 representation diagnostic, not natural-language or efficiency evidence.

## Freeze and build development data

Commit the complete experiment implementation first and run from that clean commit. The builder supports development only; it has no confirmation option. It writes only to a new path and records all code, protocol, dependency, split, and data hashes.

```bash
python experiments/r81_typed_ir/build_development.py --stage development \
  --registered-commit <clean-commit> --output /tmp/r81-development-data
python experiments/r81_typed_ir/audit_data.py \
  --data-dir /tmp/r81-development-data --output /tmp/r81-development-data/audit.json
```

Do not begin model runs unless the independent data/oracle audit passes. It confirms the 12/4 disjoint fit/development networks, 2,400 fit and 800 development QEs, four balanced 200-item novelty cells, no fit-answer labels, independent target compilation, and exact gold ProbLog replay.

## Fit one route/seed

Use the pinned local model snapshot; network access is not used. Run each method/seed once to a separate output directory outside the repository so the committed-source check remains clean. A process can resume an interrupted seed from its atomic latest checkpoint using `--resume`.

```bash
python experiments/r81_typed_ir/run_route.py --registered-commit <clean-commit> \
  --data-dir /tmp/r81-development-data \
  --model-dir <local-pinned-flan-t5-small-snapshot> \
  --output /tmp/r81-A-direct-seed17 --method A_direct --seed 17 --threads 2
```

Repeat for A/B and seeds 17, 23, 41. Each directory has persistent logs and heartbeats, epoch metrics, an atomic resumable model/optimizer/scheduler/RNG checkpoint, token-length audit, and row-level predictions. The runtime switches to one thread and batch one for serving; the whole-process peak RSS includes training and is not a serving-only memory result. No confirmation data is generated.

## Independent replay and gate

For every completed route/seed, independently recompile B's predicted IR, reassemble each network's premise programs with each QE, replay ProbLog answers, and recompute accuracy and novelty strata:

```bash
python experiments/r81_typed_ir/verify_route.py \
  --data-dir /tmp/r81-development-data --run-dir /tmp/r81-A-direct-seed17 \
  --output /tmp/r81-A-direct-seed17/independent_verification.json
```

Once all six verification files exist, apply the frozen development adequacy gate:

```bash
python experiments/r81_typed_ir/finalize_development.py \
  --verification A_direct:17:/tmp/r81-A-direct-seed17/independent_verification.json \
  --verification A_direct:23:/tmp/r81-A-direct-seed23/independent_verification.json \
  --verification A_direct:41:/tmp/r81-A-direct-seed41/independent_verification.json \
  --verification B_typed_ir:17:/tmp/r81-B-typed-seed17/independent_verification.json \
  --verification B_typed_ir:23:/tmp/r81-B-typed-seed23/independent_verification.json \
  --verification B_typed_ir:41:/tmp/r81-B-typed-seed41/independent_verification.json \
  --output /tmp/r81-development-gate.json
```

Confirmation stays `NOT_RUN` unless the independent development result passes every preregistered adequacy condition. The complete hypothesis, metrics, thresholds, limitations, and amendments are in [`research/R81_QUITE_TYPED_IR_DIAGNOSTIC.md`](../../research/R81_QUITE_TYPED_IR_DIAGNOSTIC.md).
