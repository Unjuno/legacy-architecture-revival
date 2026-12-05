# R1 synthetic graph-quality intervention

This archive reports the earlier graph-quality runs. The separately preregistered v2 relation-task study and current R1 status are summarized in [the live status page](../../research/STATUS.md); this archive's confirmation-timing uncertainty applies only to the runs documented here.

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

## Registered error-type ablation

The separately committed `research/R1_H1_ERROR_ABLATION_PLAN.md` preceded run `error_ablation_20261203/` (seeds 1111/2222/3333; 300 paired queries). Results:

| Graph variant | Accuracy | Positive recall | Negative specificity | Edge recall | Edge precision | Paired accuracy delta vs complete (95% bootstrap CI) |
|---|---:|---:|---:|---:|---:|---:|
| Complete oracle | 100.0% | 100.0% | 100.0% | 100.0% | 100.0% | reference |
| Drop edges only | 59.0% | 18.0% | 100.0% | 74.3% | 100.0% | -41.0 pp [-46.3, -35.3] |
| Relabel surviving edges only | 70.0% | 40.0% | 100.0% | 86.5% | 86.5% | -30.0 pp [-35.3, -25.0] |
| Add two spurious links only | 99.7% | 100.0% | 99.3% | 100.0% | 82.5% | -0.3 pp [-1.0, 0.0] |
| Combined errors | 54.3% | 8.7% | 100.0% | 65.0% | 66.8% | -45.7 pp [-51.3, -40.0] |

Across these generated queries, deleting required edges hurt recall more than relabeling; adding two random links alone had little effect but caused one false positive. Combined errors had the largest loss. These patterns suggest this fixed path detector is more sensitive to missing/mis-typed required paths than to sparse random distractors under this generator. They do not establish this ordering for real knowledge extraction, other path structures, or language tasks. No threshold was used to claim a hypothesis pass/fail for this ablation.

## Table 3 collision-filter component audit

`collision_filter_audit_20261203/` implements the separately registered check in `research/R1_COLLISION_FILTER_AUDIT_PLAN.md`. Across 3 property-order seeds × 6 marker counts (18 cases), the grouped Table 3 join matched the exhaustive all-pairs reference candidate multiset exactly. For N=640, it checked 65,408 Table-3-compatible pairs versus 204,480 all pairs and emitted 81,792 class suggestions. Across tested sizes the pair-check reduction was about 68%. Candidate output itself can still be quadratic, so this is a constant-factor filter, not an asymptotic improvement. Median naive/grouped time ratios ranged from 2.07× to 2.75× for N≤320 and were 2.20× at N=640; timings are uncontrolled Python observations. The three seeds only permute the same balanced property allocation, and the experiment omits graph propagation, actual path distributions, semantics, KODIAK, and antipromiscuity. This PASS is only for exactness and pair-count criteria in this synthetic component test; it supports no end-to-end FAUSTUS advantage or H1/H2/H3 claim.

Reproduce:

```bash
python experiments/faustus_minimal/collision_filter_audit.py --out results/faustus_representation_pilot/reproduction_collision_filter
(cd results/faustus_representation_pilot/reproduction_collision_filter && sha256sum -c SHA256SUMS)
```

## Combined Figure 8 DFA versus disjoint path DFAs

`combined_dfa_audit_20261203/` compares the Figure 8 combined recognizer with five disjoint DFAs for the Table 2 path languages on identical synthetic typed graphs and marker origins (24 configurations). Accepted marker/concept/property sets and Table 3 candidate sets matched exactly in all cases. The combined DFA expanded no more states than the disjoint machines in any case; median disjoint/combined ratios were 1.65× in state expansions, 1.67× in edge-transition attempts, and 1.81× in uncontrolled Python recognition time. For 600 nodes, base degree 12, 30 markers, median state expansions were 69,389 vs. 110,280 and edge attempts were 845,754 vs. 1,344,837. Candidate output at this cell had median 859,081 suggestions, driven by the dense random background paths and absence of antipromiscuity filtering. The timing excludes collision proposal and agenda work. This is evidence about sharing path-recognizer prefixes in a particular synthetic workload, not a marker-passing advantage over equivalent graph search, and not H3.

Reproduce from the repository root:

```bash
python experiments/faustus_minimal/combined_dfa_audit.py --out results/faustus_representation_pilot/reproduction_combined_dfa
(cd results/faustus_representation_pilot/reproduction_combined_dfa && sha256sum -c SHA256SUMS)
```

## Fixed marker-count cutoff sensitivity

`fixed_cutoff_audit_20261203/` applies thresholds K=2/4/8/16/32 and no cutoff to the same 24 synthetic graph configurations. Uncut aggregate work and candidate counts match the combined-DFA audit, and retained candidate sets are nested monotonically as K rises. Median overall candidate retention / recall of the known planted subset were: K=2, 0.7% / 0%; K=4, 2.3% / 0%; K=8, 10.1% / 0%; K=16, 76.1% / 50%; K=32 and uncut, 100% / 100%. This shows how the deliberately fixed, all-class filter trades candidate volume against recall of planted hub suggestions in this generator. It does not label other suggestions as false positives or estimate runtime savings; propagation completes before filtering. It is not a reproduction of Norvig's dynamic, class-specific antipromiscuity procedure.

Reproduce:

```bash
python experiments/faustus_minimal/fixed_cutoff_audit.py --out results/faustus_representation_pilot/reproduction_fixed_cutoff
(cd results/faustus_representation_pilot/reproduction_fixed_cutoff && sha256sum -c SHA256SUMS)
```
