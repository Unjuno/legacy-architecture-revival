# R40b synthetic-only implementation checks

These archives test worker isolation and analysis code only; none reads bAbI source or supplies benchmark evidence. Each analysis run uses three project-authored story rows and 10,000 paired bootstrap draws. Test member remains unopened.

## Worker checks

| Run | Result | Notes |
|---|---|---|
| `r40b_worker_smoke_20261206_r1` | preserved, partial | Student fixture completed; teacher output absent. |
| `r40b_worker_smoke_20261206_r2` | PASS_SYNTHETIC_ONLY | Both routes returned `kitchen`; C did not load spaCy/Torch/Transformers, D loaded spaCy. |
| `r40b_worker_smoke_20261206_r3` | PASS_SYNTHETIC_ONLY | Same checks; source and output SHA manifest included. |
| `r40b_worker_smoke_20261206_r4` | PASS_SYNTHETIC_ONLY | Same checks; source and output SHA manifest included. |
| `r40b_worker_smoke_20261206_r5` | PASS_SYNTHETIC_ONLY | Same checks; source and output SHA manifest included. |

## Analysis/bootstrap checks

| Run | Result | Result identity |
|---|---|---|
| `r40b_analysis_smoke_20261206_r1` | PASS_SYNTHETIC_ONLY | analysis SHA `b421964c7a288e830f15c29522eef1fcbcfd405751c421c76498bba0c95f006b`; report SHA `3772f57391faf8b998abbbd62709c2475e429f8f676034ee2edec55fc827112f`. |
| `r40b_analysis_smoke_20261206_r2` | PASS_SYNTHETIC_ONLY | analysis SHA `d431ab043642e425a2423654437e47b63e14c3b3d09e5ea6b3cf703cff2a2c51`; report SHA `7c0783edda5b969acdcc9508c53fdace72be0f24090e537bb56c231416fc979a`. |
| `r40b_analysis_smoke_20261206_r3` | PASS_SYNTHETIC_ONLY | Same deterministic analysis/report hashes as r2; r3 is canonical detailed reproduction. |

r2 and r3 contain identical deterministic 10,000-draw arrays. All attempts are preserved verbatim; the repeated outputs are retained so failures and successful reruns remain auditable. The final precommit smoke run also passed and used `/tmp` outputs only.
