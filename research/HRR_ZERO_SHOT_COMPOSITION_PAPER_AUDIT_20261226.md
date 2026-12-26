# HRR zero-shot composition paper: source and protocol audit

Date: 2026-12-26. Status: **SOURCE-LEVEL PROTOCOL MISMATCH FOUND; NO BENCHMARK PAYLOAD OR MODEL RUN.** This is an audit of one recent preprint and its public code. It is not an independent reproduction, a general rejection of HRR/VSA, or evidence for/against historical causes.

## Primary source and provenance

Randhir Kumar, “Holographic Memory for Zero-Shot Compositional Reasoning in Knowledge Graphs: A Mechanistic Study of Where and Why It Fails,” arXiv:2606.24948v1, submitted 2026-06-23. The inspected version provides an arXiv identifier; no DOI is given in that version. Relevant locations are abstract and scope (pp. 1–2), task definition and Algorithm 1 (p. 3), HRR/cleanup and composition (pp. 4–6), setup (pp. 7–8), results (pp. 9–12), and limitations (p. 13).

The paper links `https://github.com/iamhero2709/holographic-memory`. The public repository HEAD observed on 2026-12-26 was `5f776f151c49106c5c34204b3c0db00feb0a61e2`; GitHub reports author and committer timestamps of 2026-06-21 08:59:40 UTC and the commit message “Add hop1/hop2 probes, updated PDF, new modal scripts; update README,” two days before arXiv v1. This supports, but does not prove, that the source snapshot corresponds to the submitted paper. Its root LICENSE at that revision declares MIT for the software. The source files audited were `modal/modal_experiment1.py` (Git blob `e7dbc6c66800c0930c0cc48d5e432fb16c6752eb`; SHA-256 `309e3f413e808bd01e7160e6b405abd4272cf4ba4850877d1c94755f816387a6`) and `modal/modal_hop2_atomic_probe.py` (Git blob `358e1c096d830834335c01f40a309f93c2c6896b`; SHA-256 `c36efb3aa2c5035732be3918872e5ec3e96e773a56943d45391f14d28410dd46`). Dataset rights were not audited. The code points at a public FB15k-237 mirror; no split files or benchmark examples were fetched or opened.

## Claim and reported results

The paper studies learned HRR and phase-only FHRR memories with a modern Hopfield cleanup on FB15k-237. It reports competitive single-hop retrieval, near-chance two-hop accuracy across five seeds, and probes which it interprets as a superposition-retrieval capacity bottleneck. It additionally proves that its FHRR softmax cleanup is not phase-equivariant. These are the authors’ reported results; no checkpoint, dataset row, saved result file, or external compute run was reproduced here.

The primary question for this project is narrower: does that evidence diagnose a limit of HRR composition, and can it be compared to a lightweight executor? The source inspection finds two task/score mismatches that block that interpretation, plus scope limits.

## Findings

### 1. Query-path construction does not use the training graph

In `modal/modal_experiment1.py`, lines 209–212 create separate train and test adjacency maps. `discover_chains` counts train support from `train_p` (lines 218–223), but constructs every candidate `(h,t)` in `test_reach` by traversing two edges from `test_p` (lines 224–230). It then keeps a relation pair only when its training support is at least 100 (lines 231–234). The hop-2 probe repeats this construction at lines 130–155 and explicitly notes at lines 177–181 that `test_reach` uses test adjacency on both sides.

Meanwhile, the model's Hebbian memory is initialized from the supplied training tensors in `modal_experiment1.py`, lines 286–294, and model updates iterate the training loader at lines 475–487. Thus the benchmark's two edge witnesses for each query are selected from the test split, while the inference memory is trained from the train split. The source does not establish that query-specific witness edges are available to the executor. This is an unseen-edge link-prediction task with a two-edge test-derived label construction, not a controlled execution test over a graph whose facts are supplied to the reasoner.

There is a second terminology mismatch: the filter requires each selected relation pair `(r1,r2)` to have at least 100 training paths (`chain_train[ch] >= 100`). The relation chain has therefore appeared structurally in training, even though it lacks an explicitly supervised composite target. The code can support a “no path-level label” interpretation, but not the paper’s stronger wording that the tested relation chains never appeared in training.

Cross-split edge overlap was not checked because the data payload was deliberately not accessed. Therefore the exact proportion of test witness edges also present in training is `NOT_RUN`; the source-level concern is that construction does not enforce train-supported witness paths.

### 2. Set-valued task is scored as repeated singleton labels

Section 3 defines the answer as a set `A_(h,r1,r2)`. The code stores each reachable `(h,t)` as a separate row and `zero_shot_accuracy` in `modal_experiment1.py`, lines 427–433, counts `argmax == one target t` for each row. It does not group rows by `(h,r1,r2)` or accept any member of that query’s answer set.

If one query has two valid tails and the model returns one of them, the source scorer counts one row correct and the other wrong. It also evaluates the exact same `(h,r1,r2)` input repeatedly for the different tails, so those row outcomes are dependent: one deterministic output cannot match two distinct tails. The mean is answer-set-size-weighted, and per-row binomial tests do not have independent Bernoulli trials. The paper itself notes that some answer sets have multiple valid tails (p. 3), then uses `1/|E|` as its chance baseline. For set-valued correctness with a uniform random entity prediction, the per-query chance is `|A|/|E|`, not `1/|E|`. The paper says its smaller reference makes tests conservative against rejection; for an upper-tail binomial test, using a smaller null success probability yields a smaller p-value and is anti-conservative for rejecting the null. This affects the reported significance framing. The magnitude of the task-score difference and duplicate-query counts cannot be calculated without the unopened benchmark rows.

The finite counterexample in [attempt 001](../results/hrr_zero_shot_paper_source_audit_20261226_attempt001/README.md) reproduces the logic without dataset rows: with two valid tails and a predictor returning one valid tail, the rowwise exact-target score is 1/2 while the set-valued score is 1.0; a uniform draw over four entities has 1/2 chance of landing in that two-answer set, not 1/4.

### 3. The study does not establish an attention-free efficiency result

The code's cleanup computes scores over the full entity codebook, applies softmax, then returns a weighted codebook sum (`modal_experiment1.py`, lines 280–284; FHRR analogue in the same file). The paper identifies this cleanup as a modern Hopfield network and cites the equivalence to scaled dot-product attention (p. 3). It is therefore an attention-like content-addressed retrieval step at inference. The paper does not report a matched full-path latency, throughput, serialized model capacity, or peak-memory comparison against a lightweight neural executor. Its public scripts specify Modal A10G deployment; a probe script estimates a paid run at `$0.20–0.30`. No paid compute was used.

## H / T / D / C / U

- **H:** The paper’s source may show a specific failure mode for a fixed-width superposed HRR memory, but its published protocol must first demonstrate (a) valid query paths under the stated graph-availability condition and (b) set-valued scoring consistent with the task definition.
- **T:** Compare paper §3 and Algorithm 1 with the pinned source at the file/line locations above; run `python scripts/audit_hrr_compositional_protocol_semantics.py` on a hand-authored finite fixture. Do not access benchmark rows or run the author's paid Modal jobs.
- **D:** Source audit found the two mismatches above; finite logic fixture passed. Classification: `SOURCE_PROTOCOL_CONCERN`; the paper’s near-chance result is not adopted as evidence of an essential HRR limit. H1/H2/H3 are all `NOT_RUN` by this audit.
- **C:** The authors may intend “zero-shot” to mean no explicit path-supervision labels. Even under that narrower meaning, test-side paths are not enforced as available input facts and valid answer sets are reduced to singleton rows; those choices do not isolate the executor’s composition capacity.
- **U:** No dataset rows, split-overlap counts, checkpoints, results JSON, or runtime were inspected/replayed. Only one arXiv preprint and one author repository revision were checked. Exact numerical impact and whether an amended protocol changes the outcome remain unknown.

## Decision and next useful step

Keep the paper as a **mechanistic hypothesis and source-audit lead**, not a confirmed HRR failure or efficiency result. Do not replicate its current metric or use its outcome to conclude that HRR fundamentally cannot compose. A future distinct study would have to use facts actually available to the executor, predeclare held-out relation-chain vs held-out-edge semantics, score complete answer sets, include a comparable lightweight neural baseline, and measure all runtime retrieval operations. It would also need a rights/provenance check for its graph source and an authorized no-paid-compute execution path. This screen authorizes none of those data or compute steps.
