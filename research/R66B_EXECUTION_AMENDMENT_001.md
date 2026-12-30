# R66b execution amendment 001 — verifier aggregation indentation

Date: 2026-12-06. R66b fixed-route evaluation completed and wrote its frozen metrics, predictions and paired bootstrap. The first independent outcome-verifier attempt then stopped before writing a verification report because it compared a stratum-level 100-cluster metric vector from inside the per-cluster loop, when only two cluster values had been accumulated.

## Correction

Move aggregate metric/timing checks and the per-output replay to the stratum scope after all 100 clusters have been independently evaluated. The verifier now recomputes all per-cluster accuracies, exact predictions, timing summaries, and every registered bootstrap draw before reporting PASS/FAIL. It does not readjust any threshold, route, model, table, data, or score artifact. The previous failed verifier invocation is retained in `results/r66b_r65_transfer_scale_20261206_r1/evaluation/verification_attempt_001/`.

- Data commit: `3883cee`; immutable and unchanged.
- Frozen scoring outputs: metrics, predictions, and paired bootstrap are retained; their hashes are in `verification_attempt_001/attempt.json`.
- Original verifier source: hash recorded in that attempt record.
- Corrected verifier source SHA256: `744c890143b7edff7ac14824e9948516f20909c6e5250eb5598d8eb843e3d926`.
- Performance values were not opened for analysis before this correction.

Commit and push this narrow audit correction before rerunning verification. A failed verifier attempt is not an experimental performance result; R66b remains unadjudicated until independent replay completes.
