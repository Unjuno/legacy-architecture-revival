# R1 sentence-boundary Double Elaboration queueing (registered before verification)

Status: **COMPLETED — CALLER-TIMESTAMP QUEUE MECHANICS PASS**. Caller-timestamp queue mechanics only; no semantic or H1/H2/H3 result.

Primary source: Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” DOI [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4), §9.1, printed p. 606: Double Elaboration suggestions wait so the next sentence can supply an explicit slot filler. Section 2 Step 6, printed p. 576: remaining suggestions are evaluated at end of text.

## H/T/D/C/U

- **H:** With caller-supplied segment indices, Double Elaboration suggestions created in the current segment remain held at an ordinary segment boundary; suggestions from earlier segments become ready after a later segment has been processed; at end of text all remaining suggestions become ready for terminal evaluation.
- **T:** Partition a mixed queue containing current-segment and prior-segment Double Elaborations plus non-Double suggestions. Verify only current Double Elaboration is held at ordinary boundary; prior ones and other classes are ready. Verify end-of-text releases all and leaves none held. Check input rows are not mutated and missing/invalid timestamps fail explicitly.
- **D:** PASS if partition matches the above truth table; FAIL otherwise. No quality/runtime threshold.
- **C:** Segment IDs are caller-provided monotone integers. The source motivates a next-sentence wait and end-text evaluation but does not specify queue metadata or exact cross-segment scheduling API.
- **U:** Does not implement agenda comparison, fact insertion, parser sentence boundaries, multiple wait durations, or KODIAK behavior.

## Frozen procedure

Add a pure partition helper. A Double Elaboration row must carry integer `created_segment`; all other classes pass to ready. On ordinary boundary, hold only rows whose creation index equals the current index; release older ones. At terminal boundary, release every pending row. This is an explicit operational interpretation of the cited examples, not a recovered original implementation. Run focused boundary fixtures and agenda/pipeline checks.

## Result (2026-12-03)

Implemented as `partition_segment_suggestions` in `experiments/faustus_minimal/agenda.py`; fixtures: `scripts/verify_faustus_segment_agenda_boundary.py`. At an ordinary boundary, the current segment's Double Elaboration remains held, older Double Elaborations release, and other classes are ready. At end of text all pending rows release. Invalid/missing/future segment metadata fails explicitly; input rows are unchanged. Focused boundary, agenda, state, and pipeline fixtures passed. **PASS** for caller-timestamp mechanics only.

The follow-up `evaluate_segment_agenda` coordinator merges pending and new rows by stable ID (new rows refresh stale entries), partitions by boundary, evaluates only ready rows with the state-aware agenda adapter, and preserves full rows for callback-deferred decisions. Terminal leftovers are returned to the caller for Step 6 draining rather than dropped. Fixtures cover ordinary release/hold and terminal deferred retention.

## Resume procedure

Define how parser input pieces map to segment indices and how stable suggestion IDs are assigned. Terminal pending rows still need a class-specific Step 6 resolver; keep that resolver caller-supplied until source-audited.
