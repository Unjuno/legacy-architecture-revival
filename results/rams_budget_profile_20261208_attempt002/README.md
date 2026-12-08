# RAMS H1 CPU budget profile attempt 002

Status: `NOT_RUN_BUDGET_EXCEEDED`; this is a resource feasibility screen, not a model-quality result.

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
| Projected full three-seed fit plus fixed overhead | 97,843.92 s |
| Registered budget | 21,600 s |
| Process peak RSS | 1,243,533,312 bytes (1.16 GiB) |
| Registered RSS limit | 12 GiB |

The projection follows Amendment 006: `1.5 × (A_sample/64 × 7,329 × 10 × 3 + B_sample/64 × 7,329 × 5 × 3) + 1,200`. It is about 4.53 times the registered time budget. The RSS gate passes; the time gate fails by a wide margin. Per Amendment 006, the full fit was **not started** and no seed was silently removed.

## Interpretation and limits

This rules out only the frozen RAMS width-16 A/B training plan under its current host and six-hour compute budget. It does not show that the classical route is inaccurate, that H1 is false, that RAMS inference is slow, or that an architecture-level efficiency target is impossible. In particular, this profile does not compare end-to-end inference and cannot support H2/H3 or a historical-cause claim. The single 64-record sample and one host give an uncertain runtime projection; nonetheless, the 4.53× gap is too large to justify the registered full fit within budget.

The H1 score remains `NOT_RUN`; dev/test annotations remain unopened. Preserve this record. Next: return to the project’s already-audited active H1/HDC work and select a protocol whose complete training/evaluation path can fit the available compute without dropping frozen conditions, or register a substantively smaller RAMS route before touching evaluation labels.
