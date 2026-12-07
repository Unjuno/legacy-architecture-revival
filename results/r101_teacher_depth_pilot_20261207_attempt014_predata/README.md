# R101 teacher depth-adequacy pilot 002 — pre-data attempt 014

Status: **EXACT SEEDED MECHANICS AND CPU-BUDGET PREFLIGHT PASS; INDEPENDENT SOURCE REVIEW REQUIRED.** No registered rows, labels, fits, predictions, or scores were created.

## H / T / D / C / U

- **H:** preserving probe node order from the frozen PCG64 permutation and independently reconstructing graph/probe streams can pass all registered mechanics cases without exceeding the four-CPU-hour profile cap.
- **T:** independently reconstruct regular graph fixtures and all 192 matched-context probe graphs using Amendment 003/004/005 seeds and draw order; require exact graph and metadata equality; run all prior schema, closure, collator-equivalence, gradient, and full-path profile checks.
- **D:** three regular graph fixtures and all 192 probe fixtures exactly match the independent PCG64 reconstruction; all structural/closure checks pass; collator tensors match; head gradients are finite; projected CPU ≤14,400 seconds.
- **C:** the test is data-free and uses a same-workspace implementation, plus an independently written reconstruction. It does not establish teacher adequacy, H1/H2/H3, or architecture performance.
- **U:** the source was under modification based on commit `274ef7c`; this report records `working_tree_dirty: true`. The external review and clean final source freeze have not yet occurred.

## Outcome

`PASS_DATA_FREE_SCHEMA_AND_BUDGET`. The independent auditor found that the previous `probe_graph` sorted the three seeded node IDs before rebuilding the path, contrary to Amendment 005. This changed the frozen permutation-to-path order in 159/192 registered in-memory probes. No task data had been generated. The builder now follows the temporary directed path order, and the smoke checks exact PCG64 reconstruction for all 192 registered probe seeds. The auditor also replays the exact fit graph seeds and compares all edges and sidecar fields.

Profile: 175,505 parameters; train step 0.16078 CPU seconds; development step 0.03181 CPU seconds; projected workload **10,399.84 CPU seconds** against the 14,400-second cap. Environment: Python 3.12.14, PyTorch 2.6.0+cpu, NumPy 2.3.5, Linux x86_64, 5 visible CPUs, 4-CPU cgroup quota, peak RSS 352,768 KiB. Full source hashes and report fields are in [mechanics_and_profile.json](mechanics_and_profile.json); it records the dirty source state explicitly.

The exact-seed check closes the audit gap prospectively in source. Amendment 010 records the correction. The latest source still needs a clean commit, source freeze, and independent review before any task rows may be generated.

Reproduction of the data-free check:

```bash
PYTHONPATH=. python scripts/smoke_r101_teacher_pilot002.py \
  --report results/r101_teacher_depth_pilot_20261207_attempt014_predata/mechanics_and_profile.json
```
