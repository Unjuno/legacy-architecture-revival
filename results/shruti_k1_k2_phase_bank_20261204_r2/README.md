# SHRUTI `k1 × k2` phase/bank diagnostic — r2 implementation failure

**Status: FAIL (implementation audit), not a hypothesis result.** This archive is retained unchanged after the independent verifier found that the runner tested membership of a string in a bank containing one-element tuples. The 75 execution rows therefore reported incorrect answers and could not support the registered phase/bank claims.

The frozen runner was `fcf7c4ed37dec43454c037468cadb6827ad2da33`; verifier: `scripts/verify_shruti_k1_k2_phase_bank.py`. The verifier checked all 75 cells and reported failures in bounded answers and overflow attribution. Raw inputs and cells are covered by `SHA256SUMS`; `verification.json` preserves the full failed audit. The runner failure is corrected in a later commit and rerun under a new archive. Do not aggregate these rows with a later valid archive.

This was a synthetic single-process diagnostic only; it measured no timing comparison and tested no H1/H2/H3 claim.
