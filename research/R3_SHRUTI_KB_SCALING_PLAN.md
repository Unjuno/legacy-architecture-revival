# SHRUTI-inspired KB-size scaling diagnostic

Status: preregistered before implementation (2026-12-04). This tests a narrow algorithmic consequence of the 1993/1994 SHRUTI complexity claim on a modern single CPU. It is not a CM-5 replication, a full SHRUTI semantics test, or a final H3 comparison.

## Historical basis

Shastri (1993), *A Computational Model of Tractable Reasoning Taking Inspiration from Cognition*, IJCAI, §3.1 p.204, derives an inference bound for balanced rules with threaded proofs under simultaneous parallel propagation. Mani & Shastri (1994), MS-CIS-94-10 / ICSI TR-94-031, §§4–5 and Appendix B, describe an SPMD implementation and random structured KBs up to about 330k items. The source audit is [R3_SHRUTI_PRIMARY_SOURCE_AUDIT.md](R3_SHRUTI_PRIMARY_SOURCE_AUDIT.md). This diagnostic asks only whether a source-inspired sparse indexed query path can keep active query work stable as irrelevant KB material grows, compared with an intentionally unindexed scan path on the same modern host. Parallelism and hardware advantage are excluded.

## H/T/D/C/U

- **H:** For registered target proofs of fixed depth and fixed relevant subgraph, a query-directed indexed backward engine keeps per-query candidate examinations approximately invariant as unrelated rules/facts are appended; a naive rule scan grows with total KB size, while both return exact same answers.
- **T:** Project-authored positive unary/binary single-premise Horn theories. Freeze base target chain and distractor construction; vary distractor rule/fact count geometrically from 0 to 131,072 while holding target proof depth and relevant rules fixed. Use 3 generator seeds, 2,048 exhaustive/randomized ground queries with query classes and fixed denominators, 5 timed repetitions after warm-up, matched indexes built once per KB; separately measure generation, indexing/preprocessing, first query, steady-state query, all-query batch, peak RSS and serialized index bytes. Compare (1) indexed backward query-directed search, (2) unindexed backward full-rule scan, (3) bottom-up semi-naive closure on the same theories. The independent full closure is the answer oracle. Measure whole route from saved input KB/query through preprocessing, execution and boolean output; retain every output. Use the same Python interpreter/process and pinned CPU affinity if available; disclose no parallel backend. No external datasets or APIs.
- **D:** Exact answer parity across all query classes is required. The scaling diagnostic PASS condition is indexed backward median candidate examinations grow ≤1.25× from smallest to largest KB while unindexed scan grows ≥10×; otherwise FAIL. Runtime ratios are secondary and must have paired bootstrap intervals over matched queries/repetitions; no architecture-speed gate and no inference from operation counts alone. Any threshold change must be committed before outputs are inspected.
- **C:** A hash-indexed backward engine versus a naive scan isolates indexing and query direction; it does not establish benefit of SHRUTI’s synchrony, bank/switch, or SPMD mapping. Bottom-up closure serves as the conventional symbolic reference, not a tuned Datalog compiler. Project-generated distractors may not reflect the historical KB generator; irrelevant rules deliberately test the conditional KB-independence claim.
- **U:** No active multi-instantiation circuit, multi-antecedent matching, type hierarchy, language, learned representation, distributed execution, energy measurement, or original hardware. CPU algorithm results do not test H1/H2, and H3 remains untested. The source’s theoretical assumptions (balanced/threaded proof, simultaneous propagation) are not automatically satisfied by every generated query; label query class and verify conditions explicitly.

## Pre-run semantic freeze

Supported rules are positive single-antecedent unary/binary Horn implications with safe variables and a bounded proof depth; no negation, conjunction, function symbols or variable-generating rules. Use a planted chain target whose shortest proof depth is exactly 4. Distractors use predicate names and entity IDs disjoint from the target vocabulary so they are guaranteed irrelevant; their count is the independent variable. Also include a second query stratum with target-adjacent distractors sharing predicates/entities but no path to the target, to distinguish trivial namespace isolation from actual indexing. For this stratum, report separate operation counts and do not combine with the primary diagnostic gate. Queries are fixed before timing and stratified by answerability/depth; no train/test claim. Exact IDs and generator seeds are recorded in the output manifest. The verifier independently regenerates KBs, oracle answers, query strata and count summaries from the protocol.

## Reproduction and interpretation limits

Freeze runner and verifier, then run only on a clean commit with a new output directory. Save source commit, environment, CPU model/affinity, OS, Python, backend, repetitions, warm-up, inputs, all per-query predictions/timings/counts, aggregate paired intervals, memory, checksums, and raw failure logs. This can reveal whether indexing removes KB-size dependence in a narrow algorithmic subset; it cannot demonstrate historical SHRUTI performance, current architectural advantage over an optimized Datalog engine, or historical causes.

## Workload and denominator amendment before implementation (2026-12-04)

The initial “2,048 exhaustive/randomized queries” was underspecified. Replace it with 40 fixed ground queries per theory: for each of five target-chain predicates `t0`–`t4`, query each of eight entities `{e0,…,e7}`. The planted proof is `t0(e0)` fact and four rules `t0(x)→t1(x)→…→t4(x)`; only e0 has the source fact, so five answers are positive and 35 negative. Three seeds vary distractor entity IDs and ordering; target semantics stay fixed.

Scale total distractor objects `N ∈ {0, 1,024, 8,192, 32,768, 131,072}`. Half are unique irrelevant fact/rule pairs in disjoint predicate and entity namespaces; the other half are target-adjacent pairs sharing `t0/t1` predicates but using distinct ground distractor entities, so they cannot prove any queried e0–e7 target. For N=0 use no distractors. Record both strata separately; only the disjoint-namespace stratum enters the registered ≤1.25× candidate-examination gate. The target-adjacent stratum is a stress diagnostic of predicate-index fanout and must not be combined with the primary gate. All query rows are deterministic, exhaustive over the stated set, and reused across methods and repetitions. A predicted answer must be backed by the bounded proof oracle, not by target labels alone.

The 1.25× indexed candidate gate compares the sum of examinations across the same 40 query rows between N=0 and N=131,072 within each seed, then reports all three seed ratios; all three must pass. The naive-scan ≥10× condition is evaluated on the same denominator. Runtime bootstrap resamples query IDs within seed and pairs method/repetition; because the theories are synthetic and fixed, intervals are descriptive over query timing variation, not population generalization.

## Bottom-up comparator audit amendment (2026-12-04)

Pre-run endpoint diagnostics exposed that an antecedent-predicate-only index makes the full-closure comparator rescan every ground-constant adjacent distractor rule for each fact with that predicate. This is not an adequate semi-naive comparator. Before any formal run, refine the closure worklist index by both antecedent predicate and argument pattern: keep variable rules under `(predicate, wildcard)` and ground-constant rules under `(predicate, exact_constant)`, retrieving only those two buckets for each newly active atom. Count exact candidate-rule examinations. Freeze the revised comparator before the formal run; discard no formal output because none has been generated. Keep the scan-backward arm intentionally unindexed but clearly label it as a diagnostic lower-quality baseline.

## Stratum-construction and uncertainty amendment before formal run (2026-12-04)

Each `N` level is tested in two separate KB variants, one `disjoint` and one `adjacent`, each with exactly N added objects (N/2 fact/rule pairs); the two variants are never combined. The same 40 queries and target chain are used in each. Add a frozen standard-library analysis script before running to compute, within each seed/stratum/N, paired bootstrap 95% percentile intervals for median latency ratios (indexed/scan, indexed/bottom-up, scan/bottom-up): first take each query's median over five timed repetitions, then resample 40 query IDs with replacement 2,000 times using deterministic seed derived from `(seed,stratum,N,comparison)`, compute the ratio of method medians per resample, and report the 2.5th/97.5th percentiles. These intervals describe only query timing variation in the fixed synthetic workload. Do not interpret them as population-level uncertainty.

## Frozen runner binding before execution (2026-12-04)

The scaling runner source is frozen at `a01e3abf78f62366881fc80cfab6dc337661fae1`; the independent verifier and bootstrap analyzer are frozen in the current preregistration commits before outputs. Formal run directory: `results/shruti_kb_scaling_20261204_r1/`. Execute the runner from a clean detached checkout at the exact source commit; afterward return to the research branch, run the independent verifier, then run the bootstrap analyzer only if predictions and checksums verify. Any runtime stop or incomplete archive is recorded, never overwritten.

## r1 archive completeness correction before rerun (2026-12-04)

The first formal run completed and its independent verifier recomputed all answers and counts, but the saved per-query rows contain only the expected label, not an explicit observed prediction; the runner asserted equality during execution but did not preserve the value. The run also does not record serialized index bytes. Therefore r1 is **UNCERTAIN / INCOMPLETE_ARCHIVE** against the registered archival contract despite the verified operation-count gate. Preserve r1 unchanged. Amend the runner to save both `expected` and `prediction`, calculate serialized bytes for the built rule/fact indexes (using a documented deterministic serializer in the pinned environment), and record their byte counts. In addition, either stream theory/timing records per KB or clearly report that peak RSS is whole-suite retained-memory, not per-KB. A corrected rerun uses `results/shruti_kb_scaling_20261204_r2/`; only independent revalidation can yield an overall diagnostic PASS.

## r2 output-completeness amendment (2026-12-04)

The corrected runner will explicitly save the observed boolean `prediction` per query/method/repetition, in addition to `expected`. It will record theory generation time and serialized query-index size as `len(pickle.dumps({'rules_by_consequent': dict(index), 'factset': sorted(factset)}, protocol=5))`; Python version is pinned and recorded. Add `generation_seconds` and `serialized_index_bytes_protocol5` to each seed/stratum/N summary. Whole-suite peak RSS remains explicitly suite-level because the runner retains all theories and rows; do not interpret it as per-KB memory. Keep all other frozen conditions/gates unchanged. R2 uses a new run directory and remains UNCERTAIN until verification.

## r2 frozen source binding before execution (2026-12-04)

Corrected runner source is frozen at `1124943bf3d7aa8185f50f6c40f257847d71d7f5`; corrected output directory is `results/shruti_kb_scaling_20261204_r2/`. The prediction field, index serialization size and generation cost are now included. Independent verifier and bootstrap analyzer accept an explicit `--run` path. Run only from a clean detached checkout at the exact source commit, then return to the research branch and verify before interpreting timing.

## r2 end-to-end input-cost correction (2026-12-04)

r2 meets the operation-count gate and saves explicit predictions/index sizes, but it constructs theories in memory and never reads the saved KB JSON in the timed execution route. Thus it omits input serialization/read/parse costs required by the original protocol. Classify r2 as **PASS for operation-count gate; INCOMPLETE for end-to-end cost boundary**, and preserve it unchanged. For r3, generate all 30 theories and write the source JSON file first; then read that exact file, parse it, and execute each KB from the parsed objects. Measure/write and read/parse durations separately, include them in source-to-answer route totals, and retain per-query prediction, per-index serialized size, closure/index-build costs, and whole-suite RSS with its retention caveat. Use a new archive `results/shruti_kb_scaling_20261204_r3/`. Do not add a new performance gate post hoc; report the existing operation gate independently from measured end-to-end costs.


## r3 implementation binding after pre-run corrections

The r3 implementation now writes and reloads the exact `theories.json` input before inference, records generation/write/read-parse, factset build, rule index build, closure, per-query latency, query batch sums and derived source-to-answer route totals by method. The independent verifier checks route arithmetic and explicit predictions. Freeze this version and the verifier before running.

## r3 source binding before execution (2026-12-04)

Frozen runner commit: `e389342ad2537dbd82360151c339d339b98fa019`. Independent verifier and bootstrap analyzer are committed before outputs. Output path: `results/shruti_kb_scaling_20261204_r3/`. Run from the exact clean detached source commit; then switch back to the research branch and independently verify before analyzing. No result rows have been inspected for r3.


## Serialized-size verifier correction (2026-12-04)

The first r3 audit reported 30 serialized-size mismatches because the verifier reconstructed an equal KB in new Python objects. Protocol-5 pickle memoizes shared string references, so byte size can differ despite structural equality. The runner measures the index built from the parsed archived `theories.json`; the verifier must independently build the index from that same archived object graph for the byte-size subcheck, while separately regenerating and equality-checking the theory contents. This is a verifier-input correction, not a data or runner change. Re-run the independent audit; preserve the original output and first audit failure log if any.
