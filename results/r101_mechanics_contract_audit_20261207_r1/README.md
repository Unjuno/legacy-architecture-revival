# R101 mechanics contract expected-output audit — attempt 001

Date: 2026-12-07. Status: **PASS_EXPECTATIONS_MATCH_LITERAL_ORACLE**. This audit recalculates the five hand-authored contract fixtures with one additional standard-library literal oracle. It does **not** implement or compare the proposed C worklist, G BFS, or a separately reviewed O oracle, and it is not a benchmark/model result.

## H / T / D / C / U

- **H:** The contract's hand-listed closure sets and query labels match a finite-domain, simultaneous-round fixed-point calculation for these five fixtures.
- **T:** Run `python scripts/audit_r101_mechanics_contract.py --output results/r101_mechanics_contract_audit_20261207_r1/audit.json`. The script enumerates all entity triples each round and adds heads for every matching ordered rule pair. It imports no project evaluator or external package. The script was committed at `b087d22` before this run.
- **D:** PASS only if all 5 fixture closures and all 17 listed query labels match, duplicate input rows preserve L's closure, and no error is recorded. Result: 5/5 closures and 17/17 queries match; duplicate input rows leave the 9-fact closure unchanged. Final fixed-point rounds including the final no-addition round: L=5, duplicate-L=5, cycle=3, branching=3, no-rule=1.
- **C:** The script and contract were authored in the same project, so this is an additional code path, not a second-person review. It can share a misread formal contract; it does not validate C/G implementations, independent oracle isolation, rule extraction, teacher competence, or depth generalization. The small hand cases do not exercise the proposed exhaustive tiny-domain enumeration.
- **U:** No worklist, BFS, benchmark data, model, latency, memory, or energy evaluation was run. H1/H2/H3 remain `NOT_RUN`; R101 remains an unregistered proposal.

## Result summary

| Fixture | Expected closure facts | Recomputed facts | Query labels | Result |
|---|---:|---:|---:|---|
| L linear depth four | 9 | 9 | 4/4 | PASS |
| L_duplicate | 9 | 9 | 2/2 | PASS |
| L_cycle | 4 | 4 | 3/3 | PASS |
| B_branching | 8 | 8 | 4/4 | PASS |
| N_no_rule | 2 | 2 | 4/4 | PASS |

The exact facts, query observations, round counts, contract hash, and script hash are in [`audit.json`](audit.json). The exact contract text used at execution is preserved in [`contract_snapshot.md`](contract_snapshot.md); its SHA-256 matches the hash in the report. Environment and command metadata are in [`environment.json`](environment.json). All files are fingerprinted in [`SHA256SUMS`](SHA256SUMS).

## Decision and next gate

The written expected closures are internally consistent with this literal set-based semantics calculation. Keep the contract labeled **draft** until a separate reviewer or genuinely independent implementation checks the formal meaning. Next implement C, G, and O in separate code paths and test them on the frozen fixtures plus a preregistered exhaustive tiny domain. This pass alone does not authorize registered data generation or model training.
