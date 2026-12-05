# R27 WFST/query-grammar train-only mechanics plan

Status: **AMENDED FROZEN TRAIN-ONLY MECHANICS AUDIT (r2 reader fix; r1 invalid); no model fitting or evaluation-split access is authorized by this plan.** This protocol follows the train-only source profile and preliminary grammar inspection; it is not blind to the 2,905 training targets. The registered run is a mechanics coverage audit, not out-of-sample performance evidence. The overall program remains active.

## H/T/D/C/U

- **H:** A finite-state-compatible typed query representation can preserve all structural distinctions in the official ZOGRASCOPE train Cypher strings, and a deterministic transducer-style renderer can round-trip the supported query grammar without merging shared variables or output conditions.
- **T:** On only the pinned official `zograscope_train_v1.csv`, parse each gold `mr` query into a typed AST, render it canonically, reparse it, and compare ASTs. An independent verifier implements a separate scanner/parser and independently computes all structural digests and counts. Include hand-authored fixtures with repeated node variables across multiple `MATCH` clauses, several node filters, `COUNT(DISTINCT ...)`, property return, `ORDER BY`/`LIMIT`, and escaped string literals.
- **D:** **PASS_MECHANICS_TRAIN_GRAMMAR** only if all 2,905 train rows parse, each has AST equality after render/reparse, the independent parser agrees for every row, unique node variable count agrees with `num_nodes`, and there are zero unresolved tokens. Any mismatch is FAIL/INVALID and must be preserved; it is not repaired in-place after a frozen data run.
- **C:** This only audits the finite output grammar of released train queries and an AST-to-string mechanism. The input is already-gold Cypher. It does not evaluate natural-language parsing, template generalization, H1/H2/H3, actual Neo4j execution, query-result correctness or historical causes.
- **U:** The benchmark covers only one vendor dialect and its released bounded query family. This gate can establish surface-grammar support, not practical semantic-parsing performance or the suitability of WFST for the full Cypher language.

## Data boundary and execution

Only `data/zograscope_train_v1.csv` at source commit `b2f91718b1324fdf8c759131d0d7c47c0eb33373` is admissible. Expected size is 1,514,016 bytes, Git blob `f126b8ad663ca81c37547650efad99247a4288ce`, SHA-256 `b889c4b6866d0750b89bde4ef13a20cd920cb7da4ba83262106d43a38c62b77d`. Do not read the IID, compositional, or length test files. Do not read any Pole graph dump. The source is the official author repository; its README states the benchmark CSV is CC BY 4.0. Preserve author attribution. Do not claim execution against the separately licensed Pole graph.

The parser must preserve (1) multiple `MATCH` path clauses, (2) variable identity shared across clauses, (3) ordered relationship sequences, (4) each node label and each within-node equality predicate, (5) query projection, (6) optional order key/direction and limit, and (7) decoded string literal values. Renderer uses one canonical whitespace/layout. The verifier must independently parse original and rendered strings; simply importing the implementation parser does not qualify as an independent audit.

Freeze the plan, implementation, fixture and independent verifier in one clean commit before the registered mechanics run. The candidate profile and exploratory development inspection already read the train file, so treat this as a reproducible train-grammar mechanics audit, not a blind or confirmatory model evaluation. Save source/member/code hashes, per-row ID and target/AST digests (no raw natural-language text or query strings), aggregate outcome, audit, environment and SHA-256 manifest under a new immutable result root. Run the independent verifier after the attempt. Train rows are authorized for this gate; all other CSV members stay unopened.

## Next stage, conditional on this gate

If mechanics pass, define and freeze a distinct train-only feasibility protocol before fitting a parser: choose exactly one entity-grounding input condition, split train examples by `template_id` for grouped validation, define a strong lexical baseline, define the learned representation and fixed transducer interface, and define a non-attention neural comparator. Keep H1, H2 and H3 distinct. No published test member is accessed until the train-only candidate and every runner/verifier are frozen. If the learned representation, fixed transducer, or comparator fails its prespecified adequacy gate, archive that outcome and do not open test data.


## Amendment 1 — preserve embedded CSV newlines (2026-12-05)

Attempt 001 is invalid because its CSV reader used `splitlines()`, which removed embedded newlines from quoted `mr` cells. The independent audit detected incomplete row coverage and mismatches. The failure is archived at [`zograscope_mechanics_20261205_r1`](../results/zograscope_mechanics_20261205_r1/README.md) and is not repaired in place. The registered r2 runner and verifier now use `csv.DictReader(io.StringIO(...))`, preserving the literal newlines; both must check all 2,905 row IDs against the pinned source. r2 uses a new result root and a new frozen commit. This is a mechanics audit on already inspected train data, not blind evidence. No test member or graph dump was accessed in r1; r2 remains restricted to train.

## Registered r2 outcome

**PASS_MECHANICS_TRAIN_GRAMMAR; independent audit PASS.** The newline-preserving r2 runner round-trips all 2,905 train queries with zero parse/AST errors; independent verification reproduces all row records and three fixtures. Query coverage includes 1–3 `MATCH` clauses, 2–5 unique variables with shared IDs across clauses, node labels/equality filters, direct/count return, and 570 ordered/limited queries. The r1 failure remains preserved and excluded. See [r2 result archive](../results/zograscope_mechanics_20261205_r2/README.md). This establishes only a bounded query-output grammar mechanism; H1, H2, H3, graph execution and historical causation are NOT_TESTED. The overall goal remains active. Next: freeze a grouped train-only NL-to-query feasibility protocol before fitting any model; keep the official compositional test unopened.
