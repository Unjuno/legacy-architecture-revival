# R91 SIGMA text-to-code candidate audit

Date: 2026-12-07. Status: **METADATA AND PRIMARY-PAPER AUDIT ONLY; CANDIDATE PARKED; NO DATA PAYLOAD ACCESSED.**

## Candidate and source

Almohaimeed et al. (2025), “SIGMA: A Dataset for Text-to-Code Semantic Parsing with Statistical Analysis,” arXiv:2504.04301v1. The paper describes 6,000 natural-language questions paired with Python-code labels across 160 databases. It reports that 3,000 statistical questions were authored by nine people with statistics background, 2,000 query questions by three computer-science graduate students, and 1,000 were drawn from Spider. The code representation has five components (main kind, subkind, table, selected columns, extra parameters) and a built-in Python executor for 44 query/statistical patterns. The release README links 5,200 train questions, 800 dev questions, schemas, and databases through Google Drive.

Primary release: `sasmohaimeed/SIGMA`, GitHub commit `4f5110cf66dff5c1a8a34f721aaa8b3286421e0b` (2024-08-21). The repository API reports no recognized license; `/license` returns 404 and the pinned tree contains no `LICENSE` file. The README links to a Google Drive data archive but states no dataset license or reuse terms. No license is inferred from the paper, source availability, or Google Drive accessibility.

## H / T / D / C / U

- **H (candidate):** Human-authored natural-language requests paired with executable structured programs may support a representation-acquisition study feeding a lightweight symbolic executor.
- **T (completed):** Read the primary paper and metadata-only pinned GitHub repository tree/README/license endpoint. No dataset download or sample inspection. Record exact file inventory and claim boundaries in the [audit archive](../results/sigma_candidate_audit_20261207_r1/README.md).
- **D:** `PARKED_UNCLEAR_DATA_RIGHTS_AND_REPRODUCIBILITY`. Do not retrieve or fit on the Google Drive corpus until an explicit upstream data grant is available and the executor implementation, split contract, and semantic target are independently reproducible.
- **C:** The task is primarily database program construction, not FAUSTUS semantic inference or general knowledge extraction. The five-field schema is structured but could reduce many rows to finite pattern/slot filling. Paper claims cross-database separation, while the release README names only train/dev; the exact split contract must be checked before use. The repository includes a notebook called “built-in executer” but the model implementation directories contain only stub READMEs. Results in the paper do not validate this project's systems.
- **U:** No dataset bytes/examples, code predictions, split assignments, local performance, or runtime were inspected or measured. No H1/H2/H3 or historical-cause claim exists.

## Decision

SIGMA has a potentially useful executable target schema and human-written questions, but the current official release does not state the dataset rights, and the public repo does not contain a complete reproduction package. Its task is also a weaker match to the program's historical semantic-reasoning focus. Park it rather than treating public availability as permission. Reconsider only after explicit license evidence and a documented split/executor audit are available; any future protocol must first test whether a competent schema-aware parser is already at ceiling.

## Sources

- Almohaimeed et al. (2025), arXiv [2504.04301v1](https://arxiv.org/abs/2504.04301), especially §§1, 3–4 (dataset composition, code schema, construction, executor and split claims).
- Author release [repository](https://github.com/sasmohaimeed/SIGMA/tree/4f5110cf66dff5c1a8a34f721aaa8b3286421e0b) at pinned commit; README points to Google Drive and gives train/dev/schema/database file descriptions.
- Metadata archive: [R91 candidate audit](../results/sigma_candidate_audit_20261207_r1/README.md).
