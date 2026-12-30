# R1 accepted-fact store mechanics (registered before verification)

Status: **COMPLETED — CALLER-ID STORAGE MECHANICS PASS**. Caller-ID storage mechanics only; no KODIAK representation or semantic result.

Primary source: Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” DOI [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4). The running story on printed pp. 576–577 calls a Double Elaboration suggestion redundant after both component inferences have already been adopted. Section 11, printed p. 613, distinguishes possible-candidate filtering from agenda-time checking against all known relations.

## H/T/D/C/U

- **H:** An accepted-fact store keyed by caller-supplied stable fact IDs can apply accepted agenda outputs idempotently, report already-present facts as redundant, and leave contradiction decisions to a separate caller predicate over the updated known-fact set.
- **T:** Apply accepted fact IDs in sequence, including a duplicate; verify the duplicate does not increase store size and is reported `REDUNDANT`. Apply rejected/deferred rows and verify no mutation. Supply a contradiction callback that checks a toy incompatible fact pair, then verify the store transaction rejects that candidate without adding it. Check that the same candidate can be applied after the incompatible fact is removed from the fixture state.
- **D:** PASS if inserts are idempotent; rejected/deferred outputs never mutate state; caller-reported contradictions are not inserted; and no contradiction semantics are inferred without the callback. FAIL otherwise. No performance threshold.
- **C:** Stable IDs and the toy contradiction relation are fixture inputs. They do not reconstruct KODIAK entity/link identity, truth maintenance, or retraction semantics.
- **U:** Does not implement a semantic graph, automatic duplicate detection, full relation unification, agenda ranking, or H1/H2/H3.

## Frozen procedure

Add a tiny explicit fact-store helper that accepts an accepted candidate and caller-supplied `fact_id`; return `ADDED` or `REDUNDANT`. Keep `REJECTED`/`DEFERRED` rows out of insertion. A separate transaction helper may ask a caller predicate whether a proposed fact contradicts current known facts and return `CONTRADICTED` without mutation. Do not claim that this ID scheme or contradiction predicate is FAUSTUS/KODIAK. Run focused fixtures and existing agenda state/filter/pipeline verifiers.

## Result (2026-12-03)

Implemented in `experiments/faustus_minimal/fact_store.py`; fixtures: `scripts/verify_faustus_fact_store.py`. Duplicate stable IDs return `REDUNDANT` without changing set size. Rejected/deferred outcomes do not mutate state. A caller-supplied contradiction predicate receives an immutable known-fact snapshot; a contradiction returns `CONTRADICTED` without insertion, and the same candidate is insertable when the fixture state no longer contains its incompatible fact. The fact-store, candidate-filter, agenda-state, agenda, and pipeline verifiers passed; `git diff --check` and byte-compilation passed. **PASS** for caller-ID mechanics only.

## Resume procedure

Before connecting this store to a learned or extracted semantic graph, define stable fact identity, relation argument normalization, duplicate equivalence, contradictory relation semantics, and any retraction/truth-maintenance behavior. Tie those rules to a primary source or label them as explicit approximations. Keep the present set-based helper as a mechanics fixture only.
