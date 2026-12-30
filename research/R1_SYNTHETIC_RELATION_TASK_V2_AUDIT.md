# Post-run audit: R1 synthetic relation task v2

Status: **post-run interpretation and control-coverage audit** (2026-12-03). The frozen protocol is preserved at commit `82dd595361cb70c3a10cabc1108f0f8d71308720`; this note does not amend its preregistered criteria. Results are archived in [`results/faustus_representation_pilot/relation_task_v2_20261203/`](../results/faustus_representation_pilot/relation_task_v2_20261203/).

## H/T/D/C/U review

- **H — tested claim:** With the partial Figure-8 recognizer and Table-3 proposer fixed, a clean generated graph produces more correct Double-Elaboration target detections than the same graph after the fixed edge corruption procedure. This is a graph-quality sensitivity hypothesis. The project's broader H1—improving a classical mechanism using a learned modern representation—remains **NOT_TESTED** because no learned extractor or representation was used.
- **T — executed test:** O (generated gold graph) versus B (edge drop/relabel plus two distractor edges), 810 paired graphs, 3 seeds, 3 classes, 9 path-shape strata, 10 examples per stratum. The 27 development fixtures checked the independent Table-2 pattern matcher and current mechanism before evaluation. The run records full edges, origins, targets, candidate suggestions, independent labels, and predictions. A post-run verifier independently re-traverses every archived graph with the path-specific regex and matches all 1,620 predictions; it also recomputes edge metrics and summary statistics.
- **D — registered decision:** PASS requires clean-graph label agreement, positive paired oracle-minus-degraded accuracy difference with bootstrap lower bound above zero, and positive gain in each of the three fixed seeds. All conditions passed: 32.6 pp gain, stratified bootstrap 95% CI 32.0–33.1 pp; per-seed gains 32.2, 32.6, and 33.0 pp.
- **C — alternatives:** The generator deliberately makes positives match the tested path language; the degradation may be severe or unlike an actual extractor's errors; N1/N2 are narrow negative controls; the input supplies marker origins and a designated target; and synthetic template patterns cannot represent real semantic ambiguity. No claim that graph degradation approximates errors from a learned extractor is supported.
- **U — uncertainty and limits:** Only three seeds and one fixed synthetic generator were evaluated. The graph detector, not a natural-language system, was tested. No historical failure cause was tested. The result is evidence for sensitivity to graph corruption in this task only. It does not demonstrate learned-representation improvement, generalization to real data, H2, or H3.

## Comparison-group coverage

| Group | Requested role | In this run? | Audit |
|---|---|---:|---|
| A | Hand-authored/classical representation + classical mechanism | No separate condition | The project-authored graph templates define the task, but there is no independent A representation intervention distinct from the generated gold graph. |
| B | Improved/degraded representation + same classical mechanism | Partial | Only controlled artificial corruption is tested. No learned extractor supplies B. |
| C | Distilled/compiled representation + same classical mechanism | No | Not evaluated. |
| D | High-performance teacher | No | No teacher model or learned query representation. |
| E | Directly learned lightweight representation | No | Not evaluated. |
| F | Supervised lightweight neural baseline | No | Not evaluated. |
| G | Distilled lightweight neural baseline | No | Not evaluated. |
| O | Oracle representation + classical mechanism | Yes | Generated gold graph through the partial recognizer/proposer; diagnostic only. |
| BFS/path search | Strong classical search comparator | No | Listed as a future comparison in the protocol but not included in this run. |

The same-marker negative control mentioned in the protocol was also **not included** in the 810-example metric. Existing component fixtures exercise same-origin collision suppression, but that is separate evidence and does not change this run's coverage.

## Cost and system boundary

This run records graph edge counts, JSON-serialized graph bytes, and precision/recall of the corrupted edge set. These byte counts are a serialization-size proxy, not process memory or deployable model capacity. It does not measure propagation transition counts, BFS work, query encoding, lookup, decoding, end-to-end latency, throughput, peak RSS, clock state, energy, or offline extraction/compilation cost. The process used Python 3.12.14 on an x86_64 Linux container exposing 5 CPUs (AMD EPYC 9V74), but no speed comparison was performed. Therefore the run cannot support any computational-efficiency, H2, or H3 conclusion.

## Next evidence needed

1. Add an independently authored statement-to-graph extraction task or a rights-cleared real corpus; keep extracted-edge quality separate from inference accuracy.
2. Compare O/A/B/C with fixed propagation, and include a path-search baseline plus at least one lightweight neural baseline before making mechanism-advantage claims.
3. For H2, measure the complete new-input path and persistent bytes/peak RSS against a strong teacher under matched hardware, backend, precision, and batch conditions.
4. For H3, preregister one task slice where marker propagation could plausibly win, tune BFS and lightweight neural alternatives under comparable budgets, and report negative outcomes too.

