# R1 per-segment propagation and accepted-fact integration (registered before verification)

Status: **COMPLETED — ORCHESTRATION MECHANICS PASS**. Orchestration mechanics only; no text understanding or H1/H2/H3 result.

Primary source: Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” DOI [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4), §2 algorithm Steps 0–6, printed pp. 575–576. Steps 1–5 repeat for each text piece; accepted inferences augment the construal/knowledge available to later pieces. The annotated story also notes that a later reference inference depends on an earlier inferred family (§3, printed p. 585).

## H/T/D/C/U

- **H:** A caller-provided per-segment graph builder can receive the current accepted fact set before propagation; a fact accepted in one segment can therefore influence the graph used for the next segment, while rejected/deferred/contradicted facts do not enter the accepted store.
- **T:** Use two synthetic segments. First graph proposes one fact, caller agenda accepts it, and the fact store adds it. The second graph builder records its input fact snapshot and creates a marker path only when that fact is present. Verify the second segment recognizes the path; rerun with first result rejected and verify the path is absent. Use explicit caller graph builder and role IDs.
- **D:** PASS if segment-local propagation uses a graph built from the current accepted store, accepted facts persist across segments, and nonaccepted facts do not affect later graph construction; otherwise FAIL. No quality/runtime threshold.
- **C:** Graph compilation from accepted facts is caller-supplied. This verifies only orchestration, not KODIAK's fact-to-link mapping or marker persistence semantics.
- **U:** Does not implement parsing, graph updates, identity normalization, retraction, cross-sentence marker lifetime, agenda carryover at end-of-text, semantic accuracy, or H1/H2/H3.

## Frozen procedure

Add a small segment runner that snapshots accepted facts, asks a caller `graph_builder(facts, segment)` for that segment's graph, runs `propagate_with_stats`, and returns accepted paths/stats without changing the store. Apply agenda results separately through `apply_agenda_result`. Fixture callback creates one target edge iff a specific fact ID exists. Preserve segment boundaries and label all data synthetic mechanics.

## Result (2026-12-03)

Implemented in `experiments/faustus_minimal/segment_runner.py`; fixtures: `scripts/verify_faustus_segment_runner.py`. The accepted-fact snapshot is immutable, graph construction is per segment, and marker propagation returns segment-local accepted paths, proposals, and counters. A caller-accepted fact makes a synthetic later-segment path available; the same path is absent after a rejected result. Fact-store and pipeline verifiers also passed. **PASS** for orchestration mechanics only.

## Resume procedure

Audit how an actual KODIAK fact is compiled into primitive graph links, whether and how earlier markers persist across segments, and how pending agenda items are revisited in Step 6. Until then, use the runner only with synthetic graph builders and do not describe it as an end-to-end FAUSTUS reproduction.
