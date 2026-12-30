# R1 Double Elaboration redundancy detection (registered before verification)

Status: **COMPLETED — CALLER-ID REDUNDANCY MECHANICS PASS**. Caller-ID redundancy mechanics only; no KODIAK matching or semantic result.

Primary source: Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” DOI [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4), running story, printed pp. 576–577. Three paths collide to suggest three Double Elaboration inferences; after two component inferences are adopted, the third is described as redundant because both of its components have already been adopted.

## H/T/D/C/U

- **H:** Given two caller-supplied component fact IDs for a Double Elaboration suggestion, the suggestion is redundant exactly when both IDs are already in the accepted-fact store.
- **T:** Check zero, one, and both component IDs present; verify only the both-present case returns redundant. Check wrong component arity is rejected explicitly. Existing idempotent insertion remains a separate operation.
- **D:** PASS if those truth-table cases match and malformed component lists fail; otherwise FAIL. No semantic or runtime threshold.
- **C:** Component identities are caller-supplied stable IDs. The paper motivates the logical condition but does not specify KODIAK's concrete ID/equivalence algorithm.
- **U:** Does not match semantic links, normalize relation arguments, handle partial component equivalence, or determine the redundancy of non-Double-Elaboration classes.

## Frozen procedure

Add a pure helper to `fact_store.py` taking exactly two component IDs and an accepted-ID collection. Return a boolean only; do not mutate the store or automatically reject agenda suggestions. Callers may use it in a class-specific resolver after source-backed fact identity is available. Run the fact-store verifier and existing agenda/state/pipeline checks.

## Result (2026-12-03)

Implemented as `double_elaboration_is_redundant` in `experiments/faustus_minimal/fact_store.py`; the fact-store verifier checks zero, one, and both components adopted plus malformed arity. The truth table passed, as did fact-store, candidate-filter, state-agenda, and pipeline verifiers. The function does not mutate state or reject an agenda item. **PASS** for supplied-ID mechanics only.

## Resume procedure

Before use on semantic graph data, define how each component inference maps to a stable fact ID and whether matching is exact or equivalence-based. Source-audit that mapping against KODIAK; until then keep this helper isolated from default agenda policy.
