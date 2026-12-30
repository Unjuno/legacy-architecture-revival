# R94 ChainNet candidate screen and exposure containment

Date: 2026-12-07. Status: **EXCLUDED FROM FUTURE EXPERIMENTS AFTER UNPLANNED PAYLOAD EXPOSURE; DATA RIGHTS UNRESOLVED.** No ChainNet examples, annotations, features, or results are being adopted or copied into this project.

## H / T / D / C / U

- **H:** ChainNet might provide a real, human-annotated semantic graph task relevant to sense-chain and figurative-meaning inference, if its data can be lawfully reused and the task can be separated from the source labels used in evaluation.
- **T:** Review the primary paper and public repository metadata to establish graph target, annotation reliability, model baselines, split, and reuse terms. Do not download or inspect data payloads.
- **D:** The source paper reports 6,500 word-level annotations covering 22,178 nominal senses, with prototype/metaphor/metonymy labels and parent-sense links. The repository says the files are freely available, but the GitHub API reports `license: null` and the root listing contains no `LICENSE`. The paper connects the resource to Open English WordNet / Princeton WordNet 3.0. Data redistribution and downstream terms were not established. The intended metadata-only boundary was breached accidentally as documented below; candidate is quarantined and cannot be used in later experiments.
- **C:** The paper reports that full labels and links have material ambiguity: inter-annotator label κ is .54 overall, rising to .84 on agreed prototypes and .85 on agreed connections; undirected connection agreement is 75% overall / 91% on agreed prototypes. Annotations may support multiple internally consistent sense chains. The published baseline task takes sense inventories and embeddings rather than raw contextual text, so it is not an end-to-end FAUSTUS View Application or text-to-graph study.
- **U:** No independent data-rights determination, no payload-level audit, no candidate benchmark, and no H1/H2/H3 result. The paper source and GitHub README/metadata are not a grant of rights. No historical failure cause is inferred.

## Source and the unplanned exposure

Primary paper: Rowan Hall Maudslay, Simone Teufel, Francis Bond, and James Pustejovsky, “ChainNet: Structured Metaphor and Metonymy in WordNet,” LREC-COLING 2024, pp. 2984–2996; arXiv:2403.20308, https://arxiv.org/abs/2403.20308. Relevant source sections: §3 for rooted sense forests and relation labels; §4.5–4.6 and Tables 2–3 for annotation agreement; §5 and Table 4 for automatic polysemy-parsing baselines; Appendix C for the 80/10/10 word-level split. The authors report single-best MPD+MST scores of LOS 51, UUAS 52, ULAS 43 and biaffine scores of 50/57/43; top-n reaches 63/68/55 and 65/71/57, respectively. This is the paper's reported result, not a reproduction.

Repository metadata inspected: https://github.com/rowanhm/ChainNet, default branch `main`; GitHub API reported no recognized repository license, and root listing had no license file. The paper's data statement calls the data “freely available,” which does not specify a license. No dataset files were intentionally requested.

During the metadata check, an API request to `/repos/rowanhm/ChainNet/commits/main` unexpectedly returned a large commit diff. The response included a partial patch for `data/working_files/chainnet_working.json` (reported 241,349 added lines), with data-row content, alongside code changes. The response was truncated in the tool output. No repository clone, file download, or local data artifact was created. The exposed annotation content was not copied into project files or used to construct examples, features, labels, or decisions. Because content was seen, this candidate is marked exposed and quarantined; do not inspect or use its dataset payload in this research program. Continue source discovery with other candidates.

## Decision

`PARK_QUARANTINED_UNLICENSED_PAYLOAD_EXPOSURE`. ChainNet is not adopted as an experimental dataset. The source-paper analysis above is retained for auditability and is not evidence about this project's revived architecture. The exact task fit is limited to sense-graph prediction, not instance-level View Application, because there are no contextual target uses or violated constraint / repair decisions in the described schema. Overall goal remains ACTIVE; next candidate search must use metadata endpoints that do not return commit patches and should first establish a clear reuse license.
