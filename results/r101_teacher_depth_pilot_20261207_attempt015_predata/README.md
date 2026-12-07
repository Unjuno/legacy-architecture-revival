# R101 teacher depth-adequacy pilot 002 — pre-data attempt 015

Status: **DATA-FREE SEQUENTIAL RNG AND BUDGET PREFLIGHT PASS; SOURCE REVIEW REQUIRED.** No task rows, labels, fits, predictions, or scores were created.

## H / T / D / C / U

- **H:** a sequentially consumed PCG64 input stream can be independently replayed exactly for consecutive graph draws and all registered probes; the audited source and downstream stage gates remain consistent; the full-path training projection stays within four CPU-hours.
- **T:** generate and independently audit three consecutive graphs for each registered program/split seed in memory; reconstruct all 192 exact-seeded probe cases; check closure depths, target-vector tables, collator tensor equivalence, model gradient connectivity, frozen-source guard behavior by source hash, and the collate-inclusive CPU profile.
- **D:** all three streams × three consecutive draws and all 192 probes match exact independent reconstruction; all mechanics and tensor checks pass; projected CPU is at most 14,400 seconds.
- **C:** only in-memory fixtures were used, and smoke/auditor implementations share this repository. No registered task data, trained models, teacher-adequacy or semantic benchmark evidence was produced. The throughput projection is an exploratory CPU estimate on this backend.
- **U:** this was executed against a dirty worktree based on commit `8f51b91217b4d3fe7a1a9faf683124fc03c8c111`; no independent source review exists yet. Runtime and projected total can vary by backend and host load.

## Outcome

`PASS_DATA_FREE_SCHEMA_AND_BUDGET`. The exact sequential stream replay passed for three consecutive in-memory graphs under each of program seeds 404, 505, and 606. All 192 registered probe cases passed exact seeded graph and table checks. Optimized collation matched the independent reference tensors, and query-head gradients were finite.

Two exploratory runs in this dirty worktree both passed the mechanics gate but showed noticeable profile variance. The first projected 9,638.76 CPU seconds; the archived rerun projects **11,213.92 CPU seconds** (train step 0.16770 s; development step 0.03996 s), for nine 60-epoch fits plus development passes against the 14,400-second cap. The archived projection has a 1.28× margin and is the controlling recorded value; neither run is a measured end-to-end benchmark. The rerun had 175,505 parameters. Environment: Python 3.12.14, PyTorch 2.6.0+cpu, NumPy 2.3.5, Linux x86_64, five visible CPUs, four-CPU cgroup quota, peak RSS 345,116 KiB. Exact per-run fields and source identity appear in [profile run 01](profile_run01.json) and [mechanics/profile run 02](mechanics_and_profile.json).

The audit change addresses a concrete gap: earlier code reset the independent graph replay stream per graph even though generation consumed one continuous stream per split. Exact label RNG consumption is also checked, with a separate in-memory parity check that calls the production labeler across nine sequential fixtures. The frozen-source guard now requires the exact HEAD only at pre-data gates and otherwise enforces the archived review/freeze bindings and source-file hashes, so later result commits do not invalidate reruns.

Reproduction:

```bash
PYTHONPATH=. python scripts/smoke_r101_teacher_pilot002.py \
  --report /tmp/r101_teacher_depth_pilot002_predata_attempt015.json
PYTHONPATH=. python scripts/test_r101_teacher_pilot002_label_rng.py
```

The report is an exploratory dirty-worktree smoke, not a clean frozen-source artifact. After committing the amendments, rerun the smoke on the exact clean reviewed source before any data generation. Preserve this attempt even if that subsequent run differs.
