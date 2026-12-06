# R75 hand-authored oracle fixture audit — r2

Status: **PASS (mechanics fixtures only)**. This archived run adds the previously required two-distinct-collision-target fixture. It compares the independent relational oracle with the existing nine-state marker engine on hand-authored graphs. It does not generate R75 corpus rows, fit a model, assess language understanding, test H1/H2/H3, or establish an efficiency advantage.

Command:

```bash
python scripts/verify_faustus_r75_oracle_fixtures.py
```

Environment: Python 3.12.14, Linux x86_64. The JSON records code/source/engine hashes and all fixture outputs. The previous r1 archive is preserved unchanged.
