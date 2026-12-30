# R1 Table 3 collision-filter audit (registered before run)

Status: **COMPLETED — SYNTHETIC COMPONENT PASS**. A component-level mechanics and scaling audit only. It is not a FAUSTUS reproduction, semantic-inference benchmark, or H1/H2/H3 test.

## Question

Does the implementation that groups accepted marker records by path property and joins only Table 3-compatible groups return exactly the same inference-class candidates as a simple all-pairs reference, while checking fewer marker pairs on a mixed-property workload?

Primary source: Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” DOI [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4), §8.2, printed p. 601 (property-list collision filtering and Figure 8); Table 3, printed p. 600 (compatible path-property pairs). The paper's dynamic antipromiscuity rule (§8.3, pp. 601–603) is outside this component test.

## H/T/D/C/U

- **H:** For any provided accepted-marker list, the indexed Table 3 join returns the same multiset of `(concept, unordered marker pair, inference class)` candidates as exhaustive pairwise filtering. In a balanced mixture of all five accepted path properties, it should inspect fewer pairs than all-pairs enumeration as marker count grows.
- **T:** Construct synthetic accepted-marker records at one concept with five path properties distributed as evenly as possible. Counts per seed: `N={20,40,80,160,320,640}`. Use seeds `211,223,227`; deterministic marker identities and dummy provenance. Compare the current grouped implementation with a simple exhaustive all-pairs reference. Record candidate-pair checks, output count, exact canonical candidate multiset equality, and exploratory wall time. Repeat each timing 20 times after one untimed warm-up; operation counts are primary.
- **D:** Mechanics PASS if candidate multisets agree exactly for all 18 seed/size combinations. Component filtering condition PASS if compatible pair checks are strictly below all-pairs checks at every size. If candidate sets differ, FAIL mechanics and preserve the counterexample. Timing is descriptive and has no pass threshold.
- **C:** The balanced property mixture is selected to exercise filtering and may overstate savings relative to real marker distributions. One synthetic concept excludes graph traversal, propagation, semantic validity, competing inference resolution, and antipromiscuity. Dummy provenance does not test path reconstruction.
- **U:** Only 3 seeds and 6 sizes; timings depend on Python/container implementation. Candidate volume distribution in actual text/knowledge graphs is unknown. No inference to end-to-end speed, memory, text understanding, H1/H2/H3, or historical failure causes.

## Frozen implementation details

Each record has unique marker id, one of `Elaboration`, `Ref`, `Constraint`, `View`, `Filler` assigned by cycling a seed-shuffled property order, and a deterministic dummy path tuple. The reference examines every unordered pair, skips same-marker pairs, and emits classes from `COLLISIONS`. The optimized side uses `propose_collisions` and `collision_pair_counts`; compatible-pair checks exclude same-marker pairs. Canonical output sorts concept, unordered marker IDs, and class so record ordering does not affect equality. No thresholds or distributions may be changed after running.

Save raw per-seed/per-size data, manifest, source and code commit, reproduction command, and SHA-256 manifest. Results remain component-level synthetic evidence only.

## Archived result

Run: `results/faustus_representation_pilot/collision_filter_audit_20261203/`; seeds 211/223/227; 18 seed/size cases. Exact candidate multisets matched in all cases; compatible-pair checks were strictly below all-pairs checks at every size, so the registered component criteria PASS. At N=20/40/80/160/320/640, all-pair vs. Table-3-compatible checks were 190/60, 780/248, 3,160/1,008, 12,720/4,064, 51,040/16,320, and 204,480/65,408. The largest case emitted 81,792 inference-class suggestions because Elaboration+Filler yields both Concretion classes. Pair checks are about 68% lower for this balanced five-property mixture, but candidate emission itself remains quadratic; this is a constant-factor filtering result, not an asymptotic improvement. Median wall-time ratios for naive/grouped implementations ranged from 2.07× to 2.75× across sizes, then 2.20× at N=640; wall time is uncontrolled and exploratory. Seeds only shuffle property order, so they do not represent independent samples of real marker distributions.
