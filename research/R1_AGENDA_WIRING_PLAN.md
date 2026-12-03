# R1 marker collision-to-agenda wiring (registered before verification)

Status: **COMPLETED — COMPONENT MECHANICS PASS**. Component wiring fixture only; no semantic benchmark, historical-causation result, or H1/H2/H3 result.

Primary source: Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” DOI [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4), §8.2 and Table 3 (printed pp. 600–601), §10 “Evaluating Suggestions” (printed p. 612). Source PDF SHA-256: `b764cbe6deaf82120c6e19acc61640bf9c9968850166e03976f6fd1c51fb9686`.

## H/T/D/C/U

- **H:** For a hand-built graph containing a single candidate and a competing pair, marker propagation completes before candidate evaluation; the Table 3 proposer preserves distinct marker origins and class labels; caller-supplied typed decision keys group only alternatives for the same reference or relation slot; and all single suggestions are evaluated before groups with competing alternatives.
- **T:** Construct accepted path records directly and through a graph; verify Table 3 proposal labels/provenance; create a reference candidate pair for one reference and verify a different reference gets a separate group; create two fillers for one relation slot and a filler for another slot and check grouping; permute input order and verify all singleton outcomes precede competition-group outcomes. Confirm same-origin pairs do not propose collisions.
- **D:** PASS if candidate labels/provenance survive, same-origin collisions are absent, same-identity alternatives group together, different identities remain separate, and singleton outcomes precede competition groups under permutations. FAIL otherwise. No accuracy or runtime threshold.
- **C:** Hand-authored marker roles, relation slot IDs, and decision keys stand in for KODIAK semantic predicates. Norvig motivates storing referential candidates under each reference and describes elaboration as filling a slot, but the exact internal key format is not specified. This does not establish that class-specific winners are correct.
- **U:** Does not validate semantic matching, automatic decision-key construction, agenda comparison completeness, proposal identity across real paths, duplicate proposal policy, promiscuity, corpus selection, or H1/H2/H3.

## Frozen procedure

Use the existing partial DFA/proposer and agenda interfaces without changing their semantic rules. Add only enough fixture data to exercise the source-described queue/grouping contract. If the current agenda's internal return ordering fails the registered property, report the counterexample and make the smallest ordering adjustment without altering within-tier selection rules. Run `python scripts/verify_faustus_pipeline.py`, `python scripts/verify_faustus_agenda.py`, and the new focused verifier. Preserve hand-authored fixtures and label all conclusions as component mechanics.

## Result (2026-12-03)

Implemented in `scripts/verify_faustus_agenda_wiring.py`. All checks passed: same-origin records do not collide; distinct origins produce Table 3 Reference Resolution candidates while retaining both paths; a singleton agenda item is evaluated before a two-item group with one caller-supplied decision key under both input permutations; both alternatives remain jointly deferred. Existing agenda and pipeline verifiers also passed. No semantic validity, key construction, runtime, or answer metric was measured. **PASS** for the registered mechanics condition only.

Follow-up key-shape fixtures in the same verifier also pass: a typed reference key separates candidates for distinct references, while a typed relation-slot key groups competing fillers for one slot and separates a different slot. The schema (`kind`, `target`, optional `slot`) is a local normalized representation; only the underlying grouping concepts are source-motivated, not the literal key syntax.

## Resume procedure

Automatic derivation of typed keys from semantic representations remains open. Keep reference identity, relation slot identity, and candidate roles caller-supplied until the original KODIAK representation and rules are source-backed. Then select an independently sourced, redistribution-compatible corpus and preregister a representative text sample and m before any corpus cutoff experiment. Do not interpret this mechanics result as complete agenda fidelity.
