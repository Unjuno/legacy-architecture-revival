# Controlled property-inheritance Amendment 008: independent prediction replay

Registered 2026-12-08 after the data-free path profile and before registered data generation or model scoring. This amendment freezes an independent verifier interface; it does **not** authorize data generation or fitting by itself.

## Replay contract

The verifier is `scripts/verify_controlled_property_predictions.py`. It must remain independent of the generator, marker/runtime helpers, model wrappers, and metric aggregation code. Its inputs are (1) JSONL worlds containing raw inputs and annotations, already covered by a passing independent dataset audit, and (2) JSONL prediction rows with `world_id`, `query_id`, `route`, and exact string `answer`. It derives the answer by composing annotated `instance_of` and `has_property` facts, checks stored gold answers and the ordered two-fact proof against that path, then checks prediction identity, uniqueness, completeness, and exact answer accuracy. It reports per-route and partition/scale aggregates and hashes both inputs.

The independent result replay is not a neural-output verifier: it establishes that saved predictions and reported exact-match counts correspond to the frozen gold graph. H1/H2/H3 gate decisions and hierarchical bootstrap confidence intervals remain separately implemented and must be independently recomputed from prediction-level records. Time, throughput, RSS, parameter bytes, graph/index bytes, and full-path inclusion also require separate audit; this script does not establish cost validity or architecture superiority.

## Minimal verification and decision

- **H:** An implementation-independent path composition and query-identity replay can detect altered/missing/duplicate predictions and gold-answer/proof inconsistencies before any aggregate is accepted.
- **T:** Run syntax compilation and a separately archived mechanics fixture containing at least one valid two-edge world plus a changed answer, wrong-proof-order, duplicate-row, missing-row, unknown-query, and wrong-world cases. The fixture must use temporary files and must not contain registered examples.
- **D:** The valid record replays at 100%; a changed model answer remains a valid prediction row and is scored at 0% rather than rejected as malformed; every identity/completeness/gold-proof mutation is rejected with a named error. The integrated runner still requires its own source audit, explicit file/hash gate, and deterministic result schema before registered data are generated.
- **C:** Shared assumptions about the frozen JSON world schema could allow a consistent generator/auditor/verifier bug; upstream world audit remains mandatory. Aggregate correctness does not validate model generation or timing instrumentation.
- **U:** No task quality, historical-cause claim, or efficiency claim follows. H1/H2/H3 remain `NOT_RUN` until full registered development evaluation is independently replayed.

## Current implementation state

The mechanics fixture passed on 2026-12-08: the valid path scored 1/1, the changed answer was retained as a valid 0/1 model error, and wrong proof order, duplicate, missing, unknown-query, and wrong-world cases were rejected. The report is archived at [`results/controlled_property_prediction_replay_mechanics_20261208_r1/`](../results/controlled_property_prediction_replay_mechanics_20261208_r1/README.md). The integrated experiment runner, independent statistical adjudicator, and source audit remain incomplete. No registered data was read or generated while drafting this interface. Do not open the data gate until all required review artifacts are committed and pass.
