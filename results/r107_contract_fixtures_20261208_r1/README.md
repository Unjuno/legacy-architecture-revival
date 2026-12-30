# R107 deterministic contract fixtures — 2026-12-08, r1

Status: **PASS_MECHANICS_ONLY; exploratory and data-free.** This is contract/mechanics evidence only. It is not a preregistration, dataset run, semantic validation, H1/H2/H3 result, or architecture comparison. No graph corpus, labels, model, checkpoint, predictions, or benchmark outcomes were created.

## Procedure

Run from the repository root:

```bash
python scripts/check_r107_contract_fixtures.py
```

The fixture constructs small hand-authored paths and verifies the standalone regex-position BFS against the existing Norvig Figure-8 DFA for each Table-2 property, including 0, 1 and 2 repetitions of every D* segment. It checks all five Table-3 pairings and class-vector order, deterministic SHA-256 counter draws, query ordering when passed a one-shot iterator (including duplicate rejection), a role-preserving graph-isomorphism pair, and query transport through the returned node map.

Observed: 27 regex-path cases (Elaboration 9, Ref 3, Filler 3, View 9, Constraint 3), five Table-3 pairings, and all contract assertions passed. NetworkX was 3.7. It emitted its documented warning that directed WL hashes changed in 3.5 to track in/out edges separately; the WL digest is only a rejection prefilter and exact VF2 remains the final isomorphism decision.

The exact machine-readable report is `report.json`. The fixture script and implementation are versioned in the repository. Recompute hashes with:

```bash
sha256sum experiments/faustus_r107/contracts.py scripts/check_r107_contract_fixtures.py results/r107_contract_fixtures_20261208_r1/report.json
```

## H / T / D / C / U

- **H:** Small deterministic data-contract components and the Table-2 path executor/oracle mechanics can be made executable and internally consistent before graph generation.
- **T:** Execute the fixed hand-authored path/pairing/serialization/RNG/isomorphism fixture script above.
- **D:** `PASS_MECHANICS_ONLY`; 27/27 path cases and 5/5 Table-3 pairing cases agreed, with query iterator, RNG and isomorphism transport assertions passing.
- **C:** The DFA and regex-position oracle use different algorithms but encode the same transcription of Norvig (1989) Table 2. They are not independent semantic annotations. The hand fixtures are positive constructed paths; no systematic false-positive or exhaustive graph test was run. Table-3 is checked against the same frozen transcription in `contracts.py`.
- **U:** This gives no evidence about extraction quality, semantic appropriateness, model performance, end-to-end cost, full FAUSTUS/KODIAK, or historical causes. It does not clear source review, resource review, or preregistration gates. H3 remains `NOT_RUN`.

## Artifact hashes

See `SHA256SUMS` for the exact implementation, fixture runner and report hashes. This record is append-only; later corrections should use a new attempt directory.
