# R15 SHRUTI result scope reassessment (2026-12-10)

Status: **ARCHIVE REPLAY PASS; EVENT-DYNAMICS CLAIM NOT ESTABLISHED.** This additive audit narrows the interpretation of R15 without changing its frozen files or archived records.

## H / T / D / C / U

- **H:** The R15 artifacts implement a discrete temporal transition simulator for the SHRUTI pulse and predicate-bank switch behavior described in Mani & Shastri (1992).
- **T:** Inspect the exact committed R15 runner, independent verifier, frozen manifest, source assertion register and canonical result; rerun the registered command pair to a temporary path. Compare required simulator observables (event queue, pulse intervals and phase transition, interval continuity, sequential selector/arbitrator/latch state, and per-event bank allocation) with actual code paths.
- **D:** `FAIL_IMPLEMENTATION_SCOPE_FOR_EVENT_SIMULATION`. The replay exits successfully and reports 19/19 assertion matches, but the runner is a case-ID dispatch function over preconstructed fixtures, not a time-stepped or event-queue simulation. It returns constant `(period,width)` for SA-01 without using the input start; decides SA-02 using the longest interval rather than union/continuity; determines SA-04 by interval overlap; filters preprovided phase arrays for SA-06; derives SA-07 selector indices directly from provided binding rows; increments the completed ensemble for SA-08; and performs a list allocation for SA-09–11. It emits one JSON observation per case, not a temporal event trace. The separate verifier independently recomputes these compact formula outputs from the same case fields, then checks manifest expectations. This is useful finite assertion-function parity, but it does not validate dynamics, arbitration circuit, exact phase transformation or source fidelity. The frozen assertions themselves are inspectable, so this correction does not invalidate the saved arithmetic or the 19/19 output replay; it invalidates the broader interpretation as an event-simulator qualification.
- **C:** The runner may have been intended as a first behavioral slice and the 19 cases do cover several source propositions. Some simple properties (e.g. overlap and equality routing) are legitimately executable as direct functions. But this does not substitute for required event-state transitions; conclusions must remain at the function/fixture boundary.
- **U:** No new historical SHRUTI inference or runtime was executed. This audit does not determine whether a source-faithful bounded event simulator is feasible, nor does it reject SHRUTI. Exact Appendix B node states remain unavailable from the raster and continuous oscillator calibration remains unspecified.

## Reproduction and code evidence

The original R15 archive checksum manifest passes. The original runner/verifier pair was rerun to `/tmp/legacy_r15_replay_events.jsonl` and `/tmp/legacy_r15_replay_audit.json`: 19 registered / 19 observed / 19 matching / 0 mismatches. This repeats the saved deterministic assertion replay, not a new research hypothesis.

Code inspected:

- `experiments/shruti_cm5/r15_event_simulator.py`: `simulate(case, params)` branches on `case["id"]`; there is no event queue, event state, repeated time tick, or pulse propagation loop. The output writer serializes one compact case-level observation per fixture.
- `scripts/verify_shruti_r15.py`: `oracle(case, parameters)` separately computes similarly compact formula outputs; the verifier validates them against recorded expected fields and case IDs.
- `experiments/shruti_cm5/r15_trace_manifest_v2.json`: includes 19 finite cases and project-defined timing conventions, but no full initial network state, event schedule, per-node transition rules or expected temporal traces.
- `results/shruti_r15_mechanics_20261204_r1/README.md`: its description of the result as an “event simulator” matching transition assertions should be read in light of this audit.

The original result bundle is immutable. Its archive `PASS_MECHANICS_ASSERTIONS` remains the literal saved decision; the present reassessment gives the scientifically appropriate claim boundary.

## Consequence and next action

Do not repeat the same 19 fixtures or quote the R15 result as temporal-circuit or switch simulation evidence. Before any new implementation, freeze a distinct R15b source-bounded event model with (1) explicit node/link/state representation, (2) scheduled pulse intervals and transitions, (3) a registered phase-transform rule only if a primary source supports it, otherwise an explicit non-scored parameterization, (4) input and selector/arbitrator/latch/bank transitions over time, (5) collision cases marked `UNSPECIFIED` unless resolved by the source, and (6) an independently written declarative trace oracle. Expected traces must be transcribed before implementation. Exact Appendix B pixels remain qualitative unless a defensible node map is found. This work would still be mechanics evidence only; H1/H2/H3 and efficiency require distinct studies.

The overall research objective remains **ACTIVE / NOT COMPLETE**.
