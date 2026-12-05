# R61 fresh FAUSTUS-style relation transfer

R61 is preregistered in [the research protocol](../../research/R61_FAUSTUS_R18_LIGHTWEIGHT_TRANSFER_PLAN.md). It separates H1, H2 and H3. The new relation templates are authored and frozen in `template_manifest_v1.json`; the data generator, independent audit and all model code must be committed before creating the train/development examples. Confirmation data are generated only after the development gate is independently audited.

## Current state

- No R61 examples have been generated.
- No model has been fit.
- R18/R19 generated examples and labels are closed to selection and tuning.
- The exact-template overlap audit checks only the prior public template manifests, never prior generated outcomes.

## Next steps

1. Run `python scripts/audit_r61_templates.py --output results/r61_faustus_transfer_20261205_r1/template_audit.json` and archive the aggregate result.
2. Commit the new generator, learner, runner, and verifier before generating train/development data.
3. Run train/development feasibility and all development gates; confirmation stays unopened unless the predeclared conditions pass.

Use only public local CPU software and the pinned MiniLM artifact; no external inference or paid API is used.
