# R27 bounded Cypher grammar mechanics — registered attempt r2

**PASS_MECHANICS_TRAIN_GRAMMAR; independent audit PASS.** This is a train-only output-grammar audit, not a natural-language parsing experiment or H1/H2/H3 result. It follows the invalid reader attempt [r1](../zograscope_mechanics_20261205_r1/README.md); r1 remains unchanged.

The runner at frozen project commit `16a99ffeca51c0e14828703301cc465653ba7b9e` reads only the pinned official train CSV and uses `csv.DictReader(io.StringIO(...))` to preserve embedded newlines. All 2,905 rows parse and round-trip through typed AST → canonical renderer → parser with zero AST mismatches. The independent verifier uses a separate scanner/parser/renderer and independently reproduces every per-row query and AST digest, structural count and fixture output: **2,905/2,905 rows, zero errors**.

Coverage observed in this train member:

- `MATCH` clauses: 2,522 rows with 1; 376 with 2; 7 with 3.
- Unique graph node variables: 2 nodes in 1,509 rows; 3 in 841; 4 in 441; 5 in 114. Unique variable counts match the source `num_nodes` field on every row.
- Relationship occurrences: 1 in 1,509; 2 in 841; 3 in 441; 4 in 114.
- 570 rows include both `ORDER BY` and `LIMIT 1`; remaining rows use direct projection or `COUNT(DISTINCT ...)`.
- Three hand-authored mechanics fixtures independently pass, including shared variable identity across multiple `MATCH` clauses, two string predicates on one node (with an escaped quote), count aggregation and ordered/limited property return.

The result includes only source and AST hashes, row IDs, structural counts, environment, code identities and audit outputs; it does not store NL examples or query strings. Source: `interact-erc/ZOGRASCOPE` commit `b2f91718b1324fdf8c759131d0d7c47c0eb33373`, train member SHA-256 `b889c4b6866d0750b89bde4ef13a20cd920cb7da4ba83262106d43a38c62b77d`. Environment: Python 3.12.14, Linux 6.18.64, AMD EPYC 9V74, one configured thread (5 CPUs visible); energy and serving time not measured. No test member or Pole graph dump was read.

Reproduce from a clean checkout at the frozen project commit after obtaining the licensed train CSV:

```bash
.venv-r7/bin/python experiments/r27_zograscope/audit_train_mechanics.py \
  --input /path/to/zograscope_train_v1.csv \
  --run results/zograscope_mechanics_20261205_r2 \
  --registered-commit 16a99ffeca51c0e14828703301cc465653ba7b9e
.venv-r7/bin/python scripts/verify_r27_zograscope_mechanics.py \
  --input /path/to/zograscope_train_v1.csv \
  --run results/zograscope_mechanics_20261205_r2
```

This establishes only that the bounded AST/rendering mechanism represents the output grammar present in the already inspected train file. It does not establish natural-language coverage, general Cypher support, query execution correctness, test performance, a WFST advantage, or any historical failure cause. All evaluation CSVs remain closed pending the next frozen protocol.
