# SHRUTI `k1 × k2` phase/bank diagnostic — r3

Status: **pending corrected independent audit**. The 75-cell execution completed under the frozen runner and generated distinct phase maps, bounded banks and query answers. The first audit attempt passed phase identity, bounded answers and capacity-loss witnesses, but reported ignored-event discrepancies. Investigation found the reference verifier encoded fact provenance differently from the runner. The initial `verification.json` is preserved as that failed audit attempt; it is not an accepted result. A corrected independent audit will be saved separately as `verification_final.json`.

The run uses five seeds, `k1={2,4,6}`, `k2={1,2,3,4,6}`, synthetic positive unary/binary rules, and a single-process Python standard-library backend. Wall time and peak RSS are descriptive. This is not timing evidence, an H1/H2/H3 test, or a CM-5 reproduction. Raw execution files are covered by `SHA256SUMS`.
