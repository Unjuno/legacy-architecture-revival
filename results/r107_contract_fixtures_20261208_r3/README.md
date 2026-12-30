# R107 deterministic contracts — fixed known-answer attempt 003

Status: **PASS_MECHANICS_ONLY; exploratory and data-free.** No graph corpus, labels, task examples, model, predictions, accuracy, throughput, or H1/H2/H3 outcome was produced.

## Procedure and result

Run from the repository root:

```bash
python scripts/check_r107_contract_fixtures.py
```

This extends attempts 001–002 with fixed known-answer vectors computed directly from the written R107 amendment equations using a separate minimal reference calculation. It checks the literal SHA-256 stream key and first eight `randbelow(17)` outputs, a Fisher–Yates permutation, a canonical query digest, and canonical graph SHA-256. All known answers pass. The runner also checks 27 Table-2 regex/DFA path mechanics (D* counts 0–2), five Table-3 pairings, strict boolean fit bits, deterministic fit selection, one-shot query iteration/duplicate rejection, and graph-isomorphism query transport.

NetworkX 3.7 emits a warning that directed WL hashes changed in v3.5 to track in/out edges separately. WL is only a rejection prefilter; exact directed, labeled VF2 decides isomorphism. See machine output `report.json` and source/report hashes in `SHA256SUMS`.

## H / T / D / C / U

- **H:** The data-independent serialization, RNG, query, fit-bit, path recognizer, Table-3, and isomorphism helper contracts match their written specifications on fixed vectors and hand-authored fixtures.
- **T:** Execute the focused runner above; compare exact known-answer literals and small manually authored cases.
- **D:** All registered mechanics assertions pass, including four exact SHA-256 known answers and a fixed permutation. Result status is `PASS_MECHANICS_ONLY`.
- **C:** The path and Table-3 checks implement the same source specification as the code; the regex oracle is algorithmically distinct but not independent semantic annotation. Positive paths do not establish false-positive rates or exhaustive correctness.
- **U:** This is not a generated-data audit, model test, semantic validation, resource result, or architecture comparison. R107 remains `NOT_PREREGISTERED`; H3 remains `NOT_RUN`.
