# R73 validation-result integrity adjudication r2

**Audit status: PASS; study status: H1/H2 `NOT_RUN_VALIDATION_GATE`.** This is a post-run audit of saved R73 outputs only. It did not execute A, D or C, load model checkpoints, recompute predictions, or open the Task 2 test member.

The audit verifies the bAbI archive and validation member hashes, R73 code/model artifact hashes, all 100 source question IDs and gold answers against each of the five saved prediction files, worker success/coverage, and the written gate summary. All routes have 20 stories, 100 questions, 0/100 correct, 100 null predictions, zero event-fact abstentions and zero question-parser failures. The R73 analysis set `teacher_accuracy_gate=false`; both H1 and H2 were `NOT_RUN_VALIDATION_GATE`. These counts match the registered gate outcome. The issue is a task-semantics mismatch: the path queried actor location while the validation questions include object location. It does not estimate representation quality under a correct object-location executor.

The first audit attempt failed because its own verifier compared `answer` and `gold` under different keys; that failure is retained in [attempt 001](../r73_task02_validation_20261206_r1_adjudication/README.md). The corrected r2 audit passes. The Task 2 test member remains unopened.
