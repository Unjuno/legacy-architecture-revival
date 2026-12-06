# R72c LogicBench(Aug) propositional label-semantics audit

Registered 2026-12-06 after R72b failed its fixed sparse-linear adequacy gate. Status: **EXECUTED / UNRESOLVED_PARSE**. The original eight-family draft was narrowed by [amendment 001](R72C_AMENDMENT_001.md) to all 600 rows of the commutation family because this family has a minimal, explicit `(P OR Q)` premise and a disjunction-of-options question. No `LogicBench(Eval)` or HF payload was accessed. No model was fit.

## H / T / D / C / U

- **H:** At least one of the eight propositional families contains Aug labels or rendered questions that do not match an independently specified classical propositional semantics for the sample's declared premises and assumptions.
- **T:** Independently parse the narrow sentence/question forms used by these Aug rows into Boolean formulas. For each sample, enumerate all 2^n valuations over at most 12 parsed atoms; evaluate the premises and proposed conclusion. For entailment questions, the oracle answer is yes iff every valuation satisfying the premises also satisfies the conclusion. When no valuation satisfies premises, record the case as vacuously entailed and flag it separately. Compare every archived answer, retaining only row hashes, family, parse status, oracle label, source label, and discrepancy class. A separate verifier independently recomputes truth tables and all counts from the frozen files.
- **D:** `AUDIT_PASS` only if every row parses without heuristic ambiguity, all labels match the oracle, no premise set is inconsistent, and the verifier reproduces row coverage and results. Any unsupported wording is `UNRESOLVED_PARSE`, not silently coerced. Any label mismatch or inconsistent premise set is `SEMANTICS_MISMATCH`; preserve all rows and report family rates. This audit cannot change or repair the source labels.
- **C:** The paper and author data may define a question convention beyond ordinary entailment; apparent mismatches could reflect that convention or annotation/rendering issues. English parsing may itself be ambiguous. Contexts can contain explicit epistemic “we do not know” statements, which require distinguishing classical entailment from closed-world or epistemic inference.
- **U:** This is a bounded audit of synthetic Aug samples and the parser's supported language. It does not establish human-Eval quality, natural language understanding, or an H1/H2/H3 result. If parser coverage is incomplete, no label-consistency conclusion applies to excluded rows.

## Implementation constraints

Before execution, commit the parser, fixed supported grammar, and independent verifier. Grammar may support atomic propositions; explicit negation; conjunction; disjunction; material implication; and natural-language question forms that ask whether a proposition follows from context. The parser must reject everything else. The implementation must not use label values to decide parsing or atom mapping. Atom identities are normalized from whole proposition spans, not learned from predictions. The support grammar, truth-table semantics, treatment of inconsistency, and audit gate must be frozen before any row-level output is generated.

Use no external model, network call, or non-Aug source. Preserve source identities and output hashes. No correction, relabeling, filtering of mismatches, or subsequent fitting on these same rows is allowed under R72c.

For the amended scope, implement only exact atom matching and explicit `is/does/has` negative forms with a small frozen inflection table; reject unsupported or ambiguous forms. Enumerate all four valuations of P and Q. The query is a disjunction because its fixed wording asks whether “at least one” of (a)/(b) must always be true, regardless of the surface conjunction used to list them. Freeze parser, oracle, and independent verifier before running:

```bash
python scripts/run_r72c_commutation_audit.py --output results/r72c_commutation_semantics_20261206_r1
python scripts/verify_r72c_commutation_audit.py --output results/r72c_commutation_semantics_20261206_r1
```

## Outcome

The runner resolved 271/600 rows; every resolved label matched the four-valuation entailment oracle. It could not map the remaining 329 negative surface forms to context atoms under the frozen narrow grammar, so the gate adjudication is `UNRESOLVED_PARSE`. The independent verifier reproduces all resolved row IDs, atom mappings, labels and counts with zero discrepancies (`PASS`). The result supports classical commutativity only on the parser-resolved 271 rows and leaves the 329 unresolved rows and all other LogicBench families undecided. The parser was not tuned or rerun. See [R72c archive](../results/r72c_commutation_semantics_20261206_r1/README.md).
