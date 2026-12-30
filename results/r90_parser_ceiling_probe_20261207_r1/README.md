# R90 data-free parser ceiling probe r1

Date: 2026-12-07. Status: **CANDIDATE TASK REJECTED BEFORE DATA GENERATION; H1/H2/H3 NOT_RUN.**

## Question and registered decision

Does the current finite R90 surface grammar provide a non-ceiling comparison for a learned relation extractor against a competent deterministic parser? The base R90 screen requires A below 99.5% and, to advance, each learned B seed at least 95% and at least 5 percentage points above A. This probe enumerates only the 16 declared surface strings (fit and development synonym forms) with entity placeholders substituted. It creates zero fit/dev/confirmation records and trains no model.

## Result

Parser A-core, implemented as explicit patterns for the declared grammar, recovered the expected relation and direction on **16/16** forms (100%). This confirms ceiling potential for the current finite-template task. Under the frozen gate, A at or above 99.5% disqualifies the candidate before B fitting. **Decision: reject the current R90 task design; do not generate the planned 2,000/800 examples.**

The first probe invocation failed because the script assumed `experiments` was importable as a Python package; it exited before writing an output. The corrected invocation loads the local module by path and produced the saved result. The failed invocation and correction are recorded here; no hidden or partial dataset was created.

## Interpretation and limits

This is a design ceiling probe, not an independent benchmark: the parser patterns were written directly from the same finite grammar that supplied the enumerated forms. It does not show that arbitrary natural language is easy to parse, that MiniLM cannot outperform a parser on open language, or that FAUSTUS is ineffective. It does not test H1 (no learned representation was compared), H2, H3, efficiency, or any historical explanation. The result establishes that this particular fixed-form candidate cannot support its intended H1 comparison without changing the task and preregistering a new protocol.

Amendment 001's OOV-only comparison is additionally invalid as a competent-parser comparison because it intentionally withheld development synonyms from A while requiring those forms in B's scored evidence. Amendment 002 records that asymmetry and keeps it only as an OOV robustness diagnostic.

## Reproduction

From repository root:

```bash
python scripts/audit_r90_parser_ceiling.py
python -m py_compile experiments/r90_text_audit/parser_a_core.py scripts/audit_r90_parser_ceiling.py
```

The audit writes `audit.json`; no data-generation command was run. The probe was executed with the repository's current Python environment. No external services, paid APIs, or remote compute were used.

## Files

- `audit.json`: enumerated 16 forms and exact predictions.
- `experiments/r90_text_audit/parser_a_core.py`: exact grammar parser used only for the design ceiling probe.
- `scripts/audit_r90_parser_ceiling.py`: probe runner.
- [R90 design](../../research/R90_FAUSTUS_RELATION_ACQUISITION_H1_DESIGN.md), [Amendment 001](../../research/R90_AMENDMENT_001.md), [fairness Amendment 002](../../research/R90_AMENDMENT_002.md).
