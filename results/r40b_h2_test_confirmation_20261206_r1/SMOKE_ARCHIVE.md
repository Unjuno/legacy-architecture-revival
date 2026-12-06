# R40b synthetic-only implementation checks

These archives test worker isolation and analysis code only; none reads bAbI source or supplies benchmark evidence. Each run is retained by its source output directory and SHA-256 identities. The analysis fixtures all use three project-authored story rows, 10,000 paired bootstrap draws, and expected/observed H2 PASS.

## Worker checks

| Run | Result | Notes |
|---|---|---|
| `r40b_worker_smoke_20261206_r1` | preserved, partial | Initial fixture attempt; no prediction for D. |
| `r40b_worker_smoke_20261206_r2` | preserved | Both routes produce `kitchen`; runtime reports captured. |
| `r40b_worker_smoke_20261206_r3` | PASS_SYNTHETIC_ONLY | SHA256SUMS verifies all files. |
| `r40b_worker_smoke_20261206_r4` | PASS_SYNTHETIC_ONLY | SHA256SUMS verifies all files. |
| `r40b_worker_smoke_20261206_r5` | PASS_SYNTHETIC_ONLY | SHA256SUMS verifies all files. |

## Analysis/bootstrap checks

| Run | Result | Notes |
|---|---|---|
| `r40b_analysis_smoke_20261206_r1` | PASS_SYNTHETIC_ONLY | Early fixture; analyzer output retained by SHA below. |
| `r40b_analysis_smoke_20261206_r2` | PASS_SYNTHETIC_ONLY | Full draw archive; later duplicate of same deterministic fixture. |
| `r40b_analysis_smoke_20261206_r3` | PASS_SYNTHETIC_ONLY | Final full draw archive; this is the canonical detailed reproduction. |

| Run | `analysis.json` SHA-256 | `smoke_report.json` SHA-256 |
|---|---|---|
| r1 | `b421964c7a288e830f15c29522eef1fcbcfd405751c421c76498bba0c95f006b` | `3772f57391faf8b998abbbd62709c2475e429f8f676034ee2edec55fc827112f` |
| r2 | `d431ab043642e425a2423654437e47b63e14c3b3d09e5ea6b3cf703cff2a2c51` | `7c0783edda5b969acdcc9508c53fdace72be0f24090e537bb56c231416fc979a` |
| r3 | `d431ab043642e425a2423654437e47b63e14c3b3d09e5ea6b3cf703cff2a2c51` | `7c0783edda5b969acdcc9508c53fdace72be0f24090e537bb56c231416fc979a` |
