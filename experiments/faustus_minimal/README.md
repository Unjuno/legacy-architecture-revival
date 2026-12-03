# Partial FAUSTUS path recognizer

Implements the combined nine-state DFA in Figure 8 (printed page 601) for the five 1989 Table 2 path-half languages and proposes inference class labels for the Table 3 path-pair combinations. Each marker retains its origin and predecessor path. This is a partial mechanical implementation, not a complete FAUSTUS/KODIAK recreation.

Run the deterministic hand-built fixtures from repository root:

```bash
python scripts/verify_faustus_minimal.py
```

The fixtures cover all five path halves with `D*` repeated zero, one, and two times, and all five unique Table 3 pairings (the Elaboration+Filler pair proposes both Concretion classes) in both marker orders. They also exhaustively compare the DFA with independent Table 2 pattern matchers for every word of length 0–7 over eight directed link labels, and test basic deleted-link deviations, an irrelevant-link dead-end, and reconvergent marker bookkeeping. The bounded enumeration is a regression check, not a proof for unbounded strings or independent validation of the source transcription. They do not test class-specific acceptance or complete KODIAK property-list behavior. A collision candidate is a suggestion, never an accepted inference.

The verifier also includes a reconvergent-path fixture: a marker reaches the same accepted Elaboration state by two routes while a second marker reaches a compatible Ref state; the cross-marker Elaboration proposal is retained. It now verifies that Table 3 filtering checks only compatible path-property groups (10 possible all-pairs vs. 3 compatible pairs in the fixture). Figure 8 was visually transcribed from a rendered copy of the author-hosted PDF after text extraction failed. The verifier asserts its exact transition map.

The source-explicit §8.3 antipromiscuity gate is implemented separately in `antipromiscuity.py`. It takes concept promiscuity and marker-origin reference roles as caller inputs, runs after proposals are formed, and returns eligible, suppressed, and unspecified suggestions. Run `python scripts/verify_faustus_antipromiscuity.py` for the registered cases. This is a mechanics pass only: other promiscuous inference classes remain `UNSPECIFIED`; the dynamic top-m selection and representative-sample procedure are not implemented.

`combined_dfa_audit.py` compares this recognizer with five disjoint path-specific DFAs on identical synthetic graph inputs. It tests accepted property sets and Table 3 candidate equivalence, then records state expansions/edge attempts. It excludes semantic validation, agenda cost, and antipromiscuity behavior; see [the registered experiment plan](../../research/R1_COMBINED_DFA_AUDIT_PLAN.md).

For a component-to-component check, run:

```bash
python scripts/verify_faustus_pipeline.py
```

This sends hand-authored Elaboration+Ref and Elaboration+Elaboration graph paths through the DFA, Table 3 proposer, and agenda policy. The first produces a suggestion and is accepted under an explicitly supplied valid predicate. The second is deferred, then rejected when a later explicit filler is supplied. Agenda fixtures also check View Application's caller-supplied violation-repair precondition and ensure unresolved Concretion/Relation Concretion competition defers. This tests wiring and declared partial rules only; it is not a natural-language or semantic-knowledge benchmark.
