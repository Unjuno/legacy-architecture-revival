# R1 agenda single-suggestion state update (registered before verification)

Status: **COMPLETED — STATE-PLUMBING MECHANICS PASS**. State-plumbing mechanics only; no semantic inference or H1/H2/H3 result.

Primary source: Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” DOI [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4), §10, printed p. 612. The paper says single suggestions are evaluated before competing groups so that all possible information is available when forced to choose among alternatives. It does not fully specify an API/state transaction model in this passage.

## H/T/D/C/U

- **H:** An agenda result stream that evaluates singleton suggestions first can expose newly accepted facts to a caller-provided state-update callback before the competing-group callback is invoked.
- **T:** Register two singleton suggestions followed by one competing pair. Have callbacks append accepted facts to an in-memory state and record the state snapshot seen by each evaluation callback. Verify singleton callbacks run before the competing callback and the latter sees prior singleton accepted facts. Also verify rejected/deferred singleton outputs do not enter accepted state.
- **D:** PASS if callback order and observed state match those expectations; FAIL otherwise. No semantic accuracy, runtime, or memory threshold.
- **C:** The state updater is a fixture-supplied function; the callback can represent information availability without claiming KODIAK's actual link-assertion or consistency semantics.
- **U:** Does not recover KODIAK world-state mutation, whether newly inferred facts should alter all class-specific checks, ordering among singletons, or the full agenda algorithm. It only validates explicit plumbing.

## Frozen procedure

Add an optional callback-based agenda evaluation entry point without changing the current pure `evaluate_agenda` behavior. Resolve all singleton groups in the existing order; invoke the callback after each singleton result; then resolve competition groups and invoke callbacks for their outcomes. Pass a copy/snapshot of caller-maintained accepted state to the resolver. If the partial agenda cannot faithfully distinguish “accepted” from “newly asserted fact,” expose both values to the callback and let it decide. Fixture uses hand-authored deterministic callbacks. Run the agenda, wiring, and pipeline verifiers.

## Result (2026-12-03)

Added `evaluate_agenda_with_state` while preserving `evaluate_agenda`. Fixture: `scripts/verify_faustus_agenda_state.py`. The callback trace confirms all singleton resolvers run first; accepted singleton facts update internal state before the competitor resolver; rejected/deferred results do not update state; and resolver callbacks receive deep-copied snapshots. The agenda, wiring, and pipeline verifiers passed. **PASS** for state-plumbing mechanics only. Resolver decisions and the state update policy are fixture/caller supplied; no KODIAK transition semantics or semantic accuracy was measured.

## Resume procedure

Before using this adapter with extracted knowledge, define from the target representation which accepted inference results create persistent facts, how fact IDs/contradictions are represented, and whether each class's accepted result is immediately visible to subsequent agenda comparisons. Audit these rules against the original KODIAK system or mark them as explicit approximations. Then benchmark only with a preregistered corpus and evaluate full end-to-end cost.
