# R6: RETE/TREAT working-memory update diagnostic

Status: protocol registered before data generation on 2026-12-04; r3 completed as **FAIL_NARROW_SCREEN** under the frozen joint speed/memory criterion. See [r3 result archive](../results/rete_treat_update_20261204_r3/README.md). r1 runner failure and r2 timing-contaminated attempt are retained.

## Research question

How do two historical many-pattern/many-object matchers trade retained intermediate state against matching work when a working memory changes? This tests a narrow algorithmic claim (H3); it does not test whether modern learned representations repair a historical knowledge-acquisition bottleneck (H1/H2), nor explain historical failure.

## Primary sources and scope

- Forgy, C. L. (1982), “Rete: A Fast Algorithm for the Many Pattern/Many Object Pattern Match Problem,” *Artificial Intelligence* 19, 17–37. DOI: [10.1016/0004-3702(82)90020-0](https://doi.org/10.1016/0004-3702(82)90020-0). Author-hosted OCR: [PDF](https://www.csl.sri.com/users/mwfong/public_html/Technical/RETE%20Match%20Algorithm%20-%20Forgy%20OCR.pdf). The paper frames production-system LHS matching as many-pattern/many-object matching, describes a network that shares tests and retains partial matches, and targets repeated matching over slowly changing working memory. It also discusses algorithm and implementation efficiency, so historical conclusions are hardware/compiler-specific.
- Miranker, D. P. (1987), “TREAT: A Better Match Algorithm for AI Production Systems,” AAAI-87, 42–47. [Proceedings PDF](https://cdn.aaai.org/AAAI/1987/AAAI87-008.pdf). The abstract reports five OPS5 program comparisons where TREAT beat RETE, often by >50%; the introduction says TREAT uses conflict-set support and tests a conjecture that retaining condition-element support can cost more than it saves. Those are the authors’ reported results, not a modern replication. The work explicitly draws a relational-query analogy.

Our implementation is a transparent Python research implementation of a constrained positive, conjunctive-rule fragment, not a complete OPS5/RETE or TREAT interpreter. No negation, RHS actions, conflict resolution, repeated-variable-in-a-single-condition predicates, or production firing is covered. Claims must use “RETE-style” / “TREAT-style” where appropriate.

## Hypotheses and decision rules

- H: At fixed rule/fact workload, a RETE-style retained alpha/beta network and TREAT-style retained conflict set produce identical complete instantiation sets under additions/deletions; their relative time and retained-state costs vary predictably with update locality and join selectivity.
- T: Generate project-authored typed fact/rule workloads with deterministic seeds; execute batches of single-fact insertions/deletions over shared predicates, from the same initial state. Compare incremental RETE-style propagation, TREAT-style conflict-set maintenance, and a from-scratch indexed join baseline. Independently recompute the complete conflict set after every batch and validate all methods. Measure setup, updates, full-path latency, operation counts, stored tuple counts, serialized state bytes, and process peak RSS. Use at least 5 seeds and paired seed-cluster bootstrap intervals.
- D: Exact match parity is mandatory. Primary H3 gate: on at least one preregistered update regime, a classical incremental method must be >=2x faster end-to-end than from-scratch indexed joins with a paired 95% CI excluding 1, while its retained-state bytes and peak RSS are each <= baseline; otherwise FAIL if CI rules out 2x, UNCERTAIN if inconclusive. RETE-vs-TREAT is a descriptive registered contrast and not itself the H3 target.
- C: Python object overhead, optimizer/runtime implementation, update locality, join order, and workload family may dominate; relational databases may outperform both specialized implementations.
- U: Synthetic project-authored rules do not establish language understanding or knowledge acquisition; algorithm proxies do not reproduce OPS5/CM-5; a single host gives no hardware-general claim.

## Workload and measurement protocol

Use generated positive binary/ternary predicates; rules have 2–4 conjunctive conditions and shared variables. Vary (a) total facts, (b) rule count and shared condition prefixes, (c) match selectivity, and (d) update locality: facts absent from all rule predicates, facts matching only one alpha condition, and join-completing updates. Each seed generates all methods' identical workload. Include initialization and all input handling in end-to-end wall time; separately report matcher setup and per-update median/p95. Warm-up and repetitions, Python version, CPU, OS, batch size, and serialized state definition must be recorded before interpreting speed. Preserve all predictions, operation counters, and raw per-cell timings.

## Interpretation guardrails

This is a narrow H3 engineering screen. It does not count as H1/H2, a proof of historical performance cause, or broad evidence about all production systems. If the baseline or workload is inadequate, report NOT_RUN/UNCERTAIN rather than a win. Preserve failed runner/audit attempts and never overwrite prior archives.

## Measurement correction recorded before r3

The first runner execution (r2) included independent oracle computation inside the wall-clock interval, making its end-to-end latency unsuitable. It also used one invocation per seed. The r2 archive is retained with this limitation and is not used for H3 decision. Before r3, the runner was changed to one discarded warm-up per method, three timed repetitions per seed with rotated method order, input JSON decoding and matcher setup included, output canonicalization included, oracle checks outside timed intervals, and a separate tracemalloc replay. These changes affect measurement validity only; workloads and thresholds are unchanged. The registered seed remains the statistical unit; average the three repeats within each seed before paired intervals.

## Memory measurement implementation note (before separate audit replay)

The r3 timed runner captured `tracemalloc` but not process RSS or serialized retained state, both named in the registered measurement plan. Before assigning any H3 status, a separate untimed replay will run one seed/method per fresh Python process and record `resource.getrusage().ru_maxrss` (Linux KiB) plus maximum canonical-JSON bytes of working memory, alpha indexes, shared rule definitions, and method-specific retained partial/conflict tuples across initialization and all events. This is an audit of the already-frozen r3 workloads, not a new performance run; no threshold or workload change.


## Follow-up result

R6b's preregistered scale/locality sweep (plan: [R6_RETE_TREAT_SWEEP_PLAN.md](R6_RETE_TREAT_SWEEP_PLAN.md)) independently passes prediction audit and finds six conditional small-workload H3 passes, with all large-workload cells failing the memory conjunction. The r6b result archive preserves raw inputs, outputs, timing, memory, and the first verifier bug. No broad conclusion follows.
