# R82 order-invariant parser mechanics — attempt 001

Status: **EXPLORATORY_PASS_BOUNDED_CANONICALIZATION_MECHANICS; H1 FOLLOW-UP NOT_RUN.** The finite design and implementation were prepared together before execution, so this is not preregistered confirmatory evidence.

The standard-library verifier checked 32 valid ordered-record cases against a separately implemented canonical renderer and rejected all 8 malformed controls. Valid evidence and CPT-parent pair orders canonicalize to schema order before compilation. No R82 attempt002 output, corpus, model, or answer was loaded, repaired, or scored; no fresh task data were generated. Thus the result verifies a small parser property only. It does not estimate whether the old 220 ordering failures would be fixed, and it does not change the old `FAIL_ADEQUACY` result.

Reproduce from repository root:

```bash
python experiments/r82_typed_ir/verify_order_invariant_mechanics.py
```

The exact command, stdout/stderr, environment, and source hashes are archived alongside this report. A future H1 follow-up requires new fit/development network seeds, aliases, language templates, model seeds, an independent data audit, and a separately frozen protocol. H1/H2/H3 and historical-cause claims remain unchanged.
