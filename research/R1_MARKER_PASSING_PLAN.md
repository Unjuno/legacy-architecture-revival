# R1 — Marker Passing with Learned Knowledge Structures

Status: **planned; NOT_RUN**. This is a protocol draft, not a result or historical causal claim.

## Motivation and historical evidence boundary

Marker passing is a family of graph-based text inference methods in which markers propagate through a semantic network and co-occurring marker activations support candidate inferences. Norvig (1989), *Marker Passing as a Weak Method for Text Inferencing*, DOI: [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4), is a primary starting point. The paper's claims, task setup, graph assumptions, and reported limitations must be checked against the full text before describing specific historical failure causes. This plan does not claim that poor knowledge acquisition was the cause of historical underperformance.

## Task and scope

Test compositional relation retrieval over a bounded knowledge graph. Start with a synthetic controlled corpus to test mechanics and leakage controls; treat it as a pilot only. A later confirmatory study must use an independently sourced real corpus with redistribution rights and a split fixed before graph construction. Questions, answers, and paraphrases from evaluation sets must not be used to construct the graph.

A faithful Marker Passing implementation must be based on the original paper's operational details after source review. A plain breadth-first search is only a baseline and must not be labeled a reproduction of FAUSTUS or Marker Passing.

## Independent hypotheses

- **H1:** Holding the propagation algorithm and its parameters fixed, an improved graph representation increases multi-hop answer accuracy over a manually specified graph representation.
- **H2:** A compiled graph and compact query encoder can approach an attention teacher within 1 percentage point while reducing end-to-end batch-1 latency by at least 2x, with persistent storage and peak RSS no greater than the teacher. Runtime may not call the teacher or use a large feature extractor.
- **H3:** Marker Passing exceeds a tuned lightweight non-attention model on at least one preregistered structural-reasoning slice at comparable training/tuning budget, while reporting all resource costs.

A positive H1 does not establish H2 or H3. Historical failure causation is outside what a modern benchmark alone can establish.

## Minimum test (T)

1. **Source review:** inspect Norvig (1989), record page/section and exact algorithm details, intended tasks, reported limitations, and competing explanations. Add further primary sources only after checking bibliographic details.
2. **Data:** build a small synthetic entity-relation graph with controlled path length, branching, ambiguity, negation, and distractors. Generate train/validation/test entities and relation templates with disjoint identifiers/templates where feasible. Freeze generation seeds and hashes before training. Keep a separate real-data confirmation as future work.
3. **Systems:**
   - A: hand-authored symbolic graph + fixed classical propagation.
   - B: graph edges extracted offline by a modern teacher + same propagation.
   - C: teacher-extracted graph compiled/pruned into a deployable structure + same propagation.
   - D: attention teacher answering from the permitted training context.
   - E: directly trained compact query encoder + same propagation.
   - F/G: supervised and distilled small MLP or other non-attention baseline, with comparable examples and tuning budget.
   - O: gold graph and gold query decomposition with the same propagation, diagnostic only.
   Include direct retrieval/QA baselines and a simple BFS baseline, clearly labeled.
4. **Seeds:** at least three independent generation/training seeds for screening. Define confirmatory seed count from pilot variance before opening the holdout. Use paired example-level intervals and separately report seed variation.
5. **Metrics:** exact answer accuracy by path length and phenomenon; edge precision/recall for extracted graphs; latency for query encoding, lookup, propagation, and decoding; throughput; graph/index/model bytes; isolated-process peak RSS; operation counts and scaling by nodes, edges, branching, and path length. Energy only if directly measured.
6. **Cost accounting:** report offline teacher calls/compute and compilation time separately. Report full online path, including query encoding and answer formatting. Match hardware, software, thread counts, batch size, precision, and backend for timing comparisons where practical.

## Decision rule (D)

- **H1 PASS:** B or C improves accuracy over A with a paired 95% confidence interval excluding zero on the preregistered primary metric; otherwise FAIL if the interval excludes the minimum meaningful improvement, or UNCERTAIN if inconclusive.
- **H2 PASS:** all preregistered noninferiority (teacher minus system <= 1 percentage point), >=2x end-to-end batch-1 speedup, storage and peak RSS constraints pass with uncertainty bounds. If a required resource cannot be measured, H2 is UNCERTAIN, not PASS.
- **H3 PASS:** the classical system beats the tuned F/G baseline on the preregistered structural slice with the interval excluding zero and demonstrates the predeclared resource advantage. Otherwise FAIL or UNCERTAIN by interval.
- Any result without a frozen holdout, complete-path cost, or disclosed backend/hardware is exploratory only.

## Competing explanations (C)

Teacher-extracted graphs may encode answer leakage, have greater information or tuning budget, or benefit from synthetic-generation artifacts. Apparent speed may arise from different runtimes, graph size, cached retrieval, or excluding the query encoder. Weak MLP baselines, path-length imbalance, and generator-template overlap may favor propagation. A failure may reflect extraction errors, query parsing, or graph growth rather than propagation itself; report O and intermediate edge/query diagnostics to localize these factors.

## Uncertainty and limits (U)

Report confidence intervals over paired questions and variation across seeds. Synthetic generator results do not establish real-world semantic reasoning. A finite relation graph does not establish open-domain language capability. Historical causal explanations require direct historical evidence and cannot be inferred from contemporary performance comparisons.

## Reproduction record

Planned commands and environment will be added with implementation. Record repository commit, dependency lock, generator/config hashes, all seeds, raw predictions, and run manifest. Current environment check: Python 3.12.14; NumPy, scikit-learn, and threadpoolctl importable; PyTorch unavailable. No experiment was run for this plan.
