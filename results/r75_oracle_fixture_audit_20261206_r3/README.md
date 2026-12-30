# R75 hand-authored oracle fixture audit — r3

Status: **PASS (mechanics fixtures only)**. This rerun audits the Table 3 detail that the same Elaboration/Filler path pair yields both Concretion and Relation Concretion suggestion classes. The marker engine returns identical candidate target sets under both class names, and those targets match the independent relational oracle. Five existing hand-authored fixtures cover positive intersections, distinct terminal targets, a missing F edge, a wrong C type, and valid halves ending at different targets.

This confirms only the bounded mechanics endpoint. It does not evaluate agenda acceptance, plausibility, contradiction resolution, text extraction, any R75 hypothesis, model quality, or efficiency. No R75 corpus data were generated.

Reproduce:

```bash
python scripts/verify_faustus_r75_oracle_fixtures.py
```

The archived JSON records source, runtime, oracle, fixture, verifier hashes, environment, and per-class target sets. Earlier r1/r2 archives remain unchanged.
