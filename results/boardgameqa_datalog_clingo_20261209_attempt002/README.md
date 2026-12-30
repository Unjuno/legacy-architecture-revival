# Maher c1–c8 / clingo fixture cross-check — attempt 002

Status: **`PASS_HIERARCHICAL_C1_C8_CROSSCHECK`; AUTHORED FIXTURES ONLY.** This is an independent execution route for the formal rule encoding, not a BoardgameQA benchmark evaluation or efficiency result.

## H / T / D / C / U

- **H:** Maher (2021/2023) `DL(∂||)` clauses c1–c8, specialized to the authored finite-ground theories, produce the same `Δ`, `λ`, and `∂||` conclusions as the project's direct closure prototype.
- **T:** Ground the rules of nine authored theories into the c1–c8 metaprogram and execute them with clingo 5.8.0. Check each input's predicate dependency graph for acyclicity, check each resulting ground ASP program for a valid atom-level stratification, require exactly one stable model, compare all three closures to the direct prototype, and check 11 query labels against fixture expectations.
- **D:** Pass only if all nine inputs are acyclic, each generated program is stratified, each yields one stable model, all three closures agree, and all query labels agree. Stable-model and well-founded semantics coincide on stratified normal programs, so the checked model is an exact WFS result for these fixture encodings.
- **C:** The ASP translation may still contain a shared transcription error; the direct prototype and expected labels are not fully independent human formal reviews. Clingo executes stable semantics, so the argument depends on stratification being established for these inputs. This does not establish BoardgameQA generator/label correspondence.
- **U:** Nine small authored theories only; no general input parser, nonground theory, benchmark data, runtime/space measurements, or H1/H2/H3 evaluation. Cumulative priority chains, strict conflicts, and cyclic theories are not covered.

## Result

All **9/9** theories passed the input acyclicity and generated-program stratification checks and had exactly one stable model. All three closures matched the direct prototype for every theory. All **11/11** query labels matched fixture expectations, including F8 UNKNOWN/UNKNOWN for the defeater case. The resulting status is `PASS_HIERARCHICAL_C1_C8_CROSSCHECK`.

This is stronger than the earlier direct-code self-check because the formal clauses were executed by a separate ASP engine, and the generated programs were checked directly for stratification. It is not a full independent proof: the specialized program and finite fixture set were hand-authored, and exact BoardgameQA solver correspondence remains unresolved. No dataset payload was accessed.

## Formal source and provenance

Maher, “Defeasible Reasoning via Datalog¬,” *Theory and Practice of Logic Programming* 23(5), 986–1028, DOI [10.1017/S1471068421000387](https://doi.org/10.1017/S1471068421000387), [arXiv:2106.10946](https://arxiv.org/abs/2106.10946): §5 clauses c1–c8; §7 Theorem 19; §8 Theorem 21. The raw report includes the generated ASP program for each case, closures, model counts, and query results.

- Python 3.12.14.
- clingo 5.8.0, MIT; cffi 2.1.1; pycparser 3.12. Installed in `/tmp/legacy_revival_clingo_5_8_0`; no project dependency file changed.
- Attempt001's model-handle harness crash is preserved separately and is not counted as a semantic outcome.

Reproduce (after installing the pinned dependency versions in a local target directory):

```bash
python -m pip install --target /tmp/legacy_revival_clingo_5_8_0 \
  'clingo==5.8.0' 'cffi==2.1.1' 'pycparser==3.12'
PYTHONPATH=/tmp/legacy_revival_clingo_5_8_0 python scripts/check_boardgameqa_datalog_clingo_fixtures.py \
  --clingo-path /tmp/legacy_revival_clingo_5_8_0 \
  --output /tmp/boardgameqa_datalog_clingo.json
```

Implementation: [fixture runner](../../scripts/check_boardgameqa_datalog_clingo_fixtures.py). Raw output and generated programs: [observed.json](observed.json). Hashes: [SHA256SUMS](SHA256SUMS).
