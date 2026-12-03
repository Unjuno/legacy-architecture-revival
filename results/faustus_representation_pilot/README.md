# R1 synthetic graph-quality intervention

Status: exploratory synthetic H1 evidence; confirmatory status **UNCERTAIN** because the protocol was committed with, rather than before, the result. H2/H3 **NOT_RUN**. This is not a learned-representation experiment, real-data result, FAUSTUS text-understanding evaluation, or evidence about historical failure causes.

## Hypothesis and preregistration

H: holding the Figure 8 nine-state recognizer and Table 3 proposer fixed, a complete graph representation improves exact Double Elaboration candidate detection relative to a degraded representation.

The protocol file was written before seeds 404/505/606 were run, but was not committed until the result was saved. This weakens independent auditability, so those seeds are exploratory and a descriptive threshold check only. The protocol specified 100 queries per seed, balanced positive/negative labels, the corruption process, primary metrics, and a pass criterion of at least a 10 percentage-point accuracy gain on every seed plus a paired query-bootstrap 95% interval above zero.

## Confirmatory result

| Representation | n | Accuracy | Positive recall | Negative specificity | Mean edge recall | Mean edge precision |
|---|---:|---:|---:|---:|---:|---:|
| Complete generator graph (oracle) | 300 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| Degraded graph | 300 | 53.3% | 6.7% | 100.0% | 64.4% | 67.5% |

Per-seed accuracy for complete/degraded: seed 404, 100%/55%; 505, 100%/52%; 606, 100%/53%. Paired accuracy difference: 46.7 percentage points; 10,000-replicate query bootstrap 95% interval: [41.0, 52.3] percentage points. The numerical thresholds were met, but this run is not counted as a formal PASS. A new protocol will be committed independently before an unused-seed run.

The degraded graph's zero false-positive count is specific to this generator and noise process. The large difference is expected in part because the complete graph is an oracle containing all task-required paths and the corruption directly removes or relabels those paths. It shows that this fixed mechanism is sensitive to graph completeness on this synthetic task; it does not show that modern learned extraction recovers the graph or that representation was the historical bottleneck.

## H/T/D/C/U record

- **H:** As above; fixed execution mechanism, vary graph quality.
- **T:** `python experiments/faustus_minimal/representation_intervention.py --out results/faustus_representation_pilot/confirm_20261203 --seeds 404 505 606`; 300 paired synthetic queries; no trained parameters.
- **D:** PASS only if complete graph gains >=10 percentage points on each seed and paired bootstrap lower 95% bound >0. Both conditions passed.
- **C:** Oracle leakage/task alignment; graph deletion may be a much harsher or different error than a modern extractor; synthetic relation/path generation; no text parsing or ambiguity.
- **U:** Bootstrap covers query resampling conditional on these three generator seeds; seed count is small. No real corpus, trained extractor, out-of-distribution test, model-size or runtime comparison was included.

## Exploratory run and audit correction

`run_20261203/` (seeds 101/202/303) is retained as an earlier exploratory run. Its output showed a similar large representation gap, but audit found its code applied the relabel probability against all edges rather than conditionally among surviving edges, while the manifest described a conditional probability. That run is not used for the preregistered result. `run_20261203_corrected/` reran those exploratory seeds with the corrected conditional corruption logic. Both exploratory runs and the confirmation are retained; none overwrites another.

## Reproduction and files

```bash
python experiments/faustus_minimal/representation_intervention.py --out results/faustus_representation_pilot/reproduction --seeds 404 505 606
```

The output path must not exist. Each run records the manifest, query-level paired predictions, summary/per-seed metrics, and bootstrap interval. Runtime uses only Python standard library and the local partial FAUSTUS prototype.

## Independently committed confirmation V2

Protocol V2 was committed separately as `research/R1_H1_GRAPH_QUALITY_PLAN_V2.md` before using its seeds. Run: `confirm_v2_20261203/`, seeds 707/808/909, 300 paired queries.

| Representation | n | Accuracy | Positive recall | Negative specificity | Mean edge recall | Mean edge precision |
|---|---:|---:|---:|---:|---:|---:|
| Complete generator graph (oracle) | 300 | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% |
| Degraded graph | 300 | 54.0% | 8.0% | 100.0% | 65.2% | 67.8% |

Per-seed accuracy for complete/degraded: 707, 100%/53%; 808, 100%/53%; 909, 100%/56%. Paired accuracy difference is 46.0 percentage points; the preregistered query-bootstrap interval is [40.3, 51.7] percentage points (10,000 replicates). All V2 criteria pass: each seed gap exceeds 10 pp and the interval lower bound exceeds zero. Therefore **H1 synthetic screening V2: PASS**. This PASS is limited to sensitivity of the fixed recognizer to the specified oracle-vs-corrupted graph intervention. The oracle and synthetic caveats above remain decisive; no learned representation or real extraction was tested.
