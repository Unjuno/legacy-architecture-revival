# R92 CTF Write-ups Flow Graph candidate audit

Date: 2026-12-07. Status: **PRIMARY-PAPER AND REPOSITORY-METADATA AUDIT ONLY; PAYLOAD NOT ACCESSED; CANDIDATE PARKED PENDING SOURCE-TEXT RIGHTS.**

## Source and task fit

Pal et al. (2021), “Constructing Flow Graphs from Procedural Cybersecurity Texts,” Findings of ACL-IJCNLP 2021, pp. 3945–3957, DOI [10.18653/v1/2021.findings-acl.345](https://doi.org/10.18653/v1/2021.findings-acl.345), arXiv:2105.14357v1. The authors report 3,154 final English cybersecurity write-ups from 3,617 collected CTF write-ups. Each sentence receives a type label (Action, Information, Both, Code, None) and flow-graph edge annotations between sentences. The graph target is sentence-level directed flow, not typed entity relations. The paper says annotations were made by volunteer students and teaching assistants; it describes random selection for verification but does not report a general inter-annotator agreement score for CTFW. Their model combines BERT/RoBERTa sentence representations with GCN/GAT and compares against next-sentence-pair BERT. The authors describe graph structure as useful for tracing actions and information, state tracking and procedural QA, making the task potentially relevant to lightweight graph execution after structure acquisition.

## Rights and release boundary

The paper explicitly notes that CTF write-ups are copyrighted by their individual authors and that contacting every author was impractical. It says the source sites permit academic research use, and therefore the authors share URLs for the write-ups rather than text copies; they also state they do not provide the scraper because it would create unauthorized local copies. These statements are evidence of the authors' stated research-use rationale, not a blanket redistribution grant for the source text.

The author repository `kuntalkumarpal/FlowGraph` at pinned commit `912ccbff6d6f8cbabf967373aa7ccdb6d0e10ce4` declares MIT for the repository. The pinned tree contains `data/ctf.tar` and `data/ctf_used_writeup_ids.jsonl`, and its data README says the tar contains “CTF data (full).” The repository-level MIT marker does not establish that copyrighted write-up text inside the archive is relicensed by the authors. This audit inspected file names, sizes, commit metadata and README text only; it did not fetch/open `ctf.tar`, the ID mapping, or any write-up URL.

The Cooking (COR) component is sourced from the English Recipe Flow Graph Corpus, whose Figshare listing reports CC BY-NC 4.0; its underlying Allrecipes text provenance and the project's unresolved policy for NC-derived outputs would need separate review. The maintenance manual (MAM) component likewise requires source-specific text rights and annotation provenance. Neither component is cleared by CTFW's paper-level statement.

## H / T / D / C / U

- **H (candidate):** Modern sentence representations might improve natural procedural text-to-flow-graph acquisition, after which a fixed lightweight graph mechanism could support path and state queries.
- **T (completed):** Read the primary paper and metadata-only pinned GitHub tree, repository license field, README, data README and license endpoint. No dataset archive or text URL was accessed. Details are in the [audit archive](../results/ctfw_candidate_audit_20261207_r1/README.md).
- **D:** `PARKED_PENDING_SOURCE_TEXT_RIGHTS_AND_GRAPH_SEMANTIC_REVIEW`. No corpus extraction or model fitting until source terms establish a permitted research-use workflow and the exact redistributed annotation/text boundary is resolved.
- **C:** The graph is binary sentence-to-sentence flow, not a typed knowledge graph; target policies vary by domain. Positive edges are sparse (paper reports 0.07 density in CTFW), and disconnected/alternative paths may not encode sound logical entailment. A graph path is not automatically a valid answer derivation. The paper's GNN uses a pretrained LM and graph message passing, so its results are not evidence for a lightweight inference-time architecture.
- **U:** No text, annotation archive content, URLs, split identities, predictions, local model, costs or quality estimate were inspected. No H1/H2/H3 or historical-cause claim exists.

## Decision

CTFW is a closer procedural-graph task than a fixed synthetic grammar and is worth reconsidering if its non-redistributable text can be used under clearly documented research conditions while outputs remain within their rights. The current repo license is insufficient evidence to redistribute the source text. The candidate remains parked; this is not a general legal conclusion and not evidence against procedural graph reasoning. Before any future data access, audit the source-site terms and whether the approved workflow can be reproduced without archiving raw text. If it can, freeze a parser/encoder comparison plus independent path semantics and a complete new-document split before retrieval.

## Sources

- Pal et al. (2021), [ACL Anthology paper and DOI](https://aclanthology.org/2021.findings-acl.345/), [arXiv:2105.14357v1](https://arxiv.org/abs/2105.14357).
- Author repository [kuntalkumarpal/FlowGraph](https://github.com/kuntalkumarpal/FlowGraph/tree/912ccbff6d6f8cbabf967373aa7ccdb6d0e10ce4) at pinned commit.
- Metadata result and exact observed boundaries: [R92 archive](../results/ctfw_candidate_audit_20261207_r1/README.md).
