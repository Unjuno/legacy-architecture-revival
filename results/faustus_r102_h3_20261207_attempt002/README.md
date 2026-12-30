# R102 attempt 002 — paired prefix-supervision screen

Status: **`DEV_SCREEN_FAIL / NOT_RUN_CONFIRMATION`.** The five-seed development screen is complete; both P depth candidates miss the frozen 0.99 micro-F1 and 0.99 exact-set gate by a wide margin. Confirmation was consequently not run. See [`DEVELOPMENT_SCREEN_REPORT.md`](DEVELOPMENT_SCREEN_REPORT.md) for the adjudication and [`INTERRUPTION_RECONCILIATION.md`](INTERRUPTION_RECONCILIATION.md) for the append-only recovery history. This is not a confirmatory H3 result or a conclusion about the overall research goal. No attempt-001 inputs, targets, checkpoints, or development results were reused for fit or selection.

## Registered comparison

E is endpoint-only supervision; P adds fit-only cumulative reachability targets through step 15. Both use the same 16-unit recurrent relational GNN, exact full M0 closure target, serving computation, initialization seeds, graph generator, depth candidates, optimizer, output schema and development-threshold procedure. This is a narrow synthetic H3/auxiliary-training study. H1 text-to-structure acquisition, H2 transfer to a classical executor, full agenda semantics, and historical failure cause remain outside its scope.

The original protocol and three pre-data amendments are in `research/R102_PREREGISTRATION_002*.md`. Revised exact source freeze 002 is `research/R102_ATTEMPT002_CODE_FREEZE_002.json`; it binds 27 source/protocol files at source commit `bae86b33a148fcc94fb0ee3a033d2065154829dc`, with freeze wrapper commit `37a072b`. The first freeze was superseded before any attempt-002 data generation because its budget-exhaustion path still performed development work after the deadline; Amendment 003 and freeze 002 correct and record this.

## Data generation and audits

The frozen generator created 240 fresh graphs: 80 fit, 40 development, and 120 confirmation. Input generation took 2.755 s. The pre-label input auditor passed all 240 graphs, exact split/cell coverage, marker/property allocations and planted witness checks; no labels existed at that stage. After label creation, the independent regex-position BFS verifier passed all 240 full targets and all 80 fit graphs × 15 prefix steps with zero mismatches. Development and confirmation prefix-label file counts are both zero.

Raw inputs, audit sidecars, full targets, fit-only prefixes and manifests are in `data/`. Independent audit records: `data/input_verification.json`, `data/data_verification.json`, `data/prefix_verification.json`. The confirmation split remains unopened by the training process. `data/label_generation_progress.jsonl` preserves per-graph label-generation progress.

## Final development screen

All ten paired E/P rows for seeds 104001, 104003, 104007, 104009 and 104011 are present, and canonical checkpoint hashes, the frozen aggregation, and data/input/prefix audits have been independently rechecked. P mean macro-cell micro-F1 is 0.547319 at K=8 and 0.566730 at K=16; exact-set accuracy is 0.000000 and 0.000750. Neither candidate passes, so confirmation was not eligible. Two original fit durations are missing and remain null; the aggregate wall interval was 12,013.63 seconds against the 22,000-second cap. No H1/H2, confirmatory H3/H_aux, or historical-cause claim follows.

## Original interruption snapshot

The following initial operational snapshot is retained as history; see the reconciliation addendum for its resolution.

The E/P development screen started on 2026-12-08 at 00:11:53 UTC under the 22,000-second amended aggregate cap. The last durable trainer progress snapshot records 4/10 models; four rows are in `models/model_results.jsonl`. E seed 104007 has a complete 30-epoch log and checkpoint, but no durable postfit result row. The active process session was lost during a workspace transport interruption and the terminal exit status is unavailable. The exact process exit cause is unknown. Keep `models/progress.json` as the unchanged last live snapshot; do not interpret it as current status. Full reconciliation is in [`INTERRUPTION_RECONCILIATION.md`](INTERRUPTION_RECONCILIATION.md). The trainer's file-open guard was installed and saved progress reports `confirmation_files_read: false`; there is no development screen, selected config, confirmation output, or confirmation score. Do not run confirmation unless all ten paired models complete and P passes the frozen development gate. Count any continuation against the original amended cap.

Full hardware, software, cgroup, dtype, thread and backend metadata are in `run_environment.json`. Partial development values from four completed result rows are descriptive only; the frozen five-seed gate is not evaluated. No confirmation metric, H3/H_aux decision, or validated efficiency result exists.

## Reproduction

Commands and order are documented in [`research/R102_ATTEMPT002_EXECUTION.md`](../../research/R102_ATTEMPT002_EXECUTION.md). The pre-data data-free runtime estimate and its limits are archived in [`results/r102_attempt002_budget_profile_20261207_r1/`](../r102_attempt002_budget_profile_20261207_r1/README.md).
