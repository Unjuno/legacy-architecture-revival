# Controlled property-inheritance source audit packet 001

This packet scopes the independent pre-data source review for the registered H1/H2/H3 integrated runner. Review the exact repository code commit and the code inventory in `experiments/controlled_property_inheritance/CODE_SHA256SUMS`. The report is an external local input, not a file that must be committed into the reviewed code commit: requiring the report to be inside a clean tree while naming that same tree's commit is self-referential. The runner verifies the report against the exact HEAD, copies it into the new run bundle, revalidates the copy, and binds that copy as a manifest artifact. A passing report must record the reviewed commit, list reviewed paths, describe findings, and state whether train/development generation is allowed. A report for any earlier commit does not authorize newer code.

## Required review scope

Review every role in `scripts/verify_controlled_property_run_manifest.py::CODE_ROLE_PATHS`, including the integrated runner, model route runners, generator, independent data auditor, prediction/extraction/timing replays, statistics adjudicator, gate finalizer, study specification, and runtime. Read the corresponding Amendments 001–023, especially the task freeze, data gate, H2 sample/Q schedule, timing boundary, paired bootstrap, route F exclusion, and confirmation rules.

## Required questions

1. **Data-access order:** Does the integrated runner bind source audit, immutable model preflight and actual local model bytes, plus confirmation authorization when applicable, before opening world inputs? Does any route download a model implicitly or access confirmation before its gate? Are profile-only seed 909091 warm-ups kept separate from registered outputs and timing?
2. **Split integrity:** Are train-only fitting, exact seed/partition/scale counts, world IDs, composition holdout, template partitioning, and the confirmation-to-development file/config/head links enforced without reading labels from another partition?
3. **Route semantics:** Do A/B implement the frozen text extraction and marker execution path; C/D include complete H2 extraction/direct-generation behavior and Q cells; E/G use identical structured inputs and frozen fit protocol; O remain an oracle diagnostic; is F excluded?
4. **Prediction integrity:** Do raw output records, query identities, route/cell coverage, invalid-output accounting, and independent gold replay cover every expected row without route or Q-cell collapse?
5. **Timing validity:** Does each timer include every required route component, charge H2 graph setup once per KB/Q scenario, preserve invalid-output time, and record batch, precision, thread, backend, hardware, offline fit/cache and initialization costs?
6. **Statistics:** Does the estimator use query-weighted per-seed accuracy, paired whole-world/KB bootstrap, exact frozen PCG64 seeds/draw schedule, ratio-of-throughput speed estimands, and the appropriate cells? Are replay hashes checked before estimates?
7. **Confirmation safety:** Does the finalizer require complete replay-bound intervals and the registered lane-specific adequacy/coverage gates? Can one lane's failure incorrectly block or authorize another, or permit unsupported claims?
8. **Failure preservation:** Are failed route outputs and logs retained, and can a partial run accidentally become a PASS manifest?
9. **Resource constraints:** Is the frozen 21,600 process-CPU-second / 12-GiB profile and 1.5× margin still applicable to the integrated run, including data generation, route fitting, replay, statistics, and model loading?

## Audit report contract

Store the reviewer report under `results/` and include: `status` (`PASS` only if every critical finding is resolved), exact `commit`, `reviewed_paths` listing every path in `CODE_ROLE_PATHS` exactly once, `code_sha256` mapping each reviewed path to its exact content digest, findings with severity and disposition, `data_generation_recommendation` (`ALLOW_DEVELOPMENT` or `BLOCK`), and `confirmation_gate_retained: true`. The integrated runner checks status, commit, complete path/hash inventory, development recommendation and retained confirmation gate. It does not authenticate reviewer identity or prove independence, so those must be established by the repository review process.

No registered worlds should be generated from a self-authored or same-turn audit report. This checklist is a project research artifact, not evidence that the audit has happened.
