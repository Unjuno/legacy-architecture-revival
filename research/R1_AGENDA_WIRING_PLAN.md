# R1 marker collision-to-agenda wiring (registered before verification)

Status: **COMPLETED — COMPONENT MECHANICS PASS**. Component wiring fixture only; no semantic benchmark, historical-causation result, or H1/H2/H3 result.

Primary source: Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” DOI [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4), §8.2 and Table 3 (printed pp. 600–601), §10 “Evaluating Suggestions” (printed p. 612). Source PDF SHA-256: `b764cbe6deaf82120c6e19acc61640bf9c9968850166e03976f6fd1c51fb9686`.

## H/T/D/C/U

- **H:** For a hand-built graph containing a single candidate and a competing pair, marker propagation completes before candidate evaluation; the Table 3 proposer preserves distinct marker origins and class labels; agenda wiring sends both candidates into the same competition group; and all single suggestions are evaluated before groups with competing alternatives.
- **T:** Construct accepted path records directly and through a graph; verify Table 3 proposal labels/provenance; send a single candidate and two candidates sharing a decision key through the agenda; permute input order and check only the registered ordering property (all single outcomes precede competing-group outcomes), while allowing within-tier order to remain an implementation detail. Confirm same-origin pairs do not propose collisions.
- **D:** PASS if candidate labels/provenance survive, same-origin collisions are absent, the competing candidates are evaluated together by shared key, and single-suggestion results precede competing-group results for both input permutations. FAIL otherwise. No accuracy or runtime threshold.
- **C:** Hand-authored records and decision keys stand in for KODIAK semantic predicates. A shared decision key is caller-supplied. This does not establish that class-specific winners are correct.
- **U:** Does not validate semantic matching, agenda comparison completeness, proposal identity across real paths, duplicate proposal policy, promiscuity, corpus selection, or H1/H2/H3.

## Frozen procedure

Use the existing partial DFA/proposer and agenda interfaces without changing their semantic rules. Add only enough fixture data to exercise the source-described queue/grouping contract. If the current agenda's internal return ordering fails the registered property, report the counterexample and make the smallest ordering adjustment without altering within-tier selection rules. Run `python scripts/verify_faustus_pipeline.py`, `python scripts/verify_faustus_agenda.py`, and the new focused verifier. Preserve hand-authored fixtures and label all conclusions as component mechanics.

## Result (2026-12-03)

Implemented in `scripts/verify_faustus_agenda_wiring.py`. All checks passed: same-origin records do not collide; distinct origins produce Table 3 Reference Resolution candidates while retaining both paths; a singleton agenda item is evaluated before a two-item group with one caller-supplied decision key under both input permutations; both alternatives remain jointly deferred. Existing agenda and pipeline verifiers also passed. No semantic validity, key construction, runtime, or answer metric was measured. **PASS** for the registered mechanics condition only.

## Resume procedure

Next, audit and document how real FAUSTUS/KODIAK suggestion identities and decision keys are formed from concept, slot, relation, and reference roles. Keep those inputs caller-supplied until source-backed and fixture-checked. Then select an independently sourced, redistribution-compatible corpus and preregister a representative text sample and m before any corpus cutoff experiment. Do not interpret this mechanics result as complete agenda fidelity.
