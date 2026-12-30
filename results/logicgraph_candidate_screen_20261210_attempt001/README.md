# LogicGraph multi-path candidate screen — attempt 001

**Decision: `CONDITIONAL_METHOD_LEAD; NO PUBLIC DATA/CODE RELEASE VERIFIED`.** The paper describes a potentially distinct minimal-support enumeration workload. Its linked GitHub repository returned 404 from the repository API and “Repository not found” from `git ls-remote` on 2026-12-10. No repository files, dataset payloads, generated examples, code, or model outputs were accessed. This is a source-availability observation, not proof that no private or alternate release exists.

## Findings

- The paper defines the output as all inclusion-minimal premise sets entailing a goal. This is not merely a reachability decision or one valid derivation.
- The authors report a 900-item benchmark, 2–19 minimal paths per query, mean depth 6.01, and intermediate-node reuse. These are paper claims only; no corpus statistics were reproduced.
- The construction combines symbolic DAG generation, LLM surface realization, and Prover9 filtering. The reported reference-free evaluator also uses an LLM autoformalizer before Prover9 verification. A full-path comparison must account for both model-based translation and output-sensitive enumeration/verification costs.
- The paper promises a permissive release license but does not name its exact terms. No present data or code license was confirmed.
- The task could probe multi-path enumeration beyond R21's path-shape comparisons and R63's single reachability target, but it does not itself test language acquisition or establish a lightweight deployment result.

## Reproduction and scope

Primary source: Wu et al., EMNLP 2026, pp. 15931–15959, [ACL Anthology](https://aclanthology.org/2026.emnlp-main.693/). The repository URL cited by the paper is `https://github.com/kkkkarry/LogicGraph`; public API and Git transport checks both failed with not-found responses. The exact observed statuses are preserved in [`release_status.json`](release_status.json). No data payload was requested. Paper-reported figures are not local measurements.

Overall objective remains **ACTIVE / NOT COMPLETE**. See [the candidate screen](../../research/LOGICGRAPH_MULTI_PATH_CANDIDATE_SCREEN_20261210.md).
