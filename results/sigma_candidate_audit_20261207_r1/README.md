# R91 SIGMA candidate audit r1

Date: 2026-12-07. **Metadata and paper audit only; no benchmark payload accessed; candidate parked.**

## Finding

SIGMA is described in Almohaimeed et al. (2025), arXiv:2504.04301v1, as 6,000 natural-language questions paired with executable Python code over 160 databases. The paper reports 3,000 statistical-analysis questions written by nine statistics-trained contributors, 2,000 database-query questions written by three CS graduate students, and 1,000 Spider-derived questions. The code schema contains five fields: main kind, subkind, table, columns and extra parameters; the paper describes an executor for 44 patterns. The release README lists 5,200 train and 800 development questions, schema and database files, and links the data through Google Drive.

The pinned author repository is `sasmohaimeed/SIGMA` at commit `4f5110cf66dff5c1a8a34f721aaa8b3286421e0b` (2024-08-21). GitHub reports `license: null`; `/license` returns 404; no `LICENSE` file appears in the pinned tree; and the README gives no separate data-reuse terms. The GitHub tree contains README files for LGESQL/SLSQL/SmBoP directories and `built-in executer.ipynb`, but no complete training/evaluation code package. The Drive data was not requested.

## Decision and scope

`PARKED_UNCLEAR_DATA_RIGHTS_AND_REPRODUCIBILITY`. Do not use the corpus until its data license is explicit. Even if rights are clarified, the task is more database code construction than FAUSTUS-style semantic reasoning, and the finite five-slot schema may make a competent schema-aware parser ceiling-level. No local benchmark rows, models, predictions or timing data were created. H1, H2, H3 are `NOT_RUN`.

This is a source-feasibility outcome, not evidence that symbolic execution is inefficient or that learned representations do or do not help. The paper's reported model results are not this project's measurements.

## Reproduction of metadata checks

The checks were read-only GitHub API requests:

```bash
gh api repos/sasmohaimeed/SIGMA --jq '{full_name,default_branch,license,created_at,updated_at}'
gh api repos/sasmohaimeed/SIGMA/git/trees/HEAD?recursive=1
gh api repos/sasmohaimeed/SIGMA/readme
gh api repos/sasmohaimeed/SIGMA/license
gh api repos/sasmohaimeed/SIGMA/commits/main --jq '{sha,commit:{date:.commit.committer.date,message:.commit.message}}'
```

Observed: repository `license: null`; license endpoint 404; pinned HEAD `4f5110cf66dff5c1a8a34f721aaa8b3286421e0b`; README points to Google Drive and describes train/dev/schema/database payloads. The GitHub tree/README metadata only was inspected; no Drive or raw data file was opened.

See the [R91 research audit](../../research/R91_SIGMA_CANDIDATE_AUDIT.md) and primary paper [arXiv:2504.04301v1](https://arxiv.org/abs/2504.04301).
