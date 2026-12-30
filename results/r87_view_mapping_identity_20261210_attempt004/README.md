# R87 View Application current-contract regression — attempt 004

**Status: `PASS_CURRENT_CONTRACT` (15 registered fixtures; 2 integrity diagnostics).**

The v2 current-contract runner was registered in amendment004, committed as `4fdab139fae8ef4f37faf0095529b28b6c088565`, then run at that exact source commit. All 15 prior typed-graph fixtures matched the direct Table-2 regex-path enumeration and source-target-slot decision oracle. Checks cover no-violation/repair/no-repair, competing candidates, specificity and ties, D-path depth and cycles, reversed V direction, inherited disjointness, poisoned descriptive metadata, and missing structure. Both diagnostics also passed: the legacy DFA's known view-provenance loss remains visible, and the oracle rejects a deliberately corrupted claimed label.

## Interpretation and limits

This closes the output-schema compatibility gap for the existing finite fixture suite. It is project mechanics evidence only. The fixtures and graph conventions are authored; the oracle formalizes project choices not fully specified by Norvig (1989). Agreement does not establish KODIAK/Norvig fidelity, natural-language meaning, representation-learning value, H1/H2/H3, model accuracy, or efficiency. No sampled data or stochastic training was used, so there is no seed variation or sampling confidence interval.

The earlier exploratory smoke run passed before amendment004 and is not counted as confirmation. The old target-only verifier's first-case schema mismatch is retained in attempt003's compatibility record. Attempt001's 16/384 failure and attempt002's project-level target-ID pass remain preserved.

## Reproduction

From the repository root at the archived commit:

```bash
python scripts/verify_r87_view_application_mechanics_v2.py
```

`report.json` records the exact source commit, Python version, platform, all fixture outcomes, and both diagnostics. `inputs.json` contains the exact fact sets and relevant case metadata. `runner.py`, `oracle_and_fixture_source.py`, `mechanics_source.py`, `marker_states_source.py`, and `agenda_source.py` preserve the executed code and its direct runtime/oracle dependencies. `SHA256SUMS` covers the archive.

Overall objective remains ACTIVE / NOT COMPLETE.
