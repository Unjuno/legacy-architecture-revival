# Partial FAUSTUS path recognizer

Implements the combined nine-state DFA in Figure 8 (printed page 601) for the five 1989 Table 2 path-half languages and proposes inference class labels for the Table 3 path-pair combinations. Each marker retains its origin and predecessor path. This is a partial mechanical implementation, not a complete FAUSTUS/KODIAK recreation.

Run the deterministic hand-built fixtures from repository root:

```bash
python scripts/verify_faustus_minimal.py
```

The fixtures cover all five path halves with `D*` repeated zero, one, and two times, and all five unique Table 3 pairings (the Elaboration+Filler pair proposes both Concretion classes) in both marker orders. They also exhaustively compare the DFA with independent Table 2 pattern matchers for every word of length 0–7 over eight directed link labels, and test basic deleted-link deviations, an irrelevant-link dead-end, and reconvergent marker bookkeeping. The bounded enumeration is a regression check, not a proof for unbounded strings or independent validation of the source transcription. They do not test class-specific acceptance or complete KODIAK property-list behavior. A collision candidate is a suggestion, never an accepted inference.

The verifier also includes a reconvergent-path fixture: a marker reaches the same accepted Elaboration state by two routes while a second marker reaches a compatible Ref state; the cross-marker Elaboration proposal is retained. It now verifies that Table 3 filtering checks only compatible path-property groups (10 possible all-pairs vs. 3 compatible pairs in the fixture). Figure 8 was visually transcribed from a rendered copy of the author-hosted PDF after text extraction failed. The verifier asserts its exact transition map.

The §8.3 antipromiscuity utilities are implemented separately in `antipromiscuity.py`. The eligibility gate takes concept promiscuity and marker-origin reference roles as caller inputs, runs after proposals are formed, and returns eligible, suppressed, and unspecified suggestions. `select_top_m_promiscuous` deterministically ranks caller-provided counts; equal-count ties use ascending string form of concept ID as a documented local convention. Run `python scripts/verify_faustus_antipromiscuity.py` for both mechanics fixtures. This does not select representative texts or m, accumulate counts from a corpus, or specify unenumerated class rules; those remain research questions.

`combined_dfa_audit.py` compares this recognizer with five disjoint path-specific DFAs on identical synthetic graph inputs. It tests accepted property sets and Table 3 candidate equivalence, then records state expansions/edge attempts. It excludes semantic validation, agenda cost, and antipromiscuity behavior; see [the registered experiment plan](../../research/R1_COMBINED_DFA_AUDIT_PLAN.md).

For a component-to-component check, run:

```bash
python scripts/verify_faustus_pipeline.py
```

This sends hand-authored Elaboration+Ref and Elaboration+Elaboration graph paths through the DFA, Table 3 proposer, and agenda policy. The first produces a suggestion and is accepted under an explicitly supplied valid predicate. The second is deferred, then rejected when a later explicit filler is supplied. Agenda fixtures also check View Application's caller-supplied violation-repair precondition for both singleton and competing candidates, and ensure unresolved Concretion/Relation Concretion competition defers. This tests wiring and declared partial rules only; it is not a natural-language or semantic-knowledge benchmark.

Run `python scripts/verify_faustus_agenda_wiring.py` for the registered Table 3-to-agenda wiring fixtures. It checks same-origin filtering, path provenance, reference and relation-slot grouping under caller-supplied typed keys, and singles-first evaluation. The literal key encoding is local; the fixture does not reconstruct how KODIAK derives reference/slot identities or validate semantic winners.

`python scripts/verify_faustus_agenda_state.py` checks the optional `evaluate_agenda_with_state` callback adapter: singleton resolver outcomes can update caller state before competitor groups run, and rejected/deferred candidates do not become facts in the fixture. This is state-plumbing only; the class-specific assertion policy is not reconstructed.

The state verifier also compares mirrored partial outcomes with `evaluate_agenda`, checks that callback and returned-row ordering agree, and verifies held Double Elaboration rows do not enter state. These are interface mechanics checks, not semantic parity with FAUSTUS.

The source-motivated proposal possibility filter is in `candidate_filter.py`; run `python scripts/verify_faustus_candidate_filter.py`. It removes only caller-proven impossible candidates. Possible and unknown candidates remain separate buckets for later agenda checking; neither is itself an acceptance decision. The predicate is not a reconstructed KODIAK disjointness checker.

`fact_store.py` provides caller-ID, set-based accepted-fact storage; run `python scripts/verify_faustus_fact_store.py`. It makes insertion idempotent and keeps contradiction checks in a separate caller callback over an immutable known-fact snapshot. It does not define KODIAK fact identity, semantic contradiction, or truth maintenance; see the registered mechanics plan in `research/R1_ACCEPTED_FACT_STORE_PLAN.md`.

The same module's `double_elaboration_is_redundant` helper returns true only when both caller-supplied component fact IDs are already accepted. It is a pure diagnostic and does not automatically discard suggestions; see `research/R1_DOUBLE_ELABORATION_REDUNDANCY_PLAN.md`.

`segment_runner.py` runs marker propagation on a graph built for one text segment from a caller-supplied accepted-fact snapshot. Run `python scripts/verify_faustus_segment_runner.py` for the synthetic two-segment wiring fixture. Fact-to-link compilation, cross-sentence marker lifetime, and pending agenda handling remain unimplemented; see `research/R1_SEGMENT_LOOP_PLAN.md`.

Run `python scripts/verify_faustus_end_of_text.py` for the callback-driven Step 6 queue mechanics. Finite cascades drain; unchanged deferred work stops as `NO_PROGRESS`; runaway generated work stops at `MAX_ROUNDS`, with remaining items returned. Stop guards are implementation conventions, and no class-specific terminal evaluation policy is implied.

Deferred result rows are requeued automatically by stable ID, preventing a callback omission from silently dropping pending work.

Generated rows override stale deferred rows with the same ID; no-progress detection compares row content, not IDs alone. Callbacks must keep IDs stable for refreshed suggestions and use new IDs for distinct suggestions.

`partition_segment_suggestions` checks ordinary versus terminal boundaries for Double Elaboration candidates with caller-supplied segment indices. Run `python scripts/verify_faustus_segment_agenda_boundary.py`; this does not implement parser segmentation or agenda decisions.

`evaluate_segment_agenda` connects the partition to the state-aware resolver and returns unresolved full suggestion rows for later terminal draining. Its callback decisions remain caller supplied.
