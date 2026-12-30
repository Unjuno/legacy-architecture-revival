# R17 SHRUTI broad-pulse mechanics result

**Decision: `PASS_R17_BROAD_PULSE_MECHANICS` (4/4).** The simulator, separately coded verifier and frozen manifest expectations agree on all cases; there are no mismatches, missing/extra cases or duplicate IDs.

## Scope

The registered extension adds four cases not scored by R15: failure below one full period, threshold activation at one full period, the detailed-report idealized τ-and output width `π`, and one explicitly project-defined width comparable to `π`. Output period and width match the input train in both width cases. See the [frozen protocol](../../research/R17_SHRUTI_BROAD_PULSE_PLAN.md) and [manifest](../../experiments/shruti_cm5/r17_broad_pulse_manifest_v1.json).

The width-9 case is a declared operational example of “comparable to π,” not a historical numeric calibration. The integer period π=12 and first emission at tick 12 are project-defined conventions. The run does not reproduce the circuit or Appendix B, score phase, measure runtime/resources, or test H1/H2/H3 or historical causation.

## Reproduction

The protocol and runner were committed before execution (`50d11cf13d28179a759974175c4f15c80aca78d2`). From the repository root:

```bash
python experiments/shruti_cm5/r17_broad_pulse_runner.py \
  --manifest experiments/shruti_cm5/r17_broad_pulse_manifest_v1.json \
  --output /tmp/r17_observed.jsonl
python scripts/verify_shruti_r17.py \
  --manifest experiments/shruti_cm5/r17_broad_pulse_manifest_v1.json \
  --observed /tmp/r17_observed.jsonl \
  --report /tmp/r17_audit.json
```

Environment and exact archived run paths are recorded in [environment.txt](environment.txt). Raw simulator observations and the independent audit are preserved beside this report. No external model, dataset, paid API or external compute was used.

## Interpretation and next work

This result qualifies a narrow finite operationalization of source-stated pulse behavior. It is not evidence that improving representations improves a classical executor or that the executor is computationally superior. Overall research goal remains active. Next select a fresh H1 candidate only after checking rights, train-only adequacy, end-to-end deployment cost and available local compute; keep H1/H2/H3 distinct.
