# Controlled property-inheritance implementation audit 024

Date: 2026-12-08. Scope: parent-side route-output aggregation and process RSS accounting. This is an author-side implementation/mechanics check, not the required independent source review.

## Finding and change

The integrated orchestrator previously decoded every child prediction, extraction, and timing JSONL into Python dictionaries, accumulated all routes in lists, and then re-serialized the full combined files. The registered output counts can be large enough for this avoidable allocation to affect parent peak RSS and complete-path resource accounting. Amendment 027 froze a streaming correction before code changes.

The runner now byte-streams child JSONL files in 1 MiB blocks directly into combined files, counts newline-delimited records incrementally, and rejects nonempty child files without a terminal newline. Child route files remain preserved; independent replayers continue to validate combined JSONL contents. End-of-run process accounting now records parent `RUSAGE_SELF` peak RSS, waited-child `RUSAGE_CHILDREN` peak RSS, and their conservative sum. The sum is an upper bound under sequential child execution, not a directly sampled simultaneous process-tree peak.

## Validation result

`python -m py_compile scripts/run_controlled_property_inheritance.py scripts/mechanics_controlled_property_streaming.py` passed. The data-free mechanics runner reports `PASS_MECHANICS_ONLY` on six cases: canonical output byte parity, exact row counts, empty child file handling, unterminated line rejection, bounded allocation on a generated 12,583,176-byte / 47,128-row fixture, and RSS-field arithmetic. The 12 MiB-target fixture used 2,106,582 bytes of traced Python allocation during aggregation. Details and reproduction command are in [`results/controlled_property_streaming_aggregation_mechanics_20261208_r1/`](../results/controlled_property_streaming_aggregation_mechanics_20261208_r1/README.md).

## Limits and next step

This only measures the streaming helper on synthetic JSONL. It does not invoke the integrated runner, consume registered worlds, load model assets, or measure full-route RSS or wall/CPU time. It does not establish H1/H2/H3. The integrated runner remains `IMPLEMENTED_NOT_RUN`; the exact-commit second-person source audit and complete temporary resource gate are still prerequisites before registered development data. Next: obtain/complete source review on the final code commit, then run the temporary full-path resource gate only after that review passes.
