# SHRUTI R15b bounded event-transition attempt 002

Date: 2026-12-10. Status: **PASS_BOUNDED_EVENT_TRANSITIONS; MECHANICS ONLY.** The preregistered event engine and separately written final-state oracle agree with all six human-frozen traces/final states. Attempt001 remains preserved as a verifier import failure.

## Result

| Case | Registered transition | Decision |
|---|---|---|
| E01 | Fresh two-argument binding, latch, first bank, next ensemble | PASS |
| E02 | First-argument phase mismatch | PASS; candidate rejected before later selector |
| E03 | Second-argument mismatch | PASS; candidate rejected without latch |
| E04 | Duplicate tuple | PASS; existing bank 1 retained |
| E05 | Fresh tuple with one existing bank | PASS; bank 2 allocated, ensemble 3 enabled |
| E06 | Fresh tuple after capacity is full | PASS; overflow, no bank or ensemble mutation |

The verifier reports 6 registered / 6 observed / 6 pass / 0 fail, with no missing, extra, or duplicate cases. Each event sequence exactly matches the pre-implementation manifest, and the independent direct state oracle matches both the frozen final state and the engine output.

## Interpretation and limits

This corrects one concrete gap in R15: R15b processes a priority-queue of dated events and emits intermediate selector/latch/bank/enable transitions instead of directly returning one formula result per case. It supports only the bounded project-defined event contract in the preregistration. Tick spacing and event scheduler are software conventions; phase labels are opaque identity values. The study does not implement oscillator waveforms, the source's numeric phase transform, arbitrary pulse races, exact analog arbitration, Appendix B node states, a complete SHRUTI circuit, natural-language representation, or any runtime/efficiency comparison. It is not H1/H2/H3 and cannot explain historical performance.

## Reproduction

From the repository root:

```bash
python experiments/shruti_r15b/event_engine.py \
  --manifest experiments/shruti_r15b/trace_manifest_v1.json \
  --output results/shruti_r15b_event_transitions_20261210_attempt002/events.jsonl
python scripts/verify_shruti_r15b.py \
  --manifest experiments/shruti_r15b/trace_manifest_v1.json \
  --observed results/shruti_r15b_event_transitions_20261210_attempt002/events.jsonl \
  --report results/shruti_r15b_event_transitions_20261210_attempt002/verification.json
```

The frozen protocol is [here](../../research/SHRUTI_R15B_EVENT_TRANSITION_PREREGISTRATION_20261210.md). [`COMMANDS.txt`](COMMANDS.txt) records exact invocations, exits and stdout. `SOURCE_SHA256SUMS` binds the preregistration, manifest and source code; `SHA256SUMS` binds this report, environment, command log, event traces and verifier output. The predecessor attempt is [attempt001](../shruti_r15b_event_transitions_20261210_attempt001/README.md).

Overall research remains **ACTIVE / NOT COMPLETE**.
