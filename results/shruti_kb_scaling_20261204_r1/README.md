# SHRUTI-inspired KB-size scaling diagnostic — r1

**Status: UNCERTAIN / INCOMPLETE_ARCHIVE.** The independent recomputation confirms all 18,000 query/method/repetition rows and the registered operation-count trend, but this run archive omits an explicit observed `prediction` field in every row. It stores the oracle expectation and a runner assertion; the verifier recomputes answers, yet the raw archive does not preserve the observed answer required by the registered audit contract. It also omits serialized index bytes. Preserve r1 unchanged; a corrected preregistered r2 will save both. Do not report r1 as a complete registered PASS.

## Scope and results observed in r1

The project-authored workload has three seeds, five distractor sizes, two strata, 40 exhaustive target queries, three methods, and five timing repetitions per query. Independent verification regenerated all 30 theories and confirmed 18,000 rows, answer parity, operation counts, and all four source archive hashes.

The registered disjoint-stratum operation-count gate passed for all seeds: indexed backward candidate examinations stayed at 80 from N=0 through N=131,072 (1.00×); unindexed full-rule scan grew from 412 to 6,422,940 (15,589.66×). This is a query-plan/indexing diagnostic, not an architecture comparison.

Descriptive median query latency across seeds in the disjoint stratum was approximately 1.7–1.9 µs at N=0 and 4.0–4.4 µs at N=131,072 for indexed backward search; unindexed scan rose from 2.1–2.2 µs to 11.4–14.7 ms. This indicates stable candidate count did not guarantee stable latency as the shared fact set grew. In the adjacent stratum, predicate-index fanout increased indexed query latency from about 1.8 µs at N=0 to 12.5–13.5 ms at N=131,072. Bottom-up closure was separately computed (roughly 0.67–1.23 s at the largest KBs), while membership-query time is sub-microsecond after closure; these are setup/query tradeoffs, not like-for-like online latency.

Whole-suite wall time was 47.44 s and peak RSS 555,324 KiB. The runner retains all 30 KBs and all timing records before writing, so this is a whole-suite process peak, not per-KB working memory. CPU model was unavailable; runtime was CPython 3.12.14, Linux 6.18.64, 5 logical CPUs with affinity `{0,…,4}`.

## Interpretation boundary

The data support the narrow claim that a predicate-indexed backward traversal can avoid scanning disjoint unrelated rules in this synthetic task; they also reveal latency growth from a larger fact set and severe fanout sensitivity for target-adjacent rules. Because r1 omits explicit predictions and serialized index size, it is **incomplete** against the registered publication contract. No H1/H2/H3, efficient-architecture, CM-5 replication, real-data, or historical-causation claim follows. Full closure is a simple standard-library implementation, not a tuned Datalog engine; the scan baseline is deliberately unindexed.

Raw theories, query timing records, summary, environment and original checksums are preserved. The derived `timing_bootstrap.json` was produced afterward by the frozen analyzer; its checks are recorded in the amendment report, while the original `SHA256SUMS` remains unchanged. The corrected r2 run must use a new directory.
