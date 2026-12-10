# R104 Amendment 002: deterministic fit-generation contract

**Registered:** 2026-12-08 UTC, before any R104 graph or data row was generated.  
**Scope:** resolves the split-seed, stable-entity, graph-construction, and template-assignment details left open in the main R104 preregistration. All model, metric, hypothesis, threshold, and budget choices remain unchanged.

## H / T / D / C / U

- **H:** A fixed manifest seed contract and stateless cluster construction yield reproducible, balanced per-schema×orientation graph clusters whose independent one-step closure has exactly the registered TRUE and UNKNOWN query labels.
- **T:** Build three data-free fit fixtures from the exact constructor, verify with a separately coded adjacency join and hand-checked invariants, then run the fit-only data writer only after the exact code/manifest/auditor freeze is committed.
- **D:** Pass the mechanics gate only if repeated construction is byte-equivalent, every fixture has eight facts, one positive and one non-derivable query, expected schema/orientation, fresh disjoint opaque entity IDs, and the independent oracle returns the recorded labels. The full fit file must later contain exactly 12,000 clusters, 250 per each of 48 cells; no dev/confirmation writer is authorized in this amendment.
- **C:** The generator and verifier share the template manifest and relation semantics; their executable closure algorithms must be separate. Hand-authored fixtures cannot validate language naturalness.
- **U:** Mechanics/source freeze does not establish learned H1, H2, H3, natural language semantics, or efficiency.

## Fixed RNG, IDs, graph, and sampling

Manifest v3 sets split seeds `fit=10401`, `development=10402`, `confirmation=10403`; fit-head seeds remain the separate `{17,29,43}`. For each local cluster index `i`, compute `digest = SHA256(UTF8("LRAR-R104-v1|<split>|<split_seed>|<i>"))`, then use `random.Random(int(digest_hex, 16))`. Entity slot `k` is `r104_` plus the first 12 lowercase hex characters of `SHA256(UTF8("LRAR-R104-v1|<split>|<split_seed>|<i>|entity|<k>"))`; construct 16 slots, of which slot 15 is reserved as an isolated UNKNOWN target. Split RNG namespaces are disjoint.

For local index `i`, schema is the `i mod 24` lexicographic permutation of the four registered relations taken three at a time; orientation is forward for `(i//24) mod 2 == 0`, reverse otherwise. This creates 48 cells repeated in order. Fit rows 0–11,999 therefore have 250 rows per cell; development/confirmation, if separately authorized, would have 100 per cell.

Graph facts are: primary path `(body1, a, m)` and `(body2, m, c)`; a disconnected second path `(body1, d, e)` and `(body2, e, f)`; plus one disconnected background fact for each of the four relation labels, using entity slots 6–13. Forward path uses `(a,m,c,d,e,f)=(0,1,2,3,4,5)`; reverse uses `(2,1,0,5,4,3)`. Background directed endpoints alternate by relation index and orientation: forward iff `(relation_index is even) != reverse`. Thus a and its one-step derivable endpoint c yield the TRUE query, while isolated slot 15 yields UNKNOWN. There are exactly 8 listed facts; one application of the single listed rule produces the only two derived head edges.

Template lineages are selected by split ranges fit 0–7, development 8–11, confirmation 12–15. Let `rep=i//48` and relation index follow the manifest's relation order. Assign each fact relation's templates round-robin by `(rep + relation_index + occurrence_index_within_cluster_for_that_relation) mod lineage_count`, then add the split lineage start. Shuffle fact presentation order only after labels/template IDs are fixed. Select rule lineage by `(rep + schema_index + orientation_index) mod lineage_count`. For the two paired queries, select a common base lineage by `(rep + 3*schema_index + orientation_index) mod lineage_count`; use that lineage for TRUE and the next lineage modulo the split's count for UNKNOWN. This deterministically crosses template choices with every schema/orientation cell.

## Data-free gate result and scope

Manifest v3's SHA-256 is `c81ca8c77c9c59d8b5c0817521cb2cae0e2b404e4886c784ff02e03005a192a8`. The fixed overlap audit was rerun on v3: 96 templates, no exact normalized duplicates and no token-set Jaccard at or above 0.85; maximum within R104 is 0.4444, versus R18 0.4286, R19 0.4000, and R63 0.7778. This is a lexical screen only. See [attempt 003](../results/r104_template_overlap_20261208_attempt003/README.md).

The fit-only constructor and separate nested-loop verifier pass seven repeated in-memory fixture clusters at boundary indices 0, 1, 23, 24, 47, 48 and 11,999. The first fixture attempt exposed a zero-based template-occurrence indexing bug; the corrected rerun passes. No fit rows were written. See [generator/oracle mechanics attempt 001](../results/r104_generator_mechanics_20261208_r1/README.md). These fixtures do not audit every one of 12,000 clusters and do not establish natural-language truth, learned H1, H2, H3, or efficiency.

The amendment is incorporated into `template_manifest_v3.json`; it does not change the audited v2 surface wording. The generator accepts fit only; dev and confirmation generation remain unavailable. Before any fit generation, commit and hash the implementation and independent verifier, perform a fresh full-study budget/resource projection against the registered 21,600 process CPU-second and 12 GiB limits, then record the go/no-go rationale. This amendment itself authorizes no fit data generation. Preserve any future failure in a new attempt directory; never overwrite earlier attempts.
