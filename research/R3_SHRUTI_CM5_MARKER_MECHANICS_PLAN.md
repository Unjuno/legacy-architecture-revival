# SHRUTI-CM5 marker-frontier mechanics screen

Status: preregistered before implementation on 2026-12-04. This is a synthetic mechanics screen of a deliberately restricted subset described in Mani & Shastri (1994), not a reproduction of the CM-5 software or a test of SHRUTI's full circuit semantics.

## Historical basis and scope

The 1994 report says SHRUTI-CM5 represented synchrony phases as integer markers, partitioned knowledge structures across processors, maintained local activation frontiers, and propagated activation with asynchronous active messages. Processor barriers were used only as a bounded fallback. It explicitly avoided simulating every oscillation by synchronizing processors. The original code and full report PDF are not currently available in this workspace, so this screen reconstructs only a simple reasoning core from the indexed primary-source description.

Supported subset: finite ground facts; positive, single-antecedent Horn rules with unary or binary predicates; variable reuse/permutation in rule arguments; ground yes/no queries; bounded proof depth; integer phase markers assigned to entities; deterministic predicate-owner partitions simulated on one host. Not implemented: actual network messages or concurrency, oscillatory units, multiple-instantiation switch, type hierarchy, quantified/existential facts, multi-antecedent rules, special inhibition, actual CM-5 processor/runtime semantics.

## H/T/D/C/U

- **H:** For this subset, a report-inspired integer-marker frontier reasoner returns the same yes/no answer as an independent least-fixed-point Horn closure for every registered query, independent of the simulated predicate partition count.
- **T:** Generate project-authored random relational theories from fixed seeds `{101, 202, 303}` with 8 entities, 24 binary/unary predicates, positive ground facts, and variable-bearing one-premise rules. Reserve unary predicates u0–u6 for a controlled proof chain of depths 0–6; generate random facts/rules only over u7 and binary predicates. Enumerate all 1,088 ground unary and binary queries over the eight entities. Run the marker-frontier reasoner with simulated partition counts `{1,2,4}` and maximum proof depth 6. The separate oracle computes a bottom-up least fixed point by repeated relational rule application, without using the frontier implementation. Archive raw theories, queries, answers, marker messages, counts, hashes and runtime environment.
- **D:** Mechanics PASS if all answers at depths ≤6 match the independent closure oracle for all seeds and simulated partitions, with a trace-verifier-confirmed invariant that a state key is expanded at most once at a given or worse remaining-depth budget; candidate generation may revisit a key, but every such pruning event must be separately counted. The frontier engine must terminate within the finite registered depth bound. Any mismatch is FAIL; resource/time observations are descriptive and have no acceptance threshold. This result cannot be called a SHRUTI-CM5 reproduction or performance result.
- **C:** The generator is project-authored rather than the paper's random-KB generator. Simulated partitions only route messages within one process. The supported rule subset avoids the difficult multiple-antecedent joins and multiple-instantiation circuit. The oracle and frontier system share the same formal task and finite KB, but use different inference direction/algorithm.
- **U:** Synthetic only; no natural language, learned representation, external teacher, benchmark comparison, H1/H2/H3 claim, neural activity, actual distributed execution, or historical-causation test. The primary-source report's large random KB results remain unreplicated.

## Reproducibility boundary

Freeze the plan and runner before execution. Use Python standard library only and fixed seeds. Store every generated input/query and every prediction, including failures, plus commit SHA, environment, runtime and checksums. Any future performance study must first expand semantic coverage and use a real parallel backend or clearly label a single-host simulation; report KB preprocessing and query execution costs separately.

## Pre-run coverage amendment (2026-12-04)

Before implementation, replace the random query sample with exhaustive enumeration of all ground unary and binary queries over the eight generated entities (1,088 queries per theory). Reserve unary predicates `u0`–`u6` for a controlled chain `u0(e0) → u1(e0) → … → u6(e0)` so proof depths 0–6 are guaranteed; random facts/rules are generated only in the remaining unary predicate and the binary predicates. This increases finite query coverage and ensures the registered depth boundary is exercised. Seeds, max depth, partition counts, answer-parity rule, and claim limits are unchanged. No outputs or predictions have been inspected.


## Independent trace-audit addendum (2026-12-04)

Before writing or running a verifier, audit the preserved `query_results.jsonl` from run `shruti_cm5_marker_mechanics_20261204_r1`. For each query trace, independently replay the backward frontier from its query state and reconstruct candidate generation, expansion, and pruning. The invariant is: a state key is expanded at most once at a given or worse remaining-depth budget; a revisit with strictly more remaining depth may be expanded because it improves the search bound. Candidate prunes are allowed and reported separately. Verify marker phases, rule antecedent/consequent unification, depth bounds, and final fact witness against the archived KB; independently recompute oracle parity and aggregate counts.

H: every archived query execution obeys the invariant and each archived answer equals the independent bounded closure. T: implement a separate standard-library trace verifier which does not import the runner, then run it only on the existing immutable archive and record checksum verification, per-query failures, counts, and environment. D: `TRACE_AUDIT_PASS` only if all 9,792 traces and answers validate and all raw archive hashes match; otherwise `TRACE_AUDIT_FAIL` with counterexamples. This audits the archived run, not a new performance experiment; no H1/H2/H3 or architecture-speed claim. C: the verifier shares the written protocol and theory format, and this reconstructed subset is still narrower than SHRUTI-CM5. U: no original simulator, source code, or CM-5 hardware; audit cannot establish historical causation or runtime advantage.


## Trace-audit execution record (2026-12-04)

The independently implemented verifier `scripts/verify_shruti_marker_trace.py` was frozen after this addendum and run on the original immutable archive. Result: **TRACE_AUDIT_PASS**; 9,792 unique rows; 0 trace, event-count, invariant, marker, oracle, answer-witness, or parity failures; all four archive hashes match. Reproduce with `python scripts/verify_shruti_marker_trace.py`. This resolves the ambiguity for the archived run's restricted mechanics gate only. It does not establish H1/H2/H3, CM-5 performance, full SHRUTI semantics, or historical causation. The initial runner summary, temporary UNCERTAIN assessment and corrective audit remain documented in the result report; no raw run file was altered.
