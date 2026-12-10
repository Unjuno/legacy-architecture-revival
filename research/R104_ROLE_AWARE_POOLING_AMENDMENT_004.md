# R104 Amendment 004: development-only generation gate

**Registered:** 2026-12-08 UTC, before development rows were generated or evaluated.
**Scope:** implement the already preregistered 4,800-cluster development split after the scoring and audit sources are frozen. Confirmation generation remains unavailable.

## H / T / D / C / U

- **H:** The prescribed development generator emits 100 clusters for each of the 24 ordered rule schemas × two path orientations, using only template lineages 8–11, split seed 10402, and IDs disjoint from fit; an independent nested-loop verifier confirms all text, graph, query, and label contracts.
- **T:** After the full A/F/B-mean/B-pair/O scorer, independent prediction verifier, and development data verifier are committed, generate exactly 4,800 development clusters once. Audit every row and compare all entity IDs with the archived fit split.
- **D:** Pass iff all 4,800 rows verify, all 48 cells contain 100 rows, all row-level rule/fact/query contracts pass, all 76,800 development entity IDs and row/fact/query IDs are unique, no fit/dev entity IDs overlap, and independent one-step closure validates each TRUE/UNKNOWN answer. Preserve any failed attempt and do not repair data in place.
- **C:** The verifier shares the stipulated manifest semantics but implements the closure by nested loops, separate from the generator's indexed adjacency join. Project-authored templates do not establish human naturalness or open-domain inference.
- **U:** This is corpus-integrity evidence only. It does not establish learned H1 performance, H2 transfer, H3 executor advantage, efficiency, or historical causes. The development screen is diagnostic and cannot be reported as confirmation.

## Frozen development construction

Use manifest v3's split seed `development=10402`, opaque entity namespace `r104_`, 16 entity slots with slot 15 isolated for UNKNOWN, lexicographic schemas and alternating orientation exactly as Amendment 002 specifies. Development uses 4,800 rows, 100 per schema/orientation cell, and template lineages 8–11 for fact, rule and query families. RNG state is derived per cluster from `SHA256("LRAR-R104-v1|development|10402|<cluster_index>")`; entity IDs use the same split/seed/index/slot contract. No fit entity, row, template lineage, or data is copied into development. No confirmation writer is added.

## Execution gate

The preliminary resource screen is `PASS_FOR_RUNNER_FREEZE` per Amendment 003, not authorization to score. Source review and a clean committed freeze must bind `score_development.py`, `verify_r104_development_score.py`, `verify_r104_development_data.py`, and the development generator before any dev writer runs. After that freeze, generate development once, run the independent full-data audit, then score with the frozen runner and preserve raw outputs. Confirmation remains closed until development adequacy passes, any required second freeze is committed, and the one-time confirmation protocol is recorded.
