# Integration: direct structure generation

“Structural Hypernetwork” is a provisional label, not a novelty claim.

## Current project map

| Route | Inputs / outputs | Evidence | Gap |
|---|---|---|---|
| FAUSTUS: experiments/faustus_minimal/marker_states.py, candidate_filter.py, agenda.py, segment_runner.py | typed semantic-link graph + markers -> accepted path markers and Table 3 candidate proposals; agenda/segment behavior is partial | scripts/verify_faustus_minimal.py finite mechanics; R1 combined-vs-disjoint DFA exact parity on 24 synthetic graphs with less state/edge work; R21 exact-output/search comparisons | no learned language/observation-to-structure stage. Reuse fixed executor; do not repeat R1/R21 |
| R80/HDC/HRR: experiments/r80_quite_h1/ and results | data -> vectors/labels/retrieval | narrow task-specific positive and negative findings; saved R80 route 0/60 numeric per seed | no executable-structure generation |
| R81/R82: experiments/r81_typed_ir/, experiments/r82_typed_ir/ | synthetic BN CPT/QE descriptions -> same fine-tuned FLAN-T5-small emits A direct ProbLog or B typed records -> fixed ProbLog executor; verify_route independently replays QEs | old R82 attempt002 B solver-validity 68.375%, below gate; current budgeted seed101 A replay is 195/1024 numeric and 6/1024 correct; B has 50/1024 valid and 5/1024 correct, below the frozen gate | row-level translation, not reconstruction of a whole system from behavior |
| R101: experiments/r101_teacher_pilot002/model.py and train.py | relation-specific message passing on graph + query -> answer logits | source review gate remains closed | not structural generation; do not run behind gate |
| R109: experiments/faustus_minimal/dfa_reconstruction/ | 12 membership examples -> complete 3-state DFA structure | 1,028 synthetic targets, structure split, independent product-BFS audit; MLP validity 70.8–79.2%, functional match 0–0.65%; enumeration 38.3% | first bounded direct-structure pilot fails both preregistered gates; no claim about broader models/tasks |

Project conventions: H/T/D/C/U, clean source commit, independent validation, multiple seeds/uncertainty, complete-path costs and immutable result attempts. Runtime is CPU-only, pinned torch/Transformers/ProbLog and local FLAN-T5-small. No energy meter, paid API or external compute. classical_ai_research.html and packing_probe.py were not found. No global H01-H12 ledger or canonical 42-method catalog was found; retain existing experiment-specific H1/H2/H3 and add this crosswalk to research/AGENDA.md.

## H01-H12 status

| ID | Current project status |
|---|---|
| H01 historical outcomes depend on conditions | UNTESTED_CAUSAL; Norvig (1989) discusses representation/integration, but R1/R21 are not historical replication |
| H02 non-generative recovery can work | SUPPORTED_NARROW_NOT_GENERAL by R1/R21 task-specific executor evidence |
| H03 data/knowledge supply dominates | NOT_ISOLATED |
| H04 generated supply relaxes it | NOT_TESTED; procedural labels and R82 output generation are not knowledge-supply evidence |
| H05 amortized generated system beats per-query direct generation | NOT_TESTED |
| H06 upstream gain transfers downstream | PARTIAL_TASK_SPECIFIC; R1 is diagnostic, R82 B row-level QE exactness did not transfer to complete-network validity |
| H07 matched-budget iterative feedback wins | NOT_TESTED |
| H08 meta-model emits executable discrete structure | FAIL_PILOT_GATES for the fixed 3-state MLP: 70.8–79.2% validity vs 95% gate; broader family NOT_TESTED |
| H09 direct output lowers construction cost | NOT_TESTED |
| H10 synthetic classical teachers support unseen structure reconstruction | FAIL_PILOT_GATES in R109: direct model 0–0.65% language equivalence vs 38.31% candidate enumeration; broader models/tasks NOT_TESTED |
| H11 upstream scaling transfers at fixed downstream capacity | NOT_TESTED |
| H12 heterogeneous method selection wins | NOT_TESTED |

## Candidate alias groups

Use existing agenda records; merge only when operators/assumptions match and preserve original aliases/IDs: expert systems/rule bases; ontology/taxonomy; knowledge graph; ILP; FOL; ASP; fuzzy inference; weak supervision/label aggregation; regex/finite automata; BM25; case-based reasoning; CRF; linear/logistic; SVM; tree/list; random forest; GBDT; kNN; naive Bayes; PCA; ICA; clustering; Bayesian network/causal discovery; HMM; Gaussian process; AR/ARIMA; Kalman; PDDL planning; constraint programming; A*/pattern databases; greedy; dynamic programming; branch and bound; SAT/SMT; LP; ILP/MIP; genetic algorithms/programming; simulated annealing; iterated local search; ant colony; Monte Carlo/MCTS; Bayesian optimization; program synthesis/component extraction; symbolic regression; SINDy; PID; LQR; MPC; fuzzy control; queueing/discrete-event simulation. Avoid empty per-method docs.

## First direct-structure pilot (after R82 seed101 decision)

Output one canonical complete DFA: state count, transition table, start state, accept set. Input is a set of string membership observations and labels. Compile to a fixed recognizer.

A procedural classical teacher generates reachable minimal small DFAs and labels queries. Split by canonical DFA structure before any state/symbol renaming. Hold out structures; vary observation sparsity, string length and label noise. Compare (A) non-generative candidate elimination over the same finite DFA class and exact observation set, (B) a small permutation-invariant model emitting the whole typed structure once, and (O) teacher DFA as diagnostic. No reranking, counterexample repair or additional queries in the primary comparison.

Independent checks: typed output, total deterministic transitions, bounds, reachability, canonicalization, and product-automaton BFS equivalence. Report exact structure match, functional equivalence and held-out query accuracy separately; finite examples do not prove equivalence. Separate teacher data, training/search, validation, compile, serving, executor and correction costs; compare both equal query count and equal CPU budget.

H/T/D/C/U: H—on held-out structures direct prediction beats the best consistent enumerated candidate in equivalence from identical observations, with zero model calls after compile. T—small registered family, structure split, CPU set model, enumeration, teacher diagnostic, independent product-BFS, multiple seeds. D—outputs all validate; PASS only if predeclared paired lower CI for equivalence exceeds enumeration; otherwise FAIL/UNCERTAIN. C—non-identifying observations, state-label leakage, small class, shared motifs, strong enumeration. U—synthetic small alphabet/state cap; energy and human correction unmeasured.

R82 seed101 A/B and independent replay are complete; B failed the frozen validity gate and later seeds were not run. The full failure record is results/r82_budgeted_development_20261226_attempt001/. R109 then ran the frozen three-state DFA pilot; independent checks passed, but its MLP failed both direct-structure gates. See results/r109_dfa_direct_structure_20261226_attempt001/. Next diagnose training-set structure recovery and observation ambiguity before changing the target family. Keep project ACTIVE; this bounded failure is not a family-wide limit.