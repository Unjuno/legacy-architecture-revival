# R40 Task 3 lexical event-state mechanics screen

## Status and result

**TRAIN_ONLY_MECHANICS_PASS — EXPLORATORY, NOT CONFIRMATORY.** The fixed lexical extractor A plus event-state executor Q answers all 900 training questions exactly (900/900, 100.00%) over 180 stories. It parses all 13,242 fact sentences, all 2,700 annotated support-fact lines, and all 900 questions with zero source-format/parser errors. An independent implementation regenerates all 900 predictions with zero mismatches. Validation/test remain unopened.

This result is train-only and the event lexicon/state implementation was debugged against training errors, so 100% is not a generalization or H1/H2/H3 result. It demonstrates only that this fixed A+Q implementation reproduces the training split without passing support IDs to the executor. A post-run support annotation audit found exactly one support move to the queried destination in all 900 questions; the gold answer is one of the locations in the three annotated support facts for all 900 questions, and 711 questions include a target-object drop fact. This supports the intended deterministic state-tracking interpretation, but does not establish representation bottleneck, generalization, or classical advantage. The audit is diagnostic only; support IDs were not given to the executor. No runtime, throughput, model-size or memory comparison was measured.

## What changed during train-only debugging

Four preserved attempts are in subdirectories. The initial runner import failure happened before source access. The first parsed attempt had 65.56% exact accuracy because deictic object suffixes were retained and the executor kept the first destination crossing. A later attempt reached 84.67% but incorrectly let facts after a question alter its answer. Attempt 004 reached 898/900 due a remaining deictic-drop mismatch; the final attempt filters the event stream at each query line and normalizes `there` in pickup/drop phrases. The source-task semantics and thresholds were not changed; the parser/Q implementation was iterated on train only. This adaptive process is why this is exploratory training mechanics, not an unbiased evaluation result.

## Code provenance

The exact source blobs recorded by `profile.json` are both present together in commit `5e7c6544fd33aa51ecc4d4bdc7ba8aa35499ba6d`; this was verified against the recorded `core_sha256` and `runner_sha256`. The current `core.py` later canonicalizes the explicit `there` role in `put down ... there`, which did not change these archived answers; the pre-correction output is preserved under `attempt_005`.

## Artifacts

- `profile.json`: source identity, train counts, A+Q metrics, parser coverage and code hashes.
- `predictions.jsonl`: one exact prediction row per training question; support IDs are retained only as audit metadata and were not passed to Q.
- `independent_audit.json`: separately implemented parser/executor replay, source/prediction hashes, zero mismatches.
- `attempt_001`–`attempt_004`: failed/incomplete runner and parser outputs, each preserved with a short cause note.
- CC BY 3.0 source attribution is in `../babi_task03_candidate_20261205_r1/source/ATTRIBUTION.md`.

## Reproduction

From the repository root:

```bash
python3 scripts/run_r40_babi_task03_train_mechanics.py
python3 scripts/verify_r40_babi_task03_train_mechanics.py
(cd results/r40_task3_train_mechanics_20261205_r1 && sha256sum -c SHA256SUMS)
```

Both scripts access only the archived English Task 3 train member. The independent verifier does not import the runner's parser or state engine.

## Next

The train-only semantic diagnostics do not show an evident Q failure: 900/900 queries have one support move to the query destination and the tracked state answer matches gold. They also show why the 100% fit is weak evidence: the fixed simulator grammar is highly regular and no representation learning has yet been compared. The current role-student draft is not yet audited, and the direct MLP, complete A–O runner, independent full-path verifier, benchmark harness and frozen Python/model artifact hashes do not yet exist. Therefore the R40 validation freeze gate is not met. Implement and audit these pieces before even computing validation-content diagnostics; validation and test remain unopened. H1, H2 and H3 remain NOT_RUN; test remains closed. See [R40 protocol](../../research/R40_BABI_TASK03_H1_H2_H3_PLAN.md).
