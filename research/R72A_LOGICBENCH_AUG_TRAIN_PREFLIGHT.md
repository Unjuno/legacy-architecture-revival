# R72a LogicBench augmentation train-only preflight

Registered 2026-12-06, after committing R72 provenance review and before requesting any data file bytes. Status: **PREREGISTERED / NOT_RUN**. This is source/schema feasibility only, not a model result or H1/H2/H3 evidence.

## H / T / D / C / U

- **H:** The author-published `LogicBench(Aug)` files at fixed source commit `c014153303c98de4d5f09d41c3a235cd869be5c8` have a stable QA schema and sufficient per-pattern volume to support a later train-only adequacy split for a bounded rule-execution study.
- **T:** Read GitHub recursive-tree metadata at the pinned commit, then request only the 25 JSON blobs whose paths begin `data/LogicBench(Aug)/`. Verify each response against its Git blob SHA-1 and record byte length/SHA-256. Parse only those files. Report per-file top-level/sample/query schema, context/question counts, answer-label counts, exact input duplicate counts, and content-integrity status. Archive the Aug source files with upstream attribution and a source-license copy. Never request bytes from `LogicBench(Eval)`, the Hugging Face mirror, or any other corpus path. Do not train a model or score predictions.
- **D:** `PASS_TRAIN_PREFLIGHT` only if all 25 expected Aug files are enumerated, every response matches its pinned Git blob identity and parses as JSON, every family has at least 100 BQA question-answer pairs across at least 50 distinct context samples, and the aggregate verifier reproduces all reported file/sample/query/answer counts. Otherwise preserve the exact cause and mark `FAIL` or `NOT_RUN`; do not choose a smaller family after seeing counts under this gate.
- **C:** The author describes Aug as synthetic and Eval as human-verified, but the exact augmentation/evaluation overlap and the human-review process are not independently established. An MIT notice authorizes the released files as stated; it does not make the source distribution representative of natural language. Pattern-specific examples may expose the rule and make a small executor trivial.
- **U:** No data rows have been inspected. The structural meaning of answer labels, sample-level grouping, cross-pattern leakage, and whether a generic executor can represent all nonmonotonic cases are unknown. A preflight pass authorizes only protocol design; it does not authorize opening Eval or claim accuracy/efficiency.

## Fixed source boundary

- Repository: `Mihir3009/LogicBench`.
- Source commit: `c014153303c98de4d5f09d41c3a235cd869be5c8`.
- Only permitted payload prefix: `data/LogicBench(Aug)/`.
- Expected files: 25 `data_instances.json` files listed by the pinned recursive tree.
- License: MIT, explicitly stated by the author README for the dataset release; preserve attribution and `LICENSE`.
- The HF mirror card incorrectly maps `test_bqa` to an MCQA path. It is excluded from this preflight.
- Raw Aug files may be archived for reproducibility. No Eval bytes, records, labels, examples or predictions may be saved or read.

## Execution and preservation

Commit `scripts/profile_logicbench_aug.py` and `scripts/verify_logicbench_aug_profile.py` with this plan before running. The profiler fails if its output directory exists and never derives an Eval URL. Preserve profile, source hashes, requested URLs, source license, source payloads, verifier output, and SHA-256 manifest. If this feasibility gate passes, register a separate train-only model adequacy plan before any model fit and keep the authors' Eval payload closed until all H1/H2/H3 code, comparators, and thresholds are frozen.

## Primary sources

- Parmar et al. (2024), *LogicBench: Towards Systematic Evaluation of Logical Reasoning Ability of Large Language Models*, ACL 2024, pp. 13679–13707, DOI [10.18653/v1/2024.acl-long.739](https://doi.org/10.18653/v1/2024.acl-long.739).
- Author release at [Mihir3009/LogicBench](https://github.com/Mihir3009/LogicBench), commit `c014153303c98de4d5f09d41c3a235cd869be5c8`.
- Provenance audit: [R72](R72_LOGICBENCH_CANDIDATE_AUDIT.md).

The overall Legacy Architecture Revival goal remains **ACTIVE** irrespective of this preflight outcome.
