# DeReLab candidate screen — 2026-12-26 (follow-up to the 2026-12-10 source audit)

**Disposition: `CONDITIONAL_METHOD_LEAD; EXPLORATORY PAPER/CODE DIFFERENCE REPRODUCED; NO MODEL EVALUATION`.** DeReLab has an explicit defeasible-update workload that is relevant to semantic inference, and the official code repository has an explicit CC BY 4.0 license. Its public result is a benchmark and model-behavior study, not evidence for an efficient light executor. A four-node data-free fixture reproduces a label difference between paper Algorithm 1 and the pinned resolver; it does not decide which semantics is correct. Its conditions were written in the worktree before calculation, but the first Git commit followed the result, so this is exploratory evidence rather than a publicly preregistered result. Full output is in [attempt001](../results/derelab_candidate_screen_20261226_attempt001/README.md).

## Primary sources

- Sadhu, Jayanta, Sayem Shahad, and Kenneth Marino. 2026. “DERELAB: Probing Defeasible Reasoning and Confirmation Bias in LLMs with a Generative Benchmark.” EMNLP 2026. [ACL Anthology](https://aclanthology.org/2026.emnlp-main.1625/); [arXiv:2608.30413](https://arxiv.org/abs/2608.30413), v1 dated 2026-08-31. Relevant parts: §§3.1–3.6 (pp. 3–5), §4.1 and Figure 2 (p. 6), Limitations (p. 10), Appendix A.1–A.5 (pp. 12–15), Algorithm 1 (printed p. 30), Appendix D (nonce-word generation, p. 17 onward).
- Official implementation: [Jayanta47/DeReLab](https://github.com/Jayanta47/DeReLab), pinned commit `21d8e471005354859a4ff0947123a3a1d412b69e` (snapshot checked 2026-12-10). Its `LICENSE` explicitly contains CC BY 4.0 terms and 2026 author copyright. This covers repository materials subject to the license's own notice that other rights may still limit particular uses.
- Pinned source hashes (GitHub blob SHA-1): `path_relation_module/pmpm_algo.py` `2484480355666a185e5057f9569606fa45922fb5`; `path_relation_module/graph_resolutor.py` `b4c01e77d8b41b9dd141b546afabdc4896bd6140`; `data_handler/kb_manager.py` `6209146e45ccfa4b4798e45b932c03393925b56a`; `README.md` `42f8347795dffdb0a1010fd0b14168a47cad985e`; `LICENSE` `2e92a2d83f713e619f8f7098a8c93bdf4a319aa1`.

## Primary-source citation and access follow-up (2026-12-26)

The first screen had an incorrect final DOI character for Horty et al. Crossref title search returns `10.1016/0004-3702(90)90057-7`, volume 42(2), pages 311–348; the citation above is corrected. OpenAlex resolves this DOI but reports `is_oa=false`, `oa_status=closed`, and no OA URL. It lists a CiteSeerX landing page; its PDF endpoint returned 404 and the landing page returned 429 during this check. Direct DOI access was blocked by the environment proxy (403), not by a publisher response. AlphaXiv returned no indexed candidate. Exa search returned HTTP 402 because no API credits were available; that search was not retried. Three metadata-only searches in the connected Google Drive index (exact title, author/year, and DOI) returned no matching document. These outcomes do not establish that no authorized copy exists. No full text was obtained or read, so the independent Horty semantics audit remains `NOT_RUN` and the paper/code difference stays unresolved. Access query/result details are preserved in [attempt002](../results/derelab_candidate_screen_20261226_attempt002/README.md) and [attempt003](../results/derelab_candidate_screen_20261226_attempt003/README.md).

## Task and computation

The paper generates multi-turn conversations from graph structures for default reasoning and linear/tree inheritance. Updates may confirm, defeat, reinstate, or leave the target unchanged. The default topology includes distractors and source-priority conflicts; tree inheritance tests whether evidence on sibling branches is kept out of scope. The paper reports 900 canonical conversations and 18,390 question turns, plus a 1,200-example reseeding set (20 seeds × two topologies × 30 conversations). These are paper-reported figures, not measurements by this project.

The pinned PMPM resolver converts edge types to signed links and answers a query on an acyclic graph. Its implementation trims to query-relevant nodes, topologically propagates states, gives direct subject links priority, resolves mixed support through specificity, and returns True/False/Unknown. The implementation's work is repeated per query/update; the repository gives no project-measured full-route complexity, latency, memory, or energy. The graph resolver sends all three task topologies through this same PMPM function.

## Historical fit and limitations

This is a useful dynamic nonmonotonic reasoning task, but it is not a reproduction of FAUSTUS and does not, by itself, test marker passing. The inputs to PMPM are already structured signed DAGs. Natural-language generation is template-based; using PMPM alone on those graphs omits text-to-graph acquisition. Conversely, the paper's large-model conversation evaluation relies on model inference, and the official README describes API/model adapters and credentials. Neither evaluation route is a full lightweight end-to-end architecture result.

The paper describes PMPM as adapted from Horty et al. (1990), but the cited source and current paper do not provide an independent formal-equivalence proof. The resolver requires a DAG. The code has five embedded examples, but they are not an independent semantic oracle. A paper-to-code condition differs at the no-valid-parent case: Algorithm 1 assigns Unknown, while the pinned source propagates False from a defeated predecessor over a positive link. This may be an intentional chain-blocking interpretation; the paper's prose on defeated inheritance may support it. A four-node fixture is documented in the protocol file. Although its conditions were written before the local run, the file's first Git commit followed the result, so the observation is exploratory, not publicly preregistered.

The explicit license is helpful for repository code, but the generator's local domain/property/name/entity resources and their source-specific rights/provenance require a separate audit before reuse. This screen read only the paper, repository README, license, and selected source files. No generated dataset, example conversation, lexicon, knowledge-base, CSV, model output, or result payload was opened or used.

## Fit to this research program

- **H1:** Conditional. A fresh text-to-graph representation could be compared while the fixed update/query executor is held constant, but first-party graph/text pairing and a trustworthy label oracle need to be specified independently.
- **H2:** Not established. Any transferred representation must serve without an external model or attention-based encoder at inference; graph compilation and all offline extraction costs need separate accounting.
- **H3:** Not established. PMPM can be compared with a simple lightweight baseline on dynamic update workloads only after semantic parity, the exact input boundary, and full route cost are frozen. Existing project graph-inference comparisons mean a static graph-only win would not be novel evidence by itself.
- **Historical cause:** Not tested. This benchmark's release history cannot show why older semantic networks underperformed.

## Bounded source/code check

The four-node graph documented in a pre-run worktree protocol produced `False` from the pinned PMPM source and `Unknown` from a literal Algorithm 1 interpretation. The protocol was first committed after execution, so the observation is exploratory. The runner checked the fetched source's SHA-256 and used a tiny in-memory graph/topological-sort interface in place of NetworkX. This isolates the branch difference without opening a dataset, but it is a one-fixture implementation audit, not a correctness proof. The surrounding prose on defeated chains could justify the code behavior. Before any task generation, a separate oracle must be grounded in the primary formal semantics and tested on source-derived cases.

## Next bounded check

The independent Horty et al. (1990) semantics audit is `NOT_RUN` because no full text was obtained from the checked routes. If an authorized full text becomes available, first commit a new protocol for a small family of direct, blocked, and competing paths, then compare an independently grounded oracle with both the paper pseudocode and pinned PMPM. Do not use generated examples or modify upstream code. If the formal source does not settle the case, keep the candidate `UNCERTAIN_SEMANTICS` and do not use PMPM labels as research gold. Continue other eligible research lanes in parallel.

## References

- Horty, John F., Richmond H. Thomason, and David S. Touretzky. 1990. “A skeptical theory of inheritance in nonmonotonic semantic networks.” *Artificial Intelligence* 42(2): 311–348. DOI: [10.1016/0004-3702(90)90057-7](https://doi.org/10.1016/0004-3702(90)90057-7). DeReLab cites this as its source for skeptical inheritance and PMPM adaptation; no claim is made here that the source has been fully audited.
- Reiter, Raymond. 1980. “A logic for default reasoning.” *Artificial Intelligence* 13(1–2): 81–132. DOI: [10.1016/0004-3702(80)90014-4](https://doi.org/10.1016/0004-3702(80)90014-4). Cited by the DeReLab paper for default reasoning; this candidate screen does not equate its graph resolver to Reiter extensions.
