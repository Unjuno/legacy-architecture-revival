# R21c path-provenance mechanics fixture — attempt 001

Status: **PASS_MECHANICS_ONLY; TIMING NOT RUN** (2026-12-07).

## Question and setup

Before freezing the full R21c comparison, this bounded fixture checks that the new path-free marker executor preserves the R21b target outputs and that the independent Table-2 replay can audit it. Three synthetic 200-node graphs at background degrees 2, 8, and 32 were generated with seeds 71–73. No full experimental inputs or timing measurements were produced.

## Result

All three methods (`M0` path-free marker, `Mpath` legacy path-retaining marker, and `Q0` independent regex BFS) have exact accepted-set and factored-descriptor count/hash agreement on all three graphs. The separate verifier independently reconstructed expected accepted sets and descriptors: **PASS, 3/3 inputs, zero errors**.

The first setup attempt used a 128-node graph and failed before scoring because the inherited generator requires enough reserved nodes for its marker witness paths. This setup failure is preserved in `mechanics.json`; it produced no outputs or timings. Fixtures were then set to 200 nodes.

## Scope

This validates mechanics on three generated fixtures only. It does not establish performance, memory, H1/H2/H3, semantic adequacy, or historical causes. R21c full comparison remains NOT_RUN. The preregistered protocol is [R21C_PROVENANCE_SYMMETRY_PLAN.md](../../research/R21C_PROVENANCE_SYMMETRY_PLAN.md).

## Reproduction

From repository root:

```bash
python scripts/smoke_faustus_r21c_mechanics.py --out results/faustus_r21c_mechanics_reproduction
```

The script refuses to overwrite its output directory. Use a new path for each replay.
