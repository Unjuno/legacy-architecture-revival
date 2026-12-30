# R101 teacher depth-adequacy pilot 002 — Amendment 005

Registered 2026-12-07 before task-data generation or model fitting. This resolves the exact probe-generation random-stream consumption. No task outcomes were inspected.

For each probe `(program_seed=p, pair=(a,b))`, initialize `Generator(PCG64(700000 + 1000*p + 8*a + b))`. Draw the 64-node permutation first. Build the nine retained witness components in registered stratum order using their assigned permutation slices. Assign the next three nodes to the probe path and use `(a,b)` directly as its edge relation IDs; the specified pair is not randomly redrawn or replaced. Assign the remaining 24 permuted nodes to the distractor set. Add two unique directed non-self-loop distractor edges per relation in ascending relation-ID order, using repeated `rng.choice(distractor_nodes, size=2, replace=False)` draws until two distinct `(source,relation,target)` tuples have been accepted for that relation. The generator performs no other random draws for probe construction. All model seeds use this same frozen probe graph for a given program/pair.

This clarifies only mechanics and seed consumption; the 46-edge/64-node structure, table targets, model, gates, and claim boundaries remain fixed. It authorizes no task-data generation by itself.
