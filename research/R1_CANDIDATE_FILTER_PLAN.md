# R1 candidate possibility filter (registered before verification)

Status: **COMPLETED — CALLER-INPUT FILTER MECHANICS PASS**. Caller-input filter mechanics only; no semantic result or H1/H2/H3 test.

Primary source: Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” DOI [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4), §10, printed p. 612; §11, printed pp. 613–614. The paper describes three stages: path/collision shape limits proposals; impossible suggestions are filtered (example: Mary cannot be male due to disjoint hierarchy regions); remaining suggestions receive a stricter agenda-time contradiction check against known relations.

## H/T/D/C/U

- **H:** A small explicit possibility filter can remove only candidates marked impossible by a caller-supplied disjointness/constraint predicate, while preserving candidates marked possible or unknown for agenda evaluation. It must not equate “not proven impossible” with semantic acceptance.
- **T:** Build hand-authored proposal rows with caller outcomes `IMPOSSIBLE`, `POSSIBLE`, and `UNKNOWN`; verify impossible rows are separated, possible/unknown rows continue, provenance and inference class are unchanged, and the filter does not mutate proposals. Verify later agenda contradiction/validity inputs remain a separate stage.
- **D:** PASS if only explicit `IMPOSSIBLE` outcomes are filtered; all other rows remain available and identical in semantic fields; otherwise FAIL. No precision/runtime threshold.
- **C:** The caller predicate is an oracle fixture. The paper does not give a complete executable KODIAK disjointness/type checker here. Unknown must remain unresolved.
- **U:** Does not implement hierarchy disjointness, relation constraints, feature matching, agenda semantics, natural-language input, or performance/H1/H2/H3.

## Frozen procedure

Add a pure proposal filter that accepts a caller callback returning exactly `IMPOSSIBLE`, `POSSIBLE`, or `UNKNOWN`. Return three explicit buckets or annotate rows without changing their original proposal fields. Keep impossibility filtering distinct from later agenda contradiction checks. Use a Mary/male toy predicate only as a hand-authored illustration, not a semantic benchmark. Run the focused fixture and existing proposal/agenda verifiers. Record that the callback schema is a modern test interface, not a recovered KODIAK API.

## Result (2026-12-03)

Implemented as `experiments/faustus_minimal/candidate_filter.py`, with fixtures in `scripts/verify_faustus_candidate_filter.py`. Only caller-labeled `IMPOSSIBLE` proposals are excluded; `POSSIBLE` and `UNKNOWN` preserve their source fields/provenance and are returned as agenda candidates. A separate caller-supplied agenda validity check can still reject a candidate; no automatic promotion from possibility to acceptance occurs. The filter, state, wiring, agenda, and pipeline verifiers passed, as did `git diff --check` and Python byte-compilation. **PASS** for mechanics only.

## Resume procedure

Implement or source-audit hierarchy disjointness and relation constraint predicates only after the target representation is specified. Keep `UNKNOWN` outcomes visible; never interpret them as accepted. Then audit whether the target KODIAK pipeline's “impossible candidate” and “agenda contradiction” checks use distinct predicates/data, and preregister a real-data test before making accuracy claims.
