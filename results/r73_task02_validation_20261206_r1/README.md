# R73 bAbI Task 2 validation attempt r1

**Adjudication: H1/H2 `NOT_RUN_VALIDATION_GATE` because the frozen runtime did not implement the Task 2 query semantics.** This is not evidence against the student representation, teacher parser or classical mechanism. No Task 2 test bytes were opened.

The five registered workers completed on the 100-question, 20-story `en-valid/qa2_valid.txt` member. A, D and all three frozen C seeds each recorded 0/100 exact answers, 100 null predictions, zero unparsed facts and zero query-parse failures. The route asked for the current actor location for every `Where is X?` question. The Task 2 validation source includes object-location questions such as “Where is the apple?” The runtime queried `actor_location['apple']` and had no item-location state. The retrieval/answer step therefore did not match the task. Teacher D scored 0%, failing the frozen ≥95% validation adequacy gate; the registered protocol correctly leaves H1/H2 unrun and the test member sealed.

A separate serialization defect then interrupted finalization after `analysis.json` had been written: the runner removed bootstrap arrays before writing them, raising `KeyError: 'speed_draws'`. The raw workers, predictions, latencies, and preliminary analysis are preserved unchanged. The independent archive audit reconstructs all 100 validation row IDs/gold labels from the pinned source and verifies all five saved outputs with zero discrepancies; see [adjudication r2](../r73_task02_validation_20261206_r1_adjudication_r2/README.md). The original finalization failure and a separate audit-tool failure are also preserved. This archive's `SHA256SUMS` is a post-run checksum inventory.

## Reproduction boundary

The original frozen command is recorded in [R73 protocol](../../research/R73_BABI_TASK02_CROSS_TASK_TRANSFER.md). It is not valid to treat this result as a clean H1/H2 test because the state/query mechanism represented the wrong target type. Do not tune this r1 output. A new protocol may use the already opened validation member as development data to implement the dataset's object-location semantics; any such change is a distinct study, and the official Task 2 test member remains closed until a new preregistration, adequate validation result, and final code freeze.

No models were fitted or updated in R73. H3 was not run. Energy was not measured. Overall Legacy Architecture Revival remains ACTIVE.
