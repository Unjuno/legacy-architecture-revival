# R82 budgeted implementation mechanics check (2026-12-26)

## Scope and status

This is a data-free implementation check for the separately preregistered [budgeted R82 H1 screen](R82_ORDER_INVARIANT_H1_BUDGETED_PREREGISTRATION_20261226.md). It does not establish H1, H2, H3, an efficiency gain, or a historical failure cause. No task rows, labels, or model predictions were generated or opened.

The new implementation lives under `experiments/r82_budgeted/`; the historical R82 path and archived outcomes are unchanged. The builder is configured for fit seeds 8200–8208 with 200 QEs each and development seeds 9300–9315 with 64 QEs each (1,024 total). It creates no confirmation split. The route runner is fixed to two epochs, seeds 101/113/127, and the pinned local FLAN-T5-small snapshot. The independent data and prediction verifiers use their own serializers/compiler logic; conjunction pairs are canonicalized by schema order.

## Check performed

`verify_mechanics.py` enumerated every permutation of up to three distinct conjunction pairs for both CPT and QE records. Its independent finite reference compiler agreed with the implementation for 32 valid cases. Eight malformed-record controls were rejected. Python bytecode compilation completed for the package.

Commands:

```sh
/tmp/legacy-r82-followup-venv/bin/python experiments/r82_budgeted/verify_mechanics.py
/tmp/legacy-r82-followup-venv/bin/python -m compileall -q experiments/r82_budgeted
```

Observed mechanics output: `PASS_BOUNDED_CANONICALIZATION_MECHANICS`, 32 valid permutation cases, 8 malformed rejections, task data not created or accessed. These are code/mechanics checks only.

## Remaining gates

The exact source/model/dependency resource profile must be rerun against the clean code-freeze commit. After it passes, fresh fit/development data may be generated and must pass the independent tokenizer/schema/disjointness/ProbLog audit before training. The registered adequacy thresholds remain unchanged. The current status is `IMPLEMENTATION_MECHANICS_PASS; RESOURCE_PREFLIGHT_AND_DATA NOT_RUN`.
