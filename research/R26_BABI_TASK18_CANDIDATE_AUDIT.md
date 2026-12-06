# R26 candidate audit: bAbI Task 18 size reasoning

Reviewed 2026-12-05. Status: **train-only candidate triage; official Task 18 test not opened; no H1/H2/H3 result.** This audit follows R25's candidate-specific H2 failure. The overall research goal remains active.

## Primary-source task fit

Weston et al. (2015), “Towards AI-Complete Question Answering: A Set of Prerequisite Toy Tasks,” arXiv [1502.05698](https://arxiv.org/abs/1502.05698), DOI [10.48550/arXiv.1502.05698](https://doi.org/10.48550/arXiv.1502.05698), §3 and the task table, describe Task 18 as **Size Reasoning**. Their example combines “The football fits in the suitcase,” “The suitcase fits in the cupboard,” and “The box is smaller than the football,” then asks whether the box fits in the suitcase. They state the task requires reasoning about relative size and was inspired by commonsense-size examples in the Winograd Schema Challenge. The authors present bAbI as synthetic prerequisite tasks, not a natural-language benchmark or a study of marker passing.

The original generator source gives a candidate operational account. The pinned `facebook/bAbI-tasks` revision is `ccd8fd6af76d35346109e7bb5f7de9138d055e01`; `lua/babi/tasks/Size.lua` builds a directed size ordering and sets `DEFAULT_CONFIG.steps=2`, with query annotations carrying support clauses. However, as recorded below, the released `en-10k` train member contains positives whose support is a two-edge path even when another direct relation is present in the story prefix. Its exact shortest-path selection therefore does not match this train member as naively assumed. The code and dataset may reflect different generator details or semantics. Do not claim that the released dataset is an exact trace of this code until that discrepancy is resolved.

## Rights and source provenance

Use Facebook, Inc., bAbI tasks v1.2, under the embedded CC BY 3.0 data license; attribute Facebook, cite Weston et al., identify changes and do not imply endorsement. The full archive provenance and source hashes are preserved in [`data/third_party/babi_v1.2/README.md`](../data/third_party/babi_v1.2/README.md). The official author's generator repository has a separate BSD-style software license and is cited as source material, not as the data license. Do not open Task 18 test until a runner, exact parser/graph semantics, independent oracle, and protocol are committed.

## Train-only profile

Only `tasks_1-20_v1-2/en-10k/qa18_size-reasoning_train.txt` was inspected. It is 1,058,260 bytes and contains 1,978 grouped worlds, 12,445 declarative facts and 10,000 yes/no questions. Answers are 4,972 yes and 5,028 no. Fact surfaces in this member are 6,224 “fits inside” and 6,221 “is bigger than” statements. Every annotated query cites two support lines. Each world has 5–20 facts; nearly all have five questions (1,944 worlds), with a small tail of 6–9. No test or validation member, official or generated, was read. These statistics establish only candidate structure; they are not an experiment.

The train text presents a compact relation-mapping challenge: “X fits inside Y” and “Y is bigger than X” encode the same size ordering in opposite surface directions. A deterministic parser can build a directed size-order graph. The support annotations provide a proof-support check but do not establish a unique execution trace. Canonical wording may make extraction trivial; do not present this task as natural-language generalization.

## Train-only semantic preflight outcome

The first parser attempt, preserved as `attempt_r1_full_world_two_hop.json`, incorrectly accumulated every fact in a world before scoring its queries and required a shortest path of exactly two edges. It scored 84.62% (1,538/10,000 errors). The independent verifier rejected its saved predictions. Diagnosis on a train-only example: a query appeared before a later direct relation, and the r1 parser leaked that future fact into its graph. The line-ordered input format makes the relevant graph the prefix available at each query.

A second train-only preflight is frozen in `audit_train_v2.py`: update the graph only as facts arrive, and score whether the directed relation is transitively reachable in the current prefix. It validates the annotated support orientation separately. The runner scores 10,000/10,000 train questions and validates 10,000/10,000 support orientations; the independently implemented incremental-closure replay matches every prediction and support flag. This is a data/mechanics ceiling check, not an architecture result. It does not resolve the repository generator's `steps=2` implementation discrepancy. R26 must therefore be described as a comparison on the released Task 18 size-order QA data, not a reproduction of the generator's exact shortest-path routine. The official test remains unopened.

## Candidate decision and next protocol requirements

**Proceed to an R26 preregistration, conditionally.** A useful narrow H3 study would compare (A) query-directed marker propagation and (B) transitive BFS/closure over the same parser-produced size-order prefixes, with (C) an adequately trained lightweight graph baseline such as an R-GCN on identical graph inputs. The primary task is size-order reachability as labeled in the released data, not exact shortest-path reproduction, arbitrary commonsense, numerical measurement, or the whole bAbI suite. Evaluate the untouched official Task 18 test once after a frozen train-only adequacy gate; report preflight and source-code mismatch explicitly. Keep H1 and H2 NOT_TESTED unless separately preregistered.

Before any test access, the protocol must:

1. Pin the official bAbI source archive, license, Task 18 train/test members and hashes; test hash may be computed without parsing content.
2. Specify how “fits inside” and “bigger than” map to directed size edges; stream facts by query time; build an independent oracle and support-orientation audit; resolve or explicitly bound the generator/data shortest-path mismatch before test access.
3. Require exact agreement of marker, BFS and oracle predictions; report support/proof behavior separately from yes/no correctness.
4. Freeze an adequacy gate for the learned graph baseline using train-only grouped out-of-fold splits; if inadequate, H3 is NOT_RUN, not a victory for the classical systems.
5. Measure complete cold and warmed paths with method-isolated RSS captured from `/proc/<pid>/status` or an equivalent fresh-process method. Do not reuse R25's invalid child `ru_maxrss` values. Include parsing, graph construction, model startup/fitting as applicable, inference, and output costs in separate declared paths.
6. Use fresh processes and matched host/backend/thread settings; save per-world outputs, exact commands, seeds, split hashes, confidence intervals and all deviations. Keep the Task 18 test closed until every item is frozen.

## Limitations and alternatives

- Task 18 is generated and templatic, its possible relations and query depth are constrained, and bAbI itself was designed as a prerequisite benchmark.
- Both classical systems may be implementing ordinary graph reachability; BFS may be simpler and faster. No advantage is presumed.
- An R-GCN may be weak on support chains or artificially slow in an eager framework; baseline adequacy and full path cost must be demonstrated.
- The two support lines may not be the unique proof, so exact trace-level mechanism equivalence needs a separate definition.
- A result would be narrow H3 evidence on a licensed generated QA task; it would not establish H1/H2, performance on unseen relation vocabularies, or why historical architectures failed.

## References

- Weston, Jason, et al. (2015). “Towards AI-Complete Question Answering: A Set of Prerequisite Toy Tasks.” arXiv:1502.05698, DOI 10.48550/arXiv.1502.05698. Task table and §3.
- Facebook AI Research. `bAbI-tasks`, `lua/babi/tasks/Size.lua`, commit `ccd8fd6af76d35346109e7bb5f7de9138d055e01`: [pinned source file](https://github.com/facebook/bAbI-tasks/blob/ccd8fd6af76d35346109e7bb5f7de9138d055e01/lua/babi/tasks/Size.lua). Generator detail, not license for dataset payload.
- Norvig, Peter (1989). “Marker Passing as a Weak Method for Text Inferencing.” DOI [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4). Primary source for the marker-passing mechanism; task fit is a project hypothesis only.

R26 H3 remains **NOT_RUN**. The story-disjoint train-only R-GCN adequacy gate passes all three seeds at 100.00%, and its independent audit passes. The test-only plan, runner, verifier and `/proc` measurement path are now frozen together in [`R26_BABI_TASK18_H3_CONFIRMATION_PLAN.md`](R26_BABI_TASK18_H3_CONFIRMATION_PLAN.md), with a pre-data synthetic mechanics fixture PASS archived [here](../results/babi_task18_h3_mechanics_20261205_r1/README.md). The official test remains unopened pending execution from the clean commit that contains these files. The R-GCN archive is [`babi_task18_rgcn_adequacy_20261205_r1`](../results/babi_task18_rgcn_adequacy_20261205_r1/README.md). Overall research objective remains **ACTIVE**.


## Confirmatory outcome (added after the frozen test run)

R26 H3 is **PASS_NARROW_SYNTHETIC_TASK**, not an overall program result. Marker, BFS and the adequate R-GCN all score 1,000/1,000 on the released test member. Marker meets preregistered noninferiority and resource criteria: R-GCN/marker complete-path speedup 236.18× (story-bootstrap 95% CI 228.44–243.08), at 28,672 KiB peak RSS and zero learned bytes versus R-GCN 214,616 KiB and 138,416 checkpoint bytes. The independent verifier passes. BFS is ~7% faster than marker. The [result report](../results/babi_task18_h3_20261205_r1/README.md) records full measurement conditions and boundaries. This does not test H1/H2 or establish historical causes; keep the overall research goal active. The test is closed to tuning.
