# LogicNMR candidate screen attempt 001

**Outcome:** `PARKED_RESTRICTION_GAP; NO DATA RIGHTS CLEARANCE; NO PAYLOAD; BOUNDED SEMANTIC DIAGNOSTICS ONLY`.

The primary EMNLP 2022 paper describes iterative nonmonotonic reasoning over facts/default rules, sequential updates, queries and proof traces, rendered as synthetic English. The upstream dataset repository at pinned metadata commit `7601960ec1372232d831ba6bb87be299f7acdf70` declares no license (`license: null`) and its tree has no generator/code or license file. No data payload was accessed. The candidate is considered only as motivation for an independently generated project-owned benchmark, not as authorized access to or reproduction of the released JSONs.

Subsequent data-free semantic fixtures found: (1) a bounded two-rule update case passes with a unique extension and T→F retraction; (2) a self-conflicting single-default edge case has no Reiter fixed point if “no other rule” excludes the current rule, but is excluded under an inclusive reading. This leaves the paper restriction's scope uncertain. See [fixture attempt001](../../results/logicnmr_semantics_20261210_attempt001/README.md) and [amendment001](../../research/LOGICNMR_SEMANTIC_FIXTURE_AMENDMENT_001_20261210.md).

## Frozen source identifiers

- Primary paper: <https://aclanthology.org/2022.findings-emnlp.265.pdf>
- DOI: `10.18653/v1/2022.findings-emnlp.265`
- Official data repository: <https://github.com/sysulic/LogicNMR>
- Default branch: `main`
- Commit: `7601960ec1372232d831ba6bb87be299f7acdf70`
- GitHub API metadata: `license=null`; repository tree has `README.md` and four JSON file paths only.

## Access accounting

Read the primary paper PDF text, repository metadata, recursive tree names and file sizes. Did not download/open/parse any JSON data blob, run code, inspect samples, or reproduce paper results. The paper's 94.4%+ in-distribution accuracy and 75.3% best reported update-count generalization are citations to the paper, not this project's results.

## Decision

The candidate is now parked: the bounded source-pool enumeration finds no-extension cases under the transcribed restrictions, and the upstream data also remains without declared terms. Any further work requires explicit generator consistency constraints or source clarification before larger-scale generation.

Keep as a conditional semantic-method lead because the update/retraction workload is relevant and distinct from fixed R75 queries. Upstream data use is blocked by missing terms and generator/provenance. Any independent recreation must have its own source code, synthetic vocabulary, immutable splits, exact formal oracle and separate exploratory/confirmatory evaluation. Full H1/H2/H3 plan and scope are in the [candidate screen](../../research/LOGICNMR_ITERATIVE_DEFAULT_REASONING_CANDIDATE_SCREEN_20261210.md).
