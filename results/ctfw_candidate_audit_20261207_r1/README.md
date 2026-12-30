# R92 CTFW flow-graph candidate audit r1

Date: 2026-12-07. **Paper and repository-metadata audit only; no dataset archive or source text accessed. Candidate parked pending source-text rights.**

## Candidate

Pal et al. (2021), “Constructing Flow Graphs from Procedural Cybersecurity Texts,” Findings of ACL-IJCNLP 2021, DOI `10.18653/v1/2021.findings-acl.345`, arXiv:2105.14357v1. The paper reports 3,154 final CTF write-ups annotated at sentence level with five sentence types and directed information/action flow edges. It says the write-ups were collected from GitHub and CTFTime, annotations were provided by students/TAs, and selected write-ups were randomly checked. It does not report a general CTFW inter-annotator agreement statistic. The graph target may support procedural path queries, but a graph path is not automatically a sound entailment proof.

## Rights finding

The paper says write-ups remain copyrighted by their authors; the authors share source URLs instead of text copies and omit the scraper to avoid unauthorized local copies. The paper states the source sites permit academic research, but this does not by itself provide a redistribution grant for source text.

The pinned GitHub repository `kuntalkumarpal/FlowGraph` commit `912ccbff6d6f8cbabf967373aa7ccdb6d0e10ce4` reports MIT as its repo license. Its tree includes `data/ctf.tar` (8,642,560 bytes) and the data README describes it as full CTF data. A repo-level MIT marker does not establish the authors can relicense all third-party write-up text inside that tar. No archive bytes were requested or opened. The Cooking and Maintenance Manual corpora have separate source/rights questions and are not cleared by the CTFW paper.

## Decision

`PARKED_PENDING_SOURCE_TEXT_RIGHTS_AND_GRAPH_SEMANTIC_REVIEW`. No data or examples were accessed, and no runner/model/result was created. H1, H2 and H3 remain `NOT_RUN`. The next possible step is a metadata/terms audit of source sites and a reproduction route that does not redistribute raw write-ups; if that route is not clearly permitted, continue to another candidate.

## Reproduction of metadata checks

Read-only GitHub API calls:

```bash
gh api repos/kuntalkumarpal/FlowGraph --jq '{full_name,default_branch,license,created_at,updated_at}'
gh api repos/kuntalkumarpal/FlowGraph/git/trees/HEAD?recursive=1
gh api repos/kuntalkumarpal/FlowGraph/readme
gh api repos/kuntalkumarpal/FlowGraph/contents/data/README.md
gh api repos/kuntalkumarpal/FlowGraph/commits/main
```

Observed pinned commit: `912ccbff6d6f8cbabf967373aa7ccdb6d0e10ce4`; repo license metadata: MIT; tracked files included `LICENSE`, model/trainer code, `data/ctf.tar`, `data/cooking.tar`, `data/mam.tar`, URL CSV and CTF write-up ID JSONL. Checks inspected filenames and documentation only; **no archive payload, URL list content or write-up body was accessed**.

See the [R92 research audit](../../research/R92_CTFW_FLOW_GRAPH_CANDIDATE_AUDIT.md), the primary paper [ACL Anthology](https://aclanthology.org/2021.findings-acl.345/) / [arXiv](https://arxiv.org/abs/2105.14357), and repository pinned at the [audited commit](https://github.com/kuntalkumarpal/FlowGraph/tree/912ccbff6d6f8cbabf967373aa7ccdb6d0e10ce4).
