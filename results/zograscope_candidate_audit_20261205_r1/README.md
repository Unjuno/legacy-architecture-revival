# R27 ZOGRASCOPE candidate audit

**Status: candidate/provenance audit only; no test rows or graph dump accessed; no H1/H2/H3 experiment.**

The pinned official train CSV has 2,905 rows, 318 template IDs, 1,213 distinct target Cypher strings and seven query types (2–5 node patterns). The exact source digest and aggregate profile are in [`train_profile.json`](train_profile.json). It was fetched from `interact-erc/ZOGRASCOPE` commit `b2f91718b1324fdf8c759131d0d7c47c0eb33373`, path `data/zograscope_train_v1.csv`; SHA-256 `b889c4b6866d0750b89bde4ef13a20cd920cb7da4ba83262106d43a38c62b77d`, Git blob `f126b8ad663ca81c37547650efad99247a4288ce`.

The official repository README states the dataset CSV is CC BY 4.0; the repository itself has no machine-readable root LICENSE file. The linked Pole graph's combined-dataset license is unresolved, so the profile excludes all graph dumps. The audit proposes a bounded WFST semantic-program generator as a conditional R27 candidate. Any result without the graph is limited to NL-to-Cypher program generation, not query execution or graph reasoning. See [`R27 audit`](../../research/R27_ZOGRASCOPE_CANDIDATE_AUDIT.md) and [`metadata-only profiler`](../../scripts/profile_zograscope_train.py).


A deeper train-only syntax profile established that all rows have 1–3 `MATCH` clauses. Repeated variables connect clauses: unique variable count exactly matches `num_nodes` in all 2,905 rows; a naïve count of node occurrences would overcount. The registered follow-on is [`R27_WFST_TRAIN_MECHANICS_PLAN.md`](../../research/R27_WFST_TRAIN_MECHANICS_PLAN.md).
