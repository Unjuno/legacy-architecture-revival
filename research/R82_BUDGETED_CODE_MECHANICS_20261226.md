# R82 budgeted implementation mechanics check (2026-12-26)

## Scope and status

This is a data-free implementation check for the separately preregistered [budgeted R82 H1 screen](R82_ORDER_INVARIANT_H1_BUDGETED_PREREGISTRATION_20261226.md), with [amendment 001](R82_ORDER_INVARIANT_H1_BUDGETED_AMENDMENT_001_20261226.md). It does not establish H1, H2, H3, an efficiency gain, or a historical failure cause. No task rows, labels, or model predictions were generated or opened.

A metadata-only identity check found that the attempted alias/template reuse would overlap completed attempt002: its saved manifest builder hash matches the legacy builder. Amendment 001 therefore replaces all aliases and surface templates before new task data. The replacement bank has 32 aliases and zero intersection with the 24 aliases listed in the saved attempt002 manifest; all four template tuple intersections with the legacy builder are empty. No attempt002 row, label, prediction, or checkpoint was opened. The new implementation lives under `experiments/r82_budgeted/`; the historical R82 path and archived outcomes are unchanged. The builder is configured for fit seeds 8200–8208 with 200 QEs each and development seeds 9300–9315 with 64 QEs each (1,024 total). It creates no confirmation split. The route runner is fixed to two epochs, seeds 101/113/127, and the pinned local FLAN-T5-small snapshot. The independent data and prediction verifiers use their own serializers/compiler logic; conjunction pairs are canonicalized by schema order.

## Check performed

`tokenizer_preflight.py` round-tripped 32 aliases and 20 filled template probes with the pinned local tokenizer; no unknown tokens or text changes were found. `verify_mechanics.py` enumerated every permutation of up to three distinct conjunction pairs for both CPT and QE records. Its independent finite reference compiler agreed with the implementation for 32 valid cases. Eight malformed-record controls were rejected. Python bytecode compilation completed for the package.

Commands:

```sh
/tmp/legacy-r82-followup-venv/bin/python experiments/r82_budgeted/tokenizer_preflight.py --tokenizer-dir /tmp/legacy-r82-followup-model --output /tmp/r82-budgeted-tokenizer-preflight.json
/tmp/legacy-r82-followup-venv/bin/python experiments/r82_budgeted/verify_mechanics.py
/tmp/legacy-r82-followup-venv/bin/python -m compileall -q experiments/r82_budgeted
```

Observed mechanics output: `PASS_BOUNDED_CANONICALIZATION_MECHANICS`, 32 valid permutation cases, 8 malformed rejections, task data not created or accessed. These are code/mechanics checks only.

## Remaining gates

The clean amended source-freeze profile now passes at commit `4461827`: 18,187.0 process CPU-s raw / 20,915.0 with the 15% margin. The exact profile, tokenizer output, and mechanics output are archived in [pre-data attempt003](../results/r82_order_invariant_h1_budgeted_predata_20261226_attempt003/README.md). Fresh fit/development data may now be generated at a new clean registered commit and must pass the independent schema/disjointness/ProbLog audit before training. The registered adequacy thresholds remain unchanged. Current status: `PASS_RESOURCE_PREFLIGHT; DATA NOT_RUN`.
