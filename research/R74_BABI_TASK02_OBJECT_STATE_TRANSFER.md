# R74 bAbI Task 2 object-state transfer with frozen R40 event parsers

Registered 2026-12-06 before running the corrected object-state executor on any Task 2 row. This is a new protocol after R73's documented semantic mismatch. The R73 `qa2_valid.txt` member and one example were already opened and are now development data; R74 reports its validation results as post-R73 development evidence, not an independent confirmation. The official Task 2 test bytes remain unopened. Status: **PREREGISTERED / VALIDATION_NOT_RUN**. Overall research objective remains ACTIVE.

## R73 context and separation

R73 used the Task 3 actor-location updater for Task 2 questions. It returned null on 100/100 validation rows because examples ask about item locations (e.g. “Where is the apple?”); all event parsers returned zero unparsed facts. H1/H2 were `NOT_RUN_VALIDATION_GATE` because the teacher scored 0%. The result and separate integrity audit are preserved in [R73 r1](../results/r73_task02_validation_20261206_r1/README.md) and [adjudication r2](../results/r73_task02_validation_20261206_r1_adjudication_r2/README.md). No Task 2 test bytes were accessed.

R74 replaces only the task-specific query/state mechanism. It keeps the source-derived A lexical parser, spaCy teacher D, three frozen R40 hard-distilled student checkpoints C, the exact same 100-row validation split, test-member path, model artifacts, quality/speed/memory thresholds and bootstrap seed. R74 is not a rerun or repair of the R73 result; R73 remains unchanged. R74's validation data have already been seen as development data and must be disclosed as such.

## Formal state semantics

R74 accepts only source-supported movement and object actions represented by the frozen `Event(kind, actor, item, location, line_id)` schema and a `Where is X?` question. The event-to-answer engine processes visible facts in line order:

1. Maintain `actor_location`, `item_location`, and `carrier` maps.
2. `pickup`: set `carrier[item]=actor`; when the event explicitly names a non-deictic location, place the item there; otherwise, if the actor has a known location, place the item there.
3. `move`: resolve destination `there` to that actor's previous known location; update the actor and every item currently carried by that actor.
4. `drop`: use the explicit event location when present; otherwise the actor's current location; set item location and remove it from `carrier`.
5. Answer a query for the item's current location after replaying only facts preceding that query.

Question and fact parsing, state update, retrieval and answer emission are in every route's runtime path. Gold answers and support IDs are diagnostics only and are never executor inputs. If extraction or state inference has no answer, count the query wrong. The state machine is a simple task-specific data structure, not a claim of complete TREAT/RETE or FAUSTUS semantics.

## H1 / H2 / H3

- **H1:** With the item-state engine fixed, the C event representation improves on A's lexical event representation. On this already-opened development validation, report paired story-cluster C−A but do not claim independent confirmation. If H1's registered candidate gate passes, freeze test and score once for confirmation.
- **H1 test gate:** Average over all three C seeds: mean C−A accuracy lift ≥5 percentage points and paired story-bootstrap 95% CI lower bound >0. If A validation accuracy ≥99.5%, classify H1 `NOT_INFORMATIVE_CEILING`; no H1 win claim.
- **H2:** Every frozen C seed retains the spaCy event teacher D within 1 pp and has a ≥2× complete per-query speed advantage. Validation candidate gate: D accuracy ≥95%; for every C seed, upper bound of paired D−C story-bootstrap 95% CI ≤1 pp, lower bound of paired D/C mean per-query latency 95% CI ≥2×, startup-inclusive D/C worker wall ratio ≥2×, C artifact bytes ≤D, isolated peak RSS C ≤D, and C imports no spaCy/Torch/Transformers/attention. Only when all hold may the separate Task 2 test member be hashed and committed; test is scored once under these same thresholds.
- **H3:** NOT_RUN. No direct-answer neural model is fit or compared; a separate adequacy and test protocol is required.

## Source / costs / statistics

Use only the already licensed Facebook bAbI v1.2 archive under CC BY 3.0. Validation source is exactly `tasks_1-20_v1-2/en-valid/qa2_valid.txt`; the only possible confirmation source is `tasks_1-20_v1-2/en-valid/qa2_test.txt`. Do not read Task 2 train or other corpus variants. R40 C artifacts remain seeds 4101–4103, with hashes in [R73 amendment 001](R73_AMENDMENT_001.md); no retraining, fine tuning, or model rewriting. The pre-existing R73 bootstrap file is empty because the R73 finalizer failed; that omission is retained and is not silently repaired or counted as R73 evidence.

Use 10,000 paired story-cluster bootstrap draws, seed 7302, percentile 95% intervals. Per-query timing includes question parsing, parsing every visible fact, event state update, object lookup and output. Report startup-inclusive worker wall time separately and require both ratios. Batch size 1, one CPU thread. Record artifact bytes, peak RSS, software, backend, hardware, throughput and offline R40 training/extraction provenance. Energy is NOT_MEASURED unless a valid meter is available.

## Preservation and next steps

Before the R74 validation scoring, commit the object-state runtime, worker, analyzer and independent verifier. Run once against the already opened validation member in a fresh archive. Do not tune against R74 outputs. The test-freeze utility must refuse to read test bytes unless R74 validation gates pass and an independent verifier says PASS; then hash/size the one registered member, commit the manifest and final test-runner code hashes, and score once. If R74 fails validation, leave test unopened and register a different fresh task/protocol. Historical failure causation and overall program completion are NOT established by R74.

## Execution adjudication

R74 completed one exploratory development run on all 100 questions. All five routes scored 100%; A was at ceiling, so H1 is `NOT_INFORMATIVE_CEILING` (0 pp C−A). Exploratory H2 timing showed C/D query-latency ratios 3.03x–3.26x and startup worker wall ratios 2.06x–2.55x; each 40,445-byte C artifact and its observed peak RSS were below D. However, post-run audit attempts identified an import-path issue in attempt 1, stale audit/checksum state in attempt 2, and—decisively—a validation-runner source hash mismatch against the run manifest after a post-execution edit. Thus R74 is `FAIL / EXPLORATORY_ONLY`; its numerical screen is not a validated gate, and the test member remains unopened. No H1/H2 inference or test transition is authorized from this archive. A future protocol must freeze runner, verifier, and archive-finalization code before execution.
