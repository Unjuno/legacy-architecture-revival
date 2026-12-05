# SHRUTI-CM5 marker-frontier mechanics screen

This runner implements the narrow preregistered subset in [`research/R3_SHRUTI_CM5_MARKER_MECHANICS_PLAN.md`](../../research/R3_SHRUTI_CM5_MARKER_MECHANICS_PLAN.md). It compares a backward marker-frontier procedure with an independently coded bottom-up least-fixed-point oracle on project-generated positive Horn theories.

It does **not** simulate neuron oscillations, implement the entire CM-5 system, use a distributed backend, or measure an architecture speed advantage. Simulated partition IDs only route/log local-frontier messages in one process. Do not cite it as a faithful SHRUTI/CM-5 reproduction.

After committing the plan and runner in a clean commit, run from the repository root:

```bash
python experiments/shruti_cm5/marker_mechanics.py \
  --run results/shruti_cm5_marker_mechanics_YYYYMMDD_r1 \
  REGISTERED_COMMIT_SHA
```

The run refuses to overwrite a non-empty output directory or run from a dirty/mismatched commit. It saves the generated theories, every query/answer for all seeds and partition counts, summary, environment, and SHA-256 manifest. Python standard library only.


Independent verifier: `python scripts/verify_shruti_marker_trace.py` checks the frozen archive without importing this runner. It validates candidate/expansion/prune events, marker routing, answer witnesses, forward-oracle parity, unique row keys and archive hashes. The audit is archived in the mechanics plan and result report.
