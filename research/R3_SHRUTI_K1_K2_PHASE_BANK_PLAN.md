# SHRUTI query entity phases (`k1`) × predicate banks (`k2`)

Status: preregistered 2026-12-04, before implementation or output inspection. This is a finite semantic diagnostic, not a SHRUTI reproduction or performance comparison.

## Source basis

Shastri, “A Computational Model of Tractable Reasoning Taking Inspiration from Cognition,” IJCAI-93, §§3.1 and 4.1, pp. 204–205, https://ijcai.org/proceedings/1993/0029.pdf. The paper distinguishes `|I|`/`k1`, distinct query entities, from `k2`, active predicate instantiations; it discusses cross-talk as query entity count grows and a small per-predicate dynamic-instantiation capacity. Mani & Shastri (1992), https://escholarship.org/content/qt05p5532d/qt05p5532d.pdf, §§3 and 6, describes predicate banks, duplicate collapse, capacity overflow, and multi-antecedent matching. These source descriptions motivate but do not validate this finite model.

## H/T/D/C/U

- **H:** An integer phase assignment injective over the query's distinct entities preserves identity in the model for every `k1` within the phase domain. Independently, `k2`-bounded per-predicate banks agree with unbounded symbolic closure exactly when no required active predicate population exceeds `k2`; where it does, all discrepancies are attributable to recorded overflow under the frozen insertion order.
- **T:** Project-authored positive unary/binary Horn theories with fixed seeds `{13, 29, 47, 71, 101}`, `k1 ∈ {2,4,6}`, `k2 ∈ {1,2,3,4,6}`, query size matched to k1, and chains that preserve every entity plus controlled duplicate firings. Run bounded bank semantics using integer entity phases and compare all query answers and event ledgers with (a) an independent unbounded relational closure and (b) an independently implemented bounded symbolic oracle. Record phase collisions, peak active distinct entities by predicate, ignored activations, proof witnesses, and work counts. 75 cells total. No timing gate.
- **D:** `PHASE_IDENTITY_PASS` if all query entity phases are injective and phase-coded bindings equal symbolic tuples; `BANK_SEMANTICS_PASS` if every bounded answer/event matches the independent bounded oracle; capacity explanation passes only if every bounded-vs-unbounded answer discrepancy has a saved witness showing a necessary ignored activation. Any mismatch is FAIL; missing causal witness is UNCERTAIN. These are separate gates.
- **C:** Synthetic generated data and simplified positive Horn rules; phase labels stand in for synchrony, and FIFO insertion stands in for bank arbitration. The finite model omits oscillations, argument-position neuron wiring, asynchronous distributed execution, inhibition, and natural-language compilation. The causal condition is evaluated only for the generated theories, not asserted generally.
- **U:** No learned representations, natural task, hardware, power, latency/throughput advantage, H1/H2/H3, or historical-failure proof. A pass only qualifies the finite semantic scaffold for a broader query workload.

## Frozen mechanics

Each theory contains distinct entities `e0..e(k1-1)`, unary predicates and binary `edge` relations. Query phases are assigned in entity order and must be unique. A controlled rule copies each `seed(e)` activation to `answer(e)`; a second rule derives `answer(y)` from `edge(x,y) ∧ seed(x)`. Duplicate derivations collapse to one `(predicate, binding)` activation. Bank allocation is deterministic FIFO; once a predicate contains `k2` distinct bindings, later unique bindings are ignored and logged with rule/source witness. Query set includes every ground `answer(e)` and selected ground `seed(e)` query. Unbounded and bounded engines use separately written implementations. All inputs, predictions, ledgers, checksums, environment and commit are archived. No outputs have been inspected at preregistration.

This diagnostic must not be interpreted as the neural phase marker's biological fidelity or as a speed test. If it passes, next add argument-position bindings and compare a full query workload with optimized relational and marker/bank implementations, including preparation and execution costs.

## Runner correction before archived execution

The first frozen runner commit `97807171b71e1ed3ebeb0a22dadba6eb463d3c08` stopped before writing cell outputs: its report formatter attempted to decode symbolic bindings as phase IDs. No result archive was produced and no experimental outcomes were inspected. Preserve this implementation failure in the Git history. Correct the formatter, freeze a new runner commit, and run into a new archive path (`..._r2`); do not reuse the failed path. No hypothesis or acceptance criterion changes.

The r2 archive was generated, then its independent verifier exposed a runner answer-lookup bug: symbolic one-argument bank entries are tuples, but the output code tested membership using a bare string. The verifier recorded failures across cells. Preserve r2 and its audit unchanged as an implementation failure; correct the lookup, freeze a new source commit, and run into `..._r3`. No results from r3 have been inspected at amendment time, and the registered gate is unchanged.

The first r3 audit matched phase maps, bounded answers, and all loss witnesses, but failed ignored-event comparisons because the verifier encoded fact provenance as a tuple while the runner stores `{"source":"fact"}`. Preserve this audit attempt. Correct the independent reference serialization, save the rerun audit as `verification_final.json`, and keep the initial attempt as `verification_attempt1.json`; no execution rows or hypotheses change.
