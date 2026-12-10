# LogicGraph multi-path reasoning candidate screen (2026-12-10)

Status: **CONDITIONAL METHOD LEAD; `NO PUBLIC DATA/CODE RELEASE VERIFIED`; NO PAYLOAD ACCESSED.** This source-only audit evaluates a potentially distinct multi-path proof-enumeration workload for marker-passing research. It is not an experiment and makes no architecture claim. The overall program remains ACTIVE / NOT COMPLETE.

## H / T / D / C / U

- **H (candidate):** A path-propagation architecture may have a distinct H3 opportunity on enumerating all minimal support sets in branch-rich, shared-subproof logic DAGs. This is materially different from returning one reachable inference or comparing path recognition on the R21 graph grid.
- **T (screen):** Read the ACL 2026 primary paper, inspect only the metadata/status of its linked author repository, and compare the published task with the project's completed R21/R63/R96/R101 work. Do not request or inspect a dataset, generated example, model output, or code archive.
- **D (decision):** `CONDITIONAL_METHOD_LEAD; NOT_READY_FOR_DATA_OR_EXPERIMENT`. The paper describes a relevant multi-path task and says artifacts will be released under a permissive license, but the cited public GitHub repository returned 404 for both the GitHub API and `git ls-remote` at the time checked. No current version-bound data, code, or terms could be verified. Reconsider only after an author-controlled release is publicly accessible with exact commit/revision, data and code licenses, and generator/evaluator artifacts; then audit its source-derived semantics and independent exhaustive oracle before any payload or experiment.
- **C (why retain it):** LogicGraph's target is all inclusion-minimal premise support sets for a goal. The paper reports 2–19 valid derivations per item, mean proof depth 6.01, inference-node reuse, and logical distractions. This may stress complete path enumeration and shared work in a way the project's one-path/path-shape comparisons do not.
- **U (limits):** No release or license was authenticated; no data or code was accessed; all size, coverage, and evaluator-reliability statements are paper-reported. The benchmark is synthetic, its surface forms are LLM-generated, and the full language-to-proof path includes a model-based formalizer. Structured-in H3 results would not establish H1 or H2, and no result would establish a historical cause.

## Primary-source findings

Wu et al., “LogicGraph: Benchmarking Multi-Path Logical Reasoning via Neuro-Symbolic Generation and Verification,” *Proceedings of EMNLP 2026*, pp. 15931–15959, [ACL Anthology paper](https://aclanthology.org/2026.emnlp-main.693/). The paper is the primary source for the statements below.

- §3 defines an answer as every inclusion-minimal premise subset that entails the goal, not merely one proof trace. Therefore output cardinality and the total number of reported supports are part of the task's intrinsic work.
- §§4.1–4.4 describe a goal-driven symbolic DAG generator, seven argument forms, reuse of intermediate nodes, LLM-based semantic instantiation, and Prover9-based filtering. The paper reports 900 items stratified into three 300-item tiers with 2–19 proof paths per query, average proof depth 6.01, and a reported reuse ratio of 1.0–1.9. These are author-reported corpus characteristics; no row-level check was made.
- §5.1's evaluation pipeline uses an LLM to translate model-produced natural-language steps into Prover9 syntax, then uses Prover9 to test stepwise and global validity. Reported agreement with human judgments is 98.80% for step accuracy and 95.22% for proof accuracy for the DeepSeek-backed evaluator; this is an author-reported meta-evaluation, not independently reproduced.
- §5.2 emphasizes solution recall, family recall, precision, and shortest-path metrics. For a future architecture comparison, a verifier that checks only “one path exists” would not measure full solution-space coverage. The task's output-sensitive lower bound and verifier cost must be included.
- Limitations state that the benchmark remains synthetic and uses discrete logic, while real reasoning includes ambiguity and probabilistic inference. The paper also notes that symbolic verification is computationally intensive. Its ethical statement says the artifacts will be released under a permissive open-source license; it does not identify the exact license in the reviewed paper.
- The paper's natural-language route uses model-generated surface realization. A future full-path test must charge language-to-structure extraction, path enumeration, verification, and answer rendering. The paper's LLM solver evaluations are not lightweight-runtime evidence.

## Release and candidate fit

The paper points to [`kkkkarry/LogicGraph`](https://github.com/kkkkarry/LogicGraph). On 2026-12-10, the public GitHub repository API returned HTTP 404 and `git ls-remote` returned “Repository not found.” This establishes only that the cited public route was not accessible at this check; it does not prove that a private, unpublished, or alternate release does not exist. No data, code, or repository tree was retrieved. The promised future license is not treated as current data permission.

| Research question | Candidate fit / boundary |
|---|---|
| H1, representation with fixed executor | Potentially tests language-to-proof construction, but the paper's LLM autoformalizer is part of its evaluator, not an independently calibrated extraction baseline. A complete task split and license must exist before design. |
| H2, transferred representation to lightweight runtime | Not tested by the paper. A learned formalizer in the serving path cannot be omitted or described as offline transfer. |
| H3, classical versus lightweight model | Possible structured-in path-enumeration study if the candidate release supplies an independent finite oracle and the work is output-size stratified. Compare marker passing with Prover9 and a competent explicit minimal-support enumerator; include the complete output and verification cost. |
| Relation to prior work | R21b/c/d compared single-path/path-pattern execution on synthetic graphs; R63 evaluated two-step reachability; R96 parked simple propositional proof structures as overlapping R63. LogicGraph's exhaustive support enumeration and shared DAGs may be distinct, but this must be verified against its release before it displaces FAUSTUS/NatLog. |
| Historical FAUSTUS claim | None. A structured-in benchmark would be contemporary conditional evidence about a specific enumeration workload, not a reconstruction of KODIAK or evidence of historical failure causes. |

## Re-entry conditions

1. Verify the author-controlled data/code release, exact revision, repository tree, and explicit licenses; distinguish model-generated text permission from the paper's publication license.
2. Audit the generator and minimal-support definition, especially completeness, duplicate support canonicalization, cycles/reuse, and consistency checks, before reading any rows.
3. Design a project-specific H3 comparison only if the task is distinct from R21/R63/R96/R101 and the minimal-support oracle can be independently implemented from the paper/source.
4. Keep H1 and H2 separate. For end-to-end claims, charge natural-language extraction and output verification; for structured-input H3, state clearly that language acquisition is outside the measured path.

Until those conditions are met, keep LogicGraph as a literature/method lead and continue the gated FAUSTUS/Natural Logic path plus independent source-only discovery. No benchmark, efficiency, or historical-cause result follows from this screen.
