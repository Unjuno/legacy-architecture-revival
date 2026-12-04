# bAbI Task 19 validation feasibility, provisional run

Status: **FEASIBILITY_PASS, measurement-label correction pending**. This successful validation-only run uses registered parser amendment commit `6f05509858552b81f3e30fda513970ce1ef694da`. It parsed 9,000 train examples for schema/coverage only and scored all 1,000 validation questions. BFS and project-authored marker propagation both achieved 100.0% exact direction-sequence accuracy (story-cluster bootstrap 95% CI [100%, 100%]); no cap hits. No model was trained. Test content was not read, hashed, counted or accessed.

During report review, the field `mean_graph_plus_search_ms` was found to include answer serialization. Predictions and accuracy are unaffected, but this archive's timing field is not suitable for the final comparison table. The measurement-field correction is registered in [`research/R3_BABI_TASK19_FEASIBILITY_PLAN.md`](../../research/R3_BABI_TASK19_FEASIBILITY_PLAN.md) and rerun under a separate archive. Retain this archive as an immutable intermediate record.

The preceding train-only parser attempt also remains recorded: it stopped at line 6 on an optional-article question form, before validation or test data was opened and before any result files were written. The schema amendment accepted an optional `the` before each endpoint.

The archive contains validation predictions without passage text, source/train/validation hashes, summary, environment and `SHA256SUMS`. This is feasibility evidence only, not confirmatory H3 and not evidence that the benchmark data is semantically realistic.
