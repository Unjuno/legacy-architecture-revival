# R102 attempt 002 development screen

**Status: `DEV_SCREEN_FAIL / NOT_RUN_CONFIRMATION`.** This is a preregistered candidate development-gate failure. It is not a confirmation H3 result, an H_aux verdict, an overall program result, or evidence of a general limit of classical/learned graph execution.

## Question and frozen comparison

H3's candidate gate asked whether the 16-unit recurrent relational GNN with fit-only prefix supervision (P) could reach both macro-cell micro-F1 and exact per-marker accepted-set accuracy of at least 0.99 on the four in-distribution development graph cells, averaged over five registered model seeds. The paired endpoint-only arm (E) used the same serving executor and full M0 closure targets. This narrow synthetic Table-2 path-recognition study tests one training-signal explanation; it does not test language-to-knowledge acquisition, transfer into a classical executor, or historical cause.

The frozen source revision 002 and source hashes verified. All 240 fresh graphs passed the independent pre-label input audit. All 240 M0 full-closure targets and all 80 fit graphs × 15 cumulative prefix targets matched the independent regex-position BFS verifier with zero mismatches. Development prefixes and confirmation prefixes were absent. The trainer's audit hook guarded confirmation paths; the continuation and final screen records both report confirmation unread.

The final results file contains exactly one E and one P row for each registered model seed (104001, 104003, 104007, 104009, 104011). Every canonical checkpoint SHA-256 was independently recomputed. The frozen screen aggregation was recomputed from those ten rows and matched `models/development_screen.json` exactly.

## Registered gate result

| Arm | Depth K | Macro-cell micro-F1, five-seed mean | Exact per-marker set accuracy, five-seed mean | Dev full-route p50 | Dev full-route p95 | Gate |
|---|---:|---:|---:|---:|---:|---|
| E | 8 | 0.539866 | 0.000000 | 98.33 ms | 415.89 ms | Fail |
| P | 8 | 0.547319 | 0.000000 | 102.00 ms | 435.37 ms | Fail |
| E | 16 | 0.549734 | 0.000125 | 189.94 ms | 569.68 ms | Fail |
| P | 16 | 0.566730 | 0.000750 | 204.27 ms | 617.07 ms | Fail |

P's descriptive development micro-F1 difference from E is +0.007452 at K=8 and +0.016995 at K=16; the corresponding exact-set differences are 0 and +0.000625. These descriptive development differences have no registered development confidence interval and do not constitute the confirmatory H_aux analysis. P's recorded development full-route p50 is 1.037× E at K=8 and 1.075× E at K=16 (slower in these measurements). These are development-only E/P route measurements, not an M0 speed comparison, not isolated-process RSS, and not evidence of an architecture-wide efficiency result.

Both P depths miss the frozen 0.99/0.99 development gate by a wide margin. Therefore `development_screen.json` records `DEV_SCREEN_FAIL`; the one-time confirmation runner was not eligible and was not run. H3 is `NOT_RUN_CONFIRMATION`, and H_aux is `NOT_RUN_CONFIRMATION`. H1/H2 and historical cause remain `NOT_RUN`/`NOT_ESTABLISHED`.

## Operational recovery and uncertainty

Workspace transport interruptions interrupted the first trainer and later a continuation. Their terminal causes were unavailable. `models/progress.json` remains the unchanged 4/10 last atomic snapshot from the first process; current status is in `models/continuation_status.json`, `models/continuation_progress.jsonl`, and `models/development_screen.json`.

E104007 and E104011 have complete, verified development postfit rows recovered from saved checkpoints, but their original `training_seconds` and original whole-run elapsed values were not durably recorded. Those durations remain null; they were not estimated or substituted. E104011's interrupted 23-epoch history and partial checkpoint remain in the original endpoint directory. A new replay in `models/continuation_replays/e_seed_104011_replay_001/` reproduced the first 23 epoch records exactly and supplied the complete checkpoint used for the durable result. Its best epoch 25 differed from the interrupted partial's best-so-far epoch 20, as expected when the replay continued; the partial checkpoint is not used as a completed model.

Eight model rows contain exact per-model `training_seconds`; their sum is 8,009.72 s. The screen was finalized 12,013.63 s after the registered attempt start, including the recorded workspace interruptions and recovery. This wall interval is not a pure accelerator-runtime measurement. The run stayed below the amended 22,000 s cap. Hardware/software/thread/backend metadata are in `run_environment.json`; recovery environment metadata are in `models/continuation_environment.json`.

## Interpretation and next step

The result shows that this registered prefix-supervision method did not make this compact executor accurate enough on the registered synthetic graph cells. It does not distinguish optimization, finite-depth propagation, thresholding, generator/task difficulty, or model-capacity explanations, and it cannot prove why attempt 001 failed. Because the gate failed, do not open confirmation labels or reuse this development set for tuning. Any follow-up that changes the executor, budget, task, or gate needs a distinct preregistered attempt with fresh splits. Keep overall project objective active; prioritize a separately gated FAUSTUS semantic-reasoning H1/H2 study once its sources, task semantics, and evaluation privilege are audited.

A subsequent post hoc decomposition of these same development outputs found poor precision and high false-positive volume on degree-8 cells, with Filler the weakest property; this is descriptive, not causal, and does not alter the gate. See [post hoc error decomposition](POSTHOC_ERROR_DECOMPOSITION.md) and its [reproducible aggregate](POSTHOC_ERROR_DECOMPOSITION.json).
