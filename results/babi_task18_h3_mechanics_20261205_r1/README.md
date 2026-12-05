# R26 H3 runner mechanics fixture

Status: **PASS on a hand-authored synthetic fixture; official test not accessed.** This is implementation preflight only, not an experiment result.

The independently written runner and verifier parsers agree on three query-prefix examples in a nine-entity story. Marker propagation, BFS and the direct reachability oracle return `yes, yes, no`; the frozen seed-11 R-GCN emits the same labels, including with zero-feature padding extended past its six train slots. All support-witness orientations pass. The fixture is inline in [`verify_r26_babi_task18_h3_mechanics.py`](../../scripts/verify_r26_babi_task18_h3_mechanics.py), SHA-256 `a719b7ad03cfcce1bcc085d831d6dfda5d0c211243034ba5642843681867aee6`. The exact stdout record is in [`fixture.json`](fixture.json).

Reproduce with the locked CPU environment:

```bash
.venv-r7/bin/python scripts/verify_r26_babi_task18_h3_mechanics.py
```

No archive member is read by this fixture. It validates only parser/mechanism/checkpoint compatibility. The confirmatory H3 protocol, thresholds, costs and caveats are in [`research/R26_BABI_TASK18_H3_CONFIRMATION_PLAN.md`](../../research/R26_BABI_TASK18_H3_CONFIRMATION_PLAN.md).
