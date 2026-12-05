# Attempt 001 — source audit implementation exception

Command:

```bash
python scripts/audit_winogrande_train_source.py
```

The preregistered script downloaded only the exact `train_debiased.jsonl` and `train_debiased-labels.lst` compressed member ranges after validating the pinned ZIP ETag and directory. It never requested dev or test member ranges. After decompressing and parsing train rows in memory, it exited while computing normalized duplicate-question counts:

```text
AttributeError: 'tuple' object has no attribute 'casefold'
```

The normalization expression treated a tuple of strings as a single string. No source rows were written to disk or printed; no profile was produced. The script and preflight plan are frozen at commit `3a86849`; original script SHA-256: `bc75f53d02cca72163222cd76ee23cc1aa261a37dad7a0e3fbb33c9360dd1528`. The correction is limited to joining the three text fields before case-folding. This failed attempt is preserved; an additive corrected run uses the same official train-only members and does not access dev/test.
