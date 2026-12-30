# R80 fit predicate-surface audit (2026-12-08)

Disposition: **FIT_ONLY_DESCRIPTIVE**. The audit characterizes only the previously used fit records for typed-record protocol design. It does not evaluate a model, establish H1/H2/H3, test held-out generalization, or prove why the historical R80 routes failed.

The deterministic script validates every input row as `split=train` and as one of ALARM, ASIA, CHILD, INSURANCE, or MUNIN. It excludes `evidence` and `query` wrappers, compares underscore-separated target predicate components to literal input tokens, and reports a deliberately crude plural/`-ing` heuristic separately. The denominator is predicate-row occurrences (1,340 premise; 523 QE), not unique symbols.

Literal all-component overlap is 48.4% for premise predicate occurrences and 61.2% for QE. At least one component overlaps in 74.2% and 87.8%, respectively. The corresponding crude heuristic rates are 52.5/75.2% and 63.1/88.3%. These rates do not establish semantic alignment or rule out learned contextual canonicalization.

The representation must preserve conditional bodies (405/430 premises), multi-clause targets (291/430, up to six clauses), negation (74 premise and 75 QE rows), and variable-length evidence sets (391 facts total; up to six in one QE), in addition to one query per QE row. The unresolved bottleneck is mapping language to stable variable/state identifiers. A typed compiler only helps after that mapping is valid.

Next: author and review the grammar/compiler on project-authored fixtures; freeze canonicalization, direct-Prolog baseline, oracle, seeds, output budget, resource and full-path cost gates before using the reserved fresh development groups. This audit authorizes no new payload access. See [report and raw JSON](../results/r80_fit_predicate_surface_audit_20261208_r1/README.md) and [reproduction script](../scripts/audit_r80_fit_predicate_surface_overlap.py).

H/T/D/C/U and limitations are recorded in the result report. Overall research objective remains **ACTIVE / NOT COMPLETE**.
