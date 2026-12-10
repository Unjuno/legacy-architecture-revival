# RAMS H1 CPU budget profile attempt 002

Status: `WALL_TIME_SCREEN_FAIL; CPU_BUDGET_GATE_PENDING`; this is a resource feasibility screen, not a model-quality result.

## Frozen protocol and environment

This uses the pre-fit protocol in [RAMS H1 preregistration](../../research/RAMS_H1_PREREGISTRATION_20261208.md) and [Amendment 006](../../research/RAMS_H1_PREREGISTRATION_AMENDMENT_006_20261208.md). The previous implementation failure is preserved as [attempt 001](../rams_budget_profile_20261208_attempt001/README.md). No changes were made to the sample, formula, task, seeds, or quality gates.

Command:

```bash
python scripts/profile_rams_h1_budget.py /tmp/RAMS_1.0c.tar.gz
```

The profiler sampled exactly 64 of 7,329 train rows with reservoir seed 4508 and opened no dev/test members. It ran one pass of A and one disposable B micro-epoch using the pinned encoder revision. No quality metric was computed and every weight was discarded. The host exposed five AMD EPYC 9V74 vCPUs and 17.58 GiB RAM; runtime versions were Python 3.12.14, PyTorch 2.6.0+cpu, Transformers 4.46.3, scikit-learn 1.8.0 and NumPy 2.3.5. Profiler code SHA-256: `254b35f5babc96d888386f58a4065c598e61857ec8c0fe6f6d3b21c0bd17ad8c`.

## Aggregate measurement

| Measure | Value |
|---|---:|
| Sample event-role-span pairs (A and B) | 373,193 |
| A one-pass elapsed time | 9.183 s |
| B one-micro-epoch elapsed time | 19.143 s |
| Projected full three-seed fit plus fixed overhead (elapsed wall time) | 97,843.92 s |
| Registered CPU-seconds budget | 21,600 s |
| Process peak RSS | 1,243,533,312 bytes (1.16 GiB) |
| Registered RSS limit | 12 GiB |

The projection follows Amendment 006's formula, with the measured `perf_counter` elapsed time: `1.5 × (A_sample/64 × 7,329 × 10 × 3 + B_sample/64 × 7,329 × 5 × 3) + 1,200`. This is about 4.53 times the registered time budget. The RSS gate passes and full fitting was not started. The original output named this a CPU-seconds projection, but the timer was elapsed wall time; the process CPU time was not captured. Amendment 007 therefore preserves this as a wall-time warning and runs the exact process-CPU budget gate separately. The original measurement is not overwritten.

## Interpretation and limits

This elapsed-time screen warns that the frozen RAMS width-16 A/B training plan may exceed the available six-hour window by a wide margin. It does not show that the classical route is inaccurate, that H1 is false, that RAMS inference is slow, or that an architecture-level efficiency target is impossible. In particular, this profile does not compare end-to-end inference and cannot support H2/H3 or a historical-cause claim. The single 64-record sample and one host give an uncertain runtime projection. The exact CPU-budget gate is pending the Amendment 007 repeat.

The H1 score remains `NOT_RUN`; dev/test annotations remain unopened. Preserve this record. Amendment 007's process-CPU repeat is the next action before finalizing RAMS's budget status. If the CPU projection also exceeds the cap, do not start the full fit; resume the project's already-audited H1/HDC research or preregister a substantively smaller RAMS route before touching evaluation labels.
