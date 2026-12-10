# BoardgameQA ground oracle implementation audit — 2026-12-09

Status: **`PASS_MECHANICS_ONLY`; DIRECT AND c1–c8/CLINGO FIXTURE ROUTES AGREE ON SELECTED CASES; EXACT DATASET SEMANTICS UNRESOLVED.** No benchmark payload was accessed.

## H / T / D / C / U

- **H:** Positive finite-ground closures for Maher et al. `DL(∂_{||})` can be implemented as a small transparent fixed-point routine and reproduce authored hand-calculated examples.
- **T:** Compute definite closure `Δ`, support closure `λ`, and defeasible closure `∂_{||}` directly from Section 4's positive inference conditions. Attempt001 compared nine fixtures; attempt002 adds defeater queries and compares 11 decisions. Later c1–c8/clingo attempts add a separate execution route and preregistered F9/F10 boundary cases.
- **D:** Pass mechanics if all closure triples and labels match the hand-written fixture table and the run is reproducible from committed source. This is not a formal proof or external semantic validation.
- **C:** Code and expected closures were written from the same reading of the paper; subtle scope errors could be shared. Silkie implements a related Billington logic, not demonstrated exact Maher equivalence. BoardgameQA describes its solver only as “based on” Maher et al.
- **U:** Negative proof tags are omitted, existential quantifier conversion is only manually represented by ground expansion, all fixtures are self-authored, and exact dataset grounding/label adapter remains unknown. The original Silkie discrepancy has a supported source-index explanation under a temporary mutation, not an upstream fix. Runtime/space scalability and all H1/H2/H3 criteria are unmeasured.

## Prototype

[`experiments/boardgameqa_dl_parallel/oracle.py`](../experiments/boardgameqa_dl_parallel/oracle.py) accepts facts, already-ground strict/defeasible/defeater rules, and an acyclic direct superiority relation. It computes:

1. `Δ` by a least fixed point over facts and strict rules.
2. `λ` by a least fixed point over `Δ` plus strict/defeasible rules whose complement is not in `Δ`.
3. `∂_{||}` by a least fixed point seeded with `Δ`, using `λ` to determine whether each opponent can remain active and allowing a different applicable pro rule to defeat each opponent (team defeat).

The oracle rejects non-ground `?variable` arguments, unknown rule kinds, duplicate rule IDs and cyclic/unknown priority edges. It does not ground variables itself. F7's finite-domain translation is explicit in the fixtures, so it cannot be confused with generic first-order support.

## Result

The [attempt001 fixture audit](../results/boardgameqa_dl_parallel_oracle_20261209_attempt001/README.md) reports `PASS_MECHANICS_ONLY`: 9/9 hand-written closure triples and final labels match. The additive [attempt002](../results/boardgameqa_dl_parallel_oracle_20261209_attempt002/README.md) reports 11/11 after adding defeater queries. A distinct c1–c8/clingo route matched all nine theories and 11 labels in [Datalog attempt002](../results/boardgameqa_datalog_clingo_20261209_attempt002/README.md); the preregistered [F9/F10 extension](../results/boardgameqa_datalog_clingo_20261209_attempt003/README.md) also passed. No benchmark examples were used. Silkie's original F8 disagreement remains preserved; a temporary source-index mutation explains it narrowly, without establishing upstream intent.

## Next

Obtain independent review of the direct and c1–c8 encodings and establish whether BoardgameQA's generator maps all three labels to the stated proof relation and how its existential body template is grounded. The official paper/public repository screen did not locate a solver source link; the ZIP remains unopened. Only after those gates should a source-pinned dataset schema or benchmark payload be considered. Overall objective remains **ACTIVE / NOT COMPLETE**.
