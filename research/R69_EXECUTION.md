# R69 execution record

R69 is a preregistered H3 workload scaling study. Its code does not fit or modify either R68 route. The rule tables and MLP checkpoints are checked against the R68 SHA256 values in `experiments/r69_query_density/config.json` before scoring. The marker route calls the unchanged R68 executor; the MLP route calls the unchanged R68 feature builder and checkpoint architecture.

## Frozen generation and scoring sequence

Run all commands from the repository root after the source-freeze commit. First verify the committed R69 source manifest:

```sh
python scripts/verify_r69_source.py
```

For each stage, program, and Q, generate and audit a split. Generate only development first; do not generate confirmation until development gates have been committed. Example:

```sh
python experiments/r69_query_density/generate_data.py --stage development --program-seed 6713 --query-count 8 --output results/r69_query_density_20261206_r1/development/program_6713_q8
python scripts/audit_r69_data.py --stage development --program-seed 6713 --query-count 8 --data results/r69_query_density_20261206_r1/development/program_6713_q8/program_6713_q8.jsonl --manifest results/r69_query_density_20261206_r1/development/program_6713_q8/manifest.json --output results/r69_query_density_20261206_r1/development/program_6713_q8/audit.json
```

Repeat for all registered program seeds and Q levels. Each standalone generator command replays and discards the earlier Q levels from the same PCG64 stream, so each level is identical to sequential generation in ascending Q order while receiving distinct graph/entity IDs.

After committing audited development data, run `scripts/evaluate_r69.py` per cell, then `scripts/bootstrap_r69.py` and `scripts/gate_r69_development.py`. Only cells whose development gate passes may receive confirmation data. Confirmation generation uses the independent registered seed offset. Commit and audit all eligible confirmation data before scoring. Score once with the same evaluator, bootstrap accuracy and latency by graph cluster, independently replay predictions from `route_predictions_seed{41,53,67}.jsonl` and bootstrap with `scripts/replay_r69.py --predictions <seed41-file> <seed53-file> <seed67-file>`, and profile memory in separate processes:

```sh
python scripts/profile_r69_memory.py --route marker --program-seed 6713 --seed 41 --query-count 8 --data <confirmation-jsonl> --audit <audit-json>
python scripts/profile_r69_memory.py --route mlp --program-seed 6713 --seed 41 --query-count 8 --data <confirmation-jsonl> --audit <audit-json>
```

Save one JSONL row per route × model seed in each program/Q confirmation memory directory and adjudicate with `scripts/adjudicate_r69_cell.py`; combine all 12 program/Q reports with `scripts/adjudicate_r69_family.py`. Never replace existing result paths; every retry uses a new attempt path and preserves failures. If any registered positive pool is too small, the generator preserves `attempt.json`, marks the split generation failed, and does not selectively resample or score it.

## Runtime accounting

The timed unit is one graph request at batch size one, including JSON parsing, graph indexing and closure/query answers for marker passing, or JSON parsing, feature construction, MLP inference and answers for the MLP. Warm-up calls are separate from the three alternating-order measurement repeats. Report artifact load/storage separately. Memory is measured in isolated workers processing each entire 600-cluster confirmation split; the marker worker must import neither Torch nor NumPy. The experiment runs on the available host/backend only; hardware-specific speed differences are not architectural proof. Offline teacher training and table extraction costs are recorded as inherited R68 costs, not hidden as zero-cost universal preprocessing.
