# R101 pilot preregistration amendment 001

Registered prospectively on 2026-12-07, before any label generation or model fitting. The original protocol required one positive at each proof depth from 64 sampled candidate pairs per derived head. Preserved attempt 002 showed this pool omitted positives at depths 3–4 in some graph clusters, making the fixed balanced-label task infeasible for those rows.

Amendment: retain 32 nodes, graph edges, program/data seeds, split membership, target rule, per-cluster label balance, teacher and all adequacy gates. Replace each 64-pair audit pool with all 992 ordered non-self entity pairs per derived head, shuffled by the same graph-generation RNG. The labeler still chooses one positive and one negative at each shortest proof depth 1–4 using the separate label-selection RNG. If the complete pair domain has no positive or negative in a required stratum, stop and classify as a task/generator feasibility failure; do not drop clusters, redraw graphs, or change the target.

H/T/D/C/U and statistical thresholds are unchanged. Attempts 001 and 002 are preserved and their rows are excluded from fitting. Attempt 003 will generate fresh input rows under the amended freeze. This amendment is not informed by model scores; no models have been fit and no labels have been generated.
