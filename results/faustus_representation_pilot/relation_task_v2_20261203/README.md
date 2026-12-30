# R1 synthetic relation task v2

Status: **SYNTHETIC H1 SCREEN — PASS under the preregistered criteria.** This is not real-data confirmation and does not test learned representations, H2, or H3.

See the [post-run control and claim audit](../../../research/R1_SYNTHETIC_RELATION_TASK_V2_AUDIT.md) for group coverage and unmeasured end-to-end costs.

## Protocol and reproduction

The study follows [R1 synthetic relation-task plan v2](../../../research/R1_SYNTHETIC_RELATION_TASK_PLAN.md), frozen before evaluation in commit `82dd595361cb70c3a10cabc1108f0f8d71308720`. It evaluates a project-authored graph task for one Table-3 class, Double Elaboration. The fixed Figure-8 DFA and Table-3 proposer receive two marker origins and a graph; no text parser, learned extractor, KODIAK semantic network, or class-specific acceptance agenda is involved.

Reproduce from repository root with:

```bash
python experiments/faustus_minimal/relation_task_v2.py --out results/faustus_representation_pilot/relation_task_v2_reproduction
```

The output directory must not already exist. Python 3.12.14; implementation uses only the Python standard library plus the repository's `marker_states.py`. Evaluation seeds: 111, 222, 333. Each seed has 10 examples for every class × each of nine `(prefix_D_repetitions, suffix_D_repetitions)` shapes, for 810 base graphs and 1,620 paired predictions. The script first checks 27 development fixtures against an independent Table-2 pattern matcher; it stops before evaluation generation if any mismatch occurs. The locked evaluation is generated only after this agreement.

The comparison is the clean generated graph (O) versus a degraded copy (B): independent edge drop probability 0.25; surviving-edge relabel probability 0.15; exactly two random directed distractor links. The paired bootstrap resamples within seed × class × path-shape strata for 10,000 replicates (seed 27182818). See the frozen protocol for full class construction and decision criteria.

## Results

| System | Accuracy | Positive recall | Negative specificity |
|---|---:|---:|---:|
| Oracle graph | 100.0% (810/810) | 100.0% (270/270) | 100.0% (540/540) |
| Degraded graph | 67.4% (546/810) | 2.2% (6/270) | 100.0% (540/540) |

The paired oracle-minus-degraded accuracy gain is **32.6 percentage points** (stratified paired-bootstrap 95% CI: **32.0–33.1 pp**). Seed-specific gains were 32.2, 32.6, and 33.0 pp. Results were correct in every oracle example and the direction held for all three seeds, so the registered synthetic H1 screen criteria pass. The degradation reduced mean edge precision to 68.4% and recall to 63.2%.

This is evidence that the fixed candidate detector is sensitive to graph corruption on this generated task. It does not show that a learned representation improves over a historical representation, that an extractor can produce the oracle graph, or that FAUSTUS beats a modern model. The positives are deliberately constructed to match the tested path language, and negatives use two specified controls. No runtime, throughput, peak-memory, or energy claim was measured.

## Files and integrity

- `metrics.json`: every graph's edges, origins, target, independent label, candidate suggestions, prediction, edge metrics, and paired system result.
- `summary.json`: aggregate, class-specific and per-seed metrics plus the paired interval.
- `manifest.json`: protocol commit, seeds, environment, corruption parameters and code SHA-256.
- `SHA256SUMS`: checksums for the archived files.
- Re-run `python scripts/verify_relation_task_v2.py` from repository root to independently regenerate target Double-Elaboration candidates from raw edges using the Table-2 `I D* S C D*` pattern, compare all 1,620 predictions, recompute edge precision/recall for all 810 pairs, and verify summaries/checksums.

CPU environment: x86_64 Linux container, AMD EPYC 9V74 with 5 CPUs exposed to the process. Timings were not measured; CPU details are recorded for context only.

