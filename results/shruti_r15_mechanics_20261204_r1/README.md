# R15 SHRUTI source-derived transition qualification

**Result: PASS for the registered finite operational assertions (19/19); overall source-fidelity status remains PARTIAL / UNCERTAIN.** The event simulator matches the separately implemented oracle and the frozen manifest expectation for all 19 registered cases. R15 does not reconstruct every neuron state in the historical simulation, measure performance, or resolve all source ambiguities.

## Question and scope

R15 asks whether selected textual SHRUTI pulse and multi-instantiation switch propositions can be represented as a finite, auditable digital transition system. It qualifies only the operational assertions registered before implementation in [R15_SOURCE_ASSERTIONS.md](../../research/R15_SOURCE_ASSERTIONS.md), using the frozen [manifest v2](../../experiments/shruti_cm5/r15_trace_manifest_v2.json). Manifest v1 is preserved as an invalid pre-implementation version after a Greek notation misread and an interval fixture error; v2 supersedes it.

This cycle has no dataset, learned representation, model training, or test split. It collects no runtime, throughput, memory, energy, or scaling benchmark. The result tests no H1, H2, H3, or historical failure cause.

## Registered mechanics

Manifest v2 fixes a project-defined discrete period of `π=12` ticks, ρ-btu pulse width `ω=3` ticks, and `k=3` switch ensembles. These are finite-test parameters, not historical biological calibration. Exact-boundary pulse collisions are excluded. It covers 19 cases across:

- ρ-btu period and width;
- τ-and full-period uninterrupted conjunction condition;
- τ-or activation on any input;
- overlapping inhibitory modifier;
- disabled ensemble behavior;
- phase matching and mismatch rejection;
- selector ordering and unbound-first cases;
- sequential ensemble enable;
- duplicate routing;
- ordered allocation and overflow.

Appendix B screenshots are used only as qualitative scenario context. Their low-resolution node symbols do not provide exact machine-readable activation labels.

## Result

The canonical `attempt_002` independent audit reports:

| Measure | Result |
|---|---:|
| Registered cases | 19 |
| Simulator outputs | 19 |
| Oracle and manifest matches | 19 |
| Mismatches | 0 |
| Extra or duplicate case IDs | 0 |
| Decision | `PASS_MECHANICS_ASSERTIONS` |

Attempt 001 is retained unchanged. It also matched 19/19, but its verifier did not explicitly reject duplicate observed case IDs. Attempt 002 adds that archive-integrity check and is canonical. No raw outputs were overwritten.

## Important source ambiguity

High-resolution inspection of MS-CIS-92-05 pp. 2–3 establishes that ρ-btu has period `π` and pulse width `ω`; its phase depends on input phase. The text says τ-and oscillates at the same frequency and requires uninterrupted input for one period. The following line literally states its pulse width equals `π`, followed by footnote 2 introducing τ-or. That width is atypical relative to `ω`; the report's 1992 CogSci version and cited foundational source have not yet been cross-checked. Therefore R15 tests the full-period conjunction proposition but does not score the exact τ-and pulse waveform width. The precise phase transformation is also not numerically recovered. See the [primary-source transcription](../../research/R14_SHRUTI_1992_PULSE_SWITCH_TRANSCRIPTION.md).

This source ambiguity and the unreadable screenshot internals make the complete source-fidelity result **UNCERTAIN**, even though all registered operational assertions pass. The result is not a full reproduction of the published circuit simulation and does not support a performance or architectural advantage claim.

## Reproduction

Requires Python 3.12 or later and only the standard library. From the repository root:

```bash
python experiments/shruti_cm5/r15_event_simulator.py \
  --manifest experiments/shruti_cm5/r15_trace_manifest_v2.json \
  --output /tmp/r15_events.jsonl
python scripts/verify_shruti_r15.py \
  --manifest experiments/shruti_cm5/r15_trace_manifest_v2.json \
  --observed /tmp/r15_events.jsonl \
  --report /tmp/r15_audit.json
```

The verifier does not import the simulator and independently recomputes expected observations from the case inputs. Both modules use separate control flow; they share only the frozen manifest schema.

## Archive files

- `attempt_001/simulator_events.jsonl`, `attempt_001/independent_audit.json`: initial attempt; archive-integrity verifier lacked duplicate-ID rejection.
- `attempt_002/simulator_events.jsonl`, `attempt_002/independent_audit.json`: canonical result.
- `environment.txt`: execution environment and command lines.
- `sha256sums.txt`: checksums for protocol inputs, code and result artifacts.

## Next research work

Cross-check the τ-and width statement against the 1992 CogSci paper and cited foundational source before extending waveform-level claims. Continue with source-bounded transition coverage only where semantics are identified; then proceed to a separately preregistered representation study that tests H1 independently. Overall Legacy Architecture Revival remains active.
