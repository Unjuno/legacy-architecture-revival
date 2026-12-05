# WinoGrande R49 raw-token boundary audit

**Boundary explanation supported; current direct syntax-graph route remains below its frozen coverage gate.** This train-only run reads no answers/labels, dev or test and retains no text or IDs.

## Findings

- R49 accounts for all 583 sequence-only intervals from R47/R48: 578 are inside one larger whole-sentence raw lexical token; 5 overlap multiple raw lexical tokens. Of the 578 contained intervals, 578 are in the one-token option stratum.
- The 29 raw-only intervals all overlap spaCy tokens whose expanded lexical-piece count differs from the option token count.
- This confirms the mismatch is a raw-regex vs. spaCy-token segmentation issue. SpaCy sequence matching can identify a token-sized option inside a larger raw regex token; whether each embedded mention is a valid candidate in context is not established. The opposite direction also occurs when the raw span maps to a differing spaCy-piece count.
- R44 remains exactly reproducible, but its frozen 95% single-root/80% both-option coverage gate fails. A descriptive R46 count using the R44 matcher on all rows, including multi-root documents, is 7,210/9,248 (77.97%); this post hoc diagnostic does not replace the registered gate. Therefore this direct dependency-syntax graph operationalization is **PARKED BEFORE DEV/TEST**. This decision does not reject marker passing, FAUSTUS, or WinoGrande in general and does not establish a historical failure cause.

## H/T/D/C/U

- **H:** Supported: the span-count mismatch stems from disagreements between whole-sentence lexical tokenization and spaCy token segmentation.
- **T:** Frozen train-only aggregate boundary comparison with pinned parser/model.
- **D:** The 583/29 span categories are completely accounted for. The current graph route stays below its preregistered coverage gate and is parked before evaluation access.
- **C:** Embedded substrings may be valid or invalid candidate mentions; path coverage says nothing about coreference, semantic role, marker answer quality, or resource efficiency.
- **U:** Semantic validity and source-grounded graph construction remain untested; no answer predictions or blind evaluation.

## Reproduction

Runner: `scripts/audit_winogrande_raw_token_boundary.py`; plan: [`R49`](../../research/R49_WINOGRANDE_RAW_TOKEN_BOUNDARY_AUDIT.md). Exact source ranges, hashes and aggregate output are in [`profile.json`](profile.json).

```bash
.venv-r40/bin/python scripts/audit_winogrande_raw_token_boundary.py --output results/winogrande_raw_token_boundary_20261205_r1/profile.json
(cd results/winogrande_raw_token_boundary_20261205_r1 && sha256sum -c SHA256SUMS)
```

Next work leaves this operationalization parked and returns to the overall program's independent worker-isolation repair and selection of a representation-transfer task with explicit targets. No WinoGrande dev/test data should be opened for this route.
