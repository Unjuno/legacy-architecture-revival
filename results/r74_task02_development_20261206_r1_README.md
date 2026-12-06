# R74 Task 2 corrected object-state development run

Status: **development evidence only; not an independent confirmation**. This validation split was already read during R73 and is treated as development data. The Task 2 test member and Task 2 training data were not opened.

## Question and design

R73 used an actor-location lookup for item-location queries and returned null on every row. R74 keeps the frozen A lexical event parser, D spaCy event parser, C R40 hard-distilled EventStudent checkpoints (seeds 4101–4103), CPU/thread limits and registered gates, while changing the executor to maintain actor location, object location and carrier state. It asks whether event representations differ once Task 2 item-state semantics are executed. This is not evidence that R73's failure was caused by an architectural limit and cannot establish historical failure causation.

The runner reparses only facts before each question. It records question/fact parsing, event extraction, state update, item lookup, answer, per-query latency, worker wall time, artifact size and peak RSS. The independent verifier replays all routes, checks source and code identities, regenerates paired story-cluster bootstrap draws, checks thresholds and verifies archive checksums.

## Frozen hypotheses and gates

- H1: mean C−A lift at least 5 percentage points and lower paired story-bootstrap 95% bound above zero; A ceiling at 99.5% is non-informative.
- H2: D accuracy at least 95%; for every C seed, upper 95% bound of D−C quality loss no more than 1 point, lower 95% bound of D/C mean-query latency at least 2x, D/C startup worker wall at least 2x, C artifact size and peak RSS no larger than D, and C imports no spaCy/Torch/Transformers.
- H3: not run.

Bootstrap: 10,000 paired story-cluster draws, seed 7302. Batch 1, one CPU thread. Energy: not measured. Validation evidence may qualify only as a development candidate screen; even a pass does not constitute independent confirmation or authorize an overall success claim.

## Reproduction

Run with the pinned R40 environment:

```bash
/tmp/r40b-venv/bin/python scripts/run_r74_task02_validation.py --output results/r74_task02_development_20261206_r1
/tmp/r40b-venv/bin/python scripts/verify_r74_task02_validation.py --output results/r74_task02_development_20261206_r1
```

The runner refuses to overwrite existing output. Preserve failed attempts under new names. Source is the previously opened bAbI v1.2 `tasks_1-20_v1-2/en-valid/qa2_valid.txt`; artifacts and source identities are recorded in `run_manifest.json`. Verify `independent_verification.json` before interpreting a result.

## Limitations

This is a small synthetic bAbI subset (100 queries / 20 stories), already used for development, and one CPU host. The runtime supports only the registered movement/pickup/drop event schema; it does not claim general language understanding or full FAUSTUS/TREAT semantics. Parsing and state execution are jointly measured in latency. R40 models were trained on Task 3, so this is cross-task transfer within the same generated corpus family. No test result, independent confirmation, energy measurement, H3 comparison, or historical causal conclusion is provided.
