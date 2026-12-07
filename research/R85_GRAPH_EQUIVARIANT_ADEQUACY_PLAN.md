# R85: Graph-equivariant comparator adequacy after R84

Status: **PROTOCOL DRAFT; NO R85 DATA OR MODEL OUTPUTS.** This is a new comparator-adequacy screen motivated by—but not a causal test of—the R84 failure. R84's development split is closed. Do not load it into training, feature selection, threshold choice, or R85 scoring. No confirmation data may be generated under this plan.

## Scope and separation of claims

R85 asks whether an input-equivalent, attention-free graph-aware neural comparator can meet a predeclared adequacy floor on a fresh synthetic reachability task. It is not H1 or H2, does not test a historical architecture's efficiency, and cannot explain why the R84 MLP failed. If R85 passes, a separate H3 confirmation protocol must be written and committed before any confirmation split or efficiency outcome is generated.

## H / T / D / C / U

### H (adequacy hypothesis)

At least one preregistered two-layer relational message-passing neural network, given the same directed graph, fact-set, and target information as R84's classical marker, reaches at least 95% exact dev accuracy on a fresh graph-family split for proof depths 1–4. A score above this floor establishes only comparator adequacy for a future, separately registered H3 study. It does not establish that permutation symmetry was the cause of R84's score.

### T (minimum test)

1. Before generating any new examples, freeze the final data generator, feature/label contract, train/dev seed lists, architecture, training settings, thresholds, audit code, and this plan in a clean commit/code lock.
2. Generate a new project-authored CC0 synthetic corpus under `results/r85_graph_equivariant_adequacy_<date>_r1/`, disjoint from R84 by both graph identity and directed graph isomorphism. R84 examples or model outputs must not be input to the generator or training pipeline. Use 1,000 fit theories and 1,000 dev theories, five fixed clusters of 200 each per split, 32 stratified queries per theory (16 positive, four each at positive proof depths 1–4; 16 unreachable negatives). Publish deterministic generation rules and complete hashes.
3. Main candidate: two-layer directed relational message-passing GNN. At layer ℓ, update node h_v by `ReLU(W_self,ℓ h_v + W_in,ℓ sum_{u:(u,v) in E} h_u + W_out,ℓ sum_{w:(v,w) in E} h_w + b_ℓ)`. Each query initializes all node states with identical constant channels plus two binary channels identifying membership in the nonempty fact set and the target. The output logit is `w_out · sum_{f in facts} h_f^(2) + b_out`; classify positive iff logit ≥ 0. Width is 64 in both layers. This query-conditioned reachability model receives the same graph/facts/target as the marker and has no node-ID or positional embeddings. No attention, pretrained encoder, external model, learned oracle, exact closure features, or test-time service calls.
4. Fit three fixed seeds `{17, 29, 43}` on all registered fit queries. Freeze Adam lr 0.001, weight decay 0.0001, batch of 128 theories (all registered queries for each selected theory), maximum 100 epochs, gradient norm cap 1.0, binary cross-entropy with logits averaged over queries, and final-epoch checkpoint only. There is no early stopping or dev-based checkpoint selection. Theory order is permuted deterministically each epoch from `seed + 1000*epoch`; every query within each selected theory is included. All seed runs use identical examples and settings except initialization/order seed. If training is nondeterministic, record it and fail closed.
5. Compute an exact BFS oracle and classical marker on all fit/dev rows. Independently reparse every graph and query from raw generated source and recompute answers with a separately implemented stdlib BFS verifier. Require exact agreement among generator labels, verifier, and marker on every row. Keep raw predictions and all per-query IDs; calculate theory-cluster bootstrap intervals (10,000 replicates, seed 85001) and per-seed results.
6. A secondary, preregistered symmetry diagnostic may train the exact R84 dense MLP definition on the fresh R85 fit data, but it is not the adequacy candidate and cannot be used to choose GNN settings. If run, it is reported descriptively beside the archived R84 aggregate; no R84 split is reopened and no causal interpretation is permitted. Prefer omitting this comparison unless separate compute budget is registered.

### D (decision)

The R85 candidate is `COMPARATOR_ADEQUACY_PASS` only if: (a) independent data/oracle/split/code-lock audits all pass with zero discrepancies; (b) each of the three fixed GNN seeds scores at least 95% overall exact accuracy on the single fresh dev split; (c) each seed's accuracy is at least 90% in every one of the five frozen strata (four positive depths and unreachable negatives); and (d) no missing outputs, failed seed, or protocol deviation occurs. Report integer counts, per-seed values, macro mean across the three seeds, per-stratum scores, and a theory-cluster bootstrap 95% CI per seed and for the paired seed-mean accuracy. The bootstrap resamples the 1,000 dev theories with replacement (10,000 replicates, seed 85001); all queries belonging to a sampled theory remain together. The 95% floors are adequacy gates, not confirmatory performance claims. If any seed or stratum misses, record `FAIL_COMPARATOR_ADEQUACY`; otherwise `UNCERTAIN` only for a prespecified audit/measurement uncertainty with no integrity failure. Integrity/oracle disagreement is `INVALID_RUN`, not a model failure. No reruns on the same dev set, tuning, or threshold changes are allowed. Confirmation remains `NOT_RUN` after any R85 outcome until its own H3 preregistration exists.

R85 does not measure marker-versus-GNN speed. If adequate, H3 must compare exact marker and frozen GNN on identical fresh confirmation graphs/queries; require marker accuracy noninferiority (paired theory-cluster 95% CI lower bound >−1 pp), ≥2× complete-path speed (GNN/marker paired CI lower bound ≥2.0), zero learned marker parameters and marker peak RSS no greater than every GNN seed. Include parsing/input construction, query expansion, inference/search and decoding; report Q=1/16/64/256, batch-1 latency and throughput, checkpoint and state bytes, isolated peak RSS and backend/hardware. Efficiency must be adjudicated separately from adequacy.

### C (competing explanations)

- R84's MLP may have failed because node permutations obscure a function the flat MLP can represent but not learn with the frozen data/optimizer/capacity.
- The generated task may make unreachable negatives distributionally different; performance may reflect generator-specific cues, not graph reasoning.
- A two-layer message-passing model may be inadequate for long paths or query-conditioned reachability despite permutation equivariance.
- Fit/dev graph-family sampling or finite theory count may yield unstable estimates; multiple queries per theory require theory-clustered uncertainty.
- High fit accuracy would not identify the cause of poor R84 dev accuracy; only a controlled, sufficiently powered ablation on fresh data could do so.
- A GNN can pass adequacy yet be slower, larger, or less memory-efficient than marker passing; that is an H3 outcome, not an R85 gate result.

### U (uncertainty)

High before the experiment. R85 evaluates one project-generated task, one fixed GNN, and one fresh fit/dev split. It cannot establish natural-language feature construction, H1 representation lift, H2 transfer, broad OOD, backend-neutral efficiency, or historical failure causes. Even after a PASS, confirmation uncertainty must be measured independently.

## Reproducibility requirements

Record source revision, environment, Python/Torch/NumPy versions, CPU model and visible core count, OS/kernel, thread count, numeric precision, deterministic settings, all seeds, exact commands, split membership hashes, per-epoch fit diagnostics, checkpoints, raw predictions, oracle output, verifier output, timings and memory if measured, and SHA-256 for every artifact. Keep exploratory and confirmatory records separate. Preserve failures/partials and never overwrite prior result archives. Do not add unmeasured performance or energy claims.

## Next action

Before registration is final, conduct an input/output-contract and implementation feasibility review (no data access), then freeze source and code. Only after that clean freeze may fresh fit/dev data be generated. If CPU budget cannot complete three seeds, record `NOT_RUN_BUDGET` without reducing seeds, changing gates, or accessing confirmation.

## Provenance and related work

- R84 plan and result: [preregistration](R84_MULTISTEP_MARKER_H3_PLAN.md), [audited outcome](../results/r84_fit_dev_20261207_r1/README.md).
- R84 source-only cause audit: [R85 pre-protocol audit](R85_R84_MLP_ADEQUACY_SOURCE_AUDIT.md).
- Prior R-GCN adequacy gates on distinct bAbI tasks: [Task 19](../results/babi_task19_rgcn_adequacy_20261204_r3/README.md), [Task 18](../results/babi_task18_rgcn_adequacy_20261205_r1/README.md). Their scores are not R85 results and do not transfer across tasks.
