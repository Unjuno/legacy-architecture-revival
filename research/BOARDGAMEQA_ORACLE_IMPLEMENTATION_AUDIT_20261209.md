# BoardgameQA ground oracle implementation audit — 2026-12-09

Status: **`PASS_MECHANICS_ONLY`; PAPER-DERIVED PROTOTYPE; EXACT DATASET SEMANTICS UNRESOLVED.** No benchmark payload was accessed.

## H / T / D / C / U

- **H:** Positive finite-ground closures for Maher et al. `DL(∂_{||})` can be implemented as a small transparent fixed-point routine and reproduce authored hand-calculated examples.
- **T:** Compute definite closure `Δ`, support closure `λ`, and defeasible closure `∂_{||}` directly from Section 4's positive inference conditions. Attempt001 compared nine fixtures; attempt002 adds a defeater case and compares 11 fixture decisions. Separately compare final fixture outcomes against Silkie's related variant implementation.
- **D:** Pass mechanics if all closure triples and labels match the hand-written fixture table and the run is reproducible from committed source. This is not a formal proof or external semantic validation.
- **C:** Code and expected closures were written from the same reading of the paper; subtle scope errors could be shared. Silkie implements a related Billington logic, not demonstrated exact Maher equivalence. BoardgameQA describes its solver only as “based on” Maher et al.
- **U:** Negative proof tags are omitted, existential quantifier conversion is only manually represented by ground expansion, the only defeater fixture is self-authored, and exact dataset grounding/label adapter remains unknown. A related Silkie run disagrees on the defeater fixture; its cause is unresolved. Runtime/space scalability and all H1/H2/H3 criteria are unmeasured.

## Prototype

[`experiments/boardgameqa_dl_parallel/oracle.py`](../experiments/boardgameqa_dl_parallel/oracle.py) accepts facts, already-ground strict/defeasible/defeater rules, and an acyclic direct superiority relation. It computes:

1. `Δ` by a least fixed point over facts and strict rules.
2. `λ` by a least fixed point over `Δ` plus strict/defeasible rules whose complement is not in `Δ`.
3. `∂_{||}` by a least fixed point seeded with `Δ`, using `λ` to determine whether each opponent can remain active and allowing a different applicable pro rule to defeat each opponent (team defeat).

The oracle rejects non-ground `?variable` arguments, unknown rule kinds, duplicate rule IDs and cyclic/unknown priority edges. It does not ground variables itself. F7's finite-domain translation is explicit in the fixtures, so it cannot be confused with generic first-order support.

## Result

The [attempt001 fixture audit](../results/boardgameqa_dl_parallel_oracle_20261209_attempt001/README.md) reports `PASS_MECHANICS_ONLY`: 9/9 hand-written closure triples and final labels match. The additive [attempt002](../results/boardgameqa_dl_parallel_oracle_20261209_attempt002/README.md) reports 11/11 after adding defeater queries; iteration counts are retained in raw JSON. No benchmark examples were used. F1–F7 matched final outcomes in Silkie attempts 002/003; the F8 Silkie attempt004 disagreement shows that related-engine agreement does not extend to this defeater case. Neither result is an exact independent `DL(∂_{||})` closure comparison.

## Next

Review each inference condition directly against the primary paper's appendix/proofs; independently explain the F8 disagreement before relying on any related engine, and add fixtures for contradictory strict closure, superiority chains, conjunction, cycles and invalid priority inputs. Establish whether BoardgameQA's generator maps all three labels to the stated proof relation and how its existential body template is grounded. Only after those gates should a source-pinned dataset schema be considered. Overall objective remains **ACTIVE / NOT COMPLETE**.
