# ProofWriter release rights audit

Status: metadata-only; no examples from any train/dev/test split were read or extracted (2026-12-04).

## Primary source inspection

- Official AI2 page: https://allenai.org/data/proofwriter . The page redirects to the official object `https://aristo-data-public.s3.amazonaws.com/proofwriter/proofwriter-dataset-V2020.12.3.zip` (214,185,889 bytes; Last-Modified 2021-10-06; ETag `abe79e94eb3205ff0978c88eeffaeedc-26`).
- Only ZIP central-directory names and `proofwriter-dataset-V2020.12.3/README.md` were inspected. The archive contains one README and no path named LICENSE, COPYING, NOTICE, or TERMS. Its README describes CWA/OWA, proof-depth splits, generated/crowdsourced language partitions, and record schema; it does not state a license or redistribution grant. No split JSONL was opened.
- Official code repository: https://github.com/allenai/ruletaker declares Apache-2.0 for its code. Its README describes a separate data ZIP. The repository license does not explicitly license this distinct ProofWriter data archive.
- Tafjord, O., Dalvi, B., and Clark, P. (2021), “ProofWriter: Generating Implications, Proofs, and Abductive Statements over Natural Language,” ACL-IJCNLP 2021, [ACL Anthology](https://aclanthology.org/2021.findings-acl.123/), [arXiv:2012.13048](https://arxiv.org/abs/2012.13048). The paper describes benchmark construction and model evaluation; this audit did not find or infer a data redistribution grant from the paper.

## Decision

Rights are unresolved. Do not download/read split examples for this project, redistribute the archive or derived records, or use the release in confirmatory experiments until an explicit data license or rights-holder grant is identified. Public availability and the code repository's license are not sufficient evidence. The dataset may be reconsidered after written permission or a clear license attached to the data release. This is a provenance stop, not an assessment of benchmark scientific quality.
