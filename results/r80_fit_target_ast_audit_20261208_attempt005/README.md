# R80 fit target AST audit attempt 005 (2026-12-08)

Status: **FIT_ONLY_AST_DESCRIPTIVE**. The pinned ProbLog 2.3.0 parser accepted all 583 existing fit targets. No development, confirmation, test, prediction, or model files were read. This reports syntax structure and literal/term forms only; it does not establish correct typed conversion or held-out performance.

## Main counts

* 430 premise rows: 405 conditional roots (271 conditional annotated-disjunction ASTs and 134 ordinary clauses), 20 unconditional annotated-disjunction roots, and 5 other probabilistic fact roots.
* 291 annotated-disjunction groups have 1,131 outcome atoms; their group sizes are 2 (14), 3 (51), 4 (182), 5 (42), and 6 (2). The premise targets contain 1,270 probabilistic atoms overall.
* The 405 conditional premises contain 944 body literals: 42 bodies of length 1, 187 of length 2, and 176 of length 3. Seventy-six body literals are negated.
* 153 QE rows contain 544 top-level terms: 391 evidence facts and 153 queries. The earlier fit-only schema audit found at most six evidence facts in a row. This AST pass finds 79 negated evidence facts and 24 negated queries.
* Counted probabilistic predicate signatures have arity 0/1/2 in premise targets (51 distinct signatures total); QE atom signatures have arity 1/2 (42 distinct signatures). The fit target uses up to 76 distinct ground argument constants, including numeric and quoted states such as `'<5'`, `'>12'`, `'0-3-days'`, and `'4-10-days'`.

The last observation is a concrete gap in the current mechanics prototype: its identifier parser only accepts lowercase alphanumeric/underscore tokens. It therefore cannot yet serialize every observed QUITE state/constant. The generic `state(variable,value)` sketch also needs a typed mapping contract for zero-, one-, and two-argument source predicates. The current parser/compiler must remain mechanics-only until those issues are resolved.

## Attempt history

Attempts 001–003 are retained but superseded due to AST traversal/counting defects; do not use their aggregate counts. Attempt004 stopped before writing JSON due to a nested counter initialization error. Attempt005 fixes those issues by traversing list-valued annotated-disjunction heads and counting only top-level AD roots. Its JSON includes the pinned solver version, source SHA and zero parse errors. The exact attempt005 script snapshot is stored beside this report; later inventory extensions are separate attempts. The failed attempts are documented in their per-attempt README files.

## H/T/D/C/U

* **H:** What syntactic structures and atom/value shapes must an R80-compatible typed format preserve on fit targets?
* **T:** Parse the 583 authorized fit rows with the exact pinned ProbLog parser, enforce fit-only group/split identity, and inventory AST root types, AD groups, bodies, signatures, and QE terms.
* **D:** All 583 parse, with zero syntax errors. The complete aggregate counts above describe requirements for a converter; no adequacy or performance gate was evaluated.
* **C:** Parser acceptance can miss target provenance/semantic mistakes; counts may reflect source serialization conventions rather than a necessary IR schema; a lossless opaque atom encoding could remove the need to model source arity explicitly.
* **U:** No AST-to-IR round trip, independent semantic gold, entity/symbol canonicalization, held-out network audit, model, timing, or efficiency comparison. This audit is not evidence for historical causation or H1/H2/H3.

## Reproduction

Use ProbLog 2.3.0 and a new output path:

```sh
PYTHONPATH=/tmp/lav-problog-2.3.0 python scripts/audit_r80_fit_target_ast_surface.py \
  --output results/r80_fit_target_ast_audit_20261208_attemptNNN/audit.json
sha256sum -c results/r80_fit_target_ast_audit_20261208_attempt005/SHA256SUMS
```

Attempt005's exact source and output hashes are in `SHA256SUMS`. Preserve previous attempts; never overwrite an archive. Overall research objective remains **ACTIVE / NOT COMPLETE**.
