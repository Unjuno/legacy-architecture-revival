# RAMS H1 process-CPU budget profile attempt 003

Status: `NOT_RUN_BUDGET_EXCEEDED`. This is the Amendment 007 resource gate, not a model-quality result.

## Frozen protocol and execution

This is the same 64-record train-only reservoir sample, seed 4508, and exact A/B microprofile registered in Amendments 006–007. Command:

```bash
python scripts/profile_rams_h1_budget.py /tmp/RAMS_1.0c.tar.gz
```

The run sampled 64 of 7,329 train records and scored 373,193 event-role-span pairs through each route. It opened no dev/test archive member, computed no quality metric, and discarded all temporary weights. Runtime: Python 3.12.14, PyTorch 2.6.0+cpu, Transformers 4.46.3, scikit-learn 1.8.0, NumPy 2.3.5; Linux x86_64, five visible vCPUs (AMD EPYC 9V74), 17.58 GiB host memory. Frozen profile code SHA-256: `9fbfd863b3227d2ef929c1230be6f5807f2900b73e1117e33762b40e9432cdce`; source commit `22e07de9a3d2ce17448777eb1b0f96b702e7cf52`.

## Measurements and gate

The aggregate output is preserved verbatim as [`profile_summary.json`](profile_summary.json); it contains no row-level or source-derived content.

| Quantity | A: one pass | B: one micro-epoch |
|---|---:|---:|
| Sample process CPU time | 26.701 s | 88.962 s |
| Sample elapsed wall time | 9.185 s | 22.278 s |
| Process CPU per sample record | 0.417209 s | 1.390032 s |
| Candidate pairs | 373,193 | 373,193 |

Amendment 007's frozen projection gives **368,017.44 CPU-seconds** for all registered A/B seeds and epochs plus the fixed allowance, against a **21,600 CPU-second** cap: 17.04× over. The corresponding elapsed-time projection is 105,931.24 s. Peak RSS was 1,253,240,832 bytes (1.17 GiB), below the 12-GiB gate. The CPU budget fails; memory passes. The registered full model fit was **not run**, and no seed or epoch was dropped.

The earlier attempt 002 correctly retains its measurements as an elapsed-time profile. Attempt 003 supersedes its incomplete CPU-accounting decision. Attempt 001's profiler implementation failure also remains preserved; see its [failure record](../rams_budget_profile_20261208_attempt001/README.md).

## Interpretation

This rules out only the frozen RAMS width-16 A/B training recipe on the available five-vCPU host under the six-hour CPU budget. It does not evaluate accuracy, H1, inference-time efficiency, H2, H3, or historical failure causes. The large process-CPU/wall-time difference reflects multithreaded work and makes the CPU accounting consequential. The 64-record projection is a single-sample, single-host estimate; its 17× margin is large, but should not be described as a precise future runtime guarantee.

The overall research objective stays active. Next: work from audited candidates and source-grounded FAUSTUS priorities, or register a materially smaller complete RAMS route before any dev/test annotation access. Do not start the existing full fit under this failed gate.
