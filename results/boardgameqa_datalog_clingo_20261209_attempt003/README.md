# Maher c1–c8 defeater boundary extension — attempt 003

Status: **`PASS_PREREGISTERED_BOUNDARY_EXTENSION`; TWO AUTHORED CASES ONLY.** Preregistered before execution in [the plan](../../research/BOARDGAMEQA_DATALOG_EXTENSION_PREREG_20261209.md). No BoardgameQA data was used.

## H / T / D / C / U

- **H:** The direct closure implementation and the c1–c8 metaprogram executed by clingo agree on F9, where an applicable superior rule defeats a defeater, and F10, where a λ-unsupported opponent cannot overrule.
- **T:** Run F9 and F10 through direct closures and ground c1–c8; compare all three closures, q/¬q labels, input hierarchy, generated program stratification, and stable-model count.
- **D:** Each case must be stratified, have one stable model, and match the frozen hand-calculated closures and labels as well as the direct oracle.
- **C:** The direct implementation, hand expectations, and c1–c8 specialization may share a formal reading error. Clingo independently executes the ASP translation but is not an independent human review.
- **U:** Two small hierarchical theories only. No non-ground/cyclic theory, benchmark label adapter, performance, H1/H2/H3, or general exact-WFS runtime claim.

## Frozen expectations and result

| Case | Δ/λ/∂|| closure result | q | ¬q |
|---|---|---|---|
| F9: superior rule over applicable defeater | All three closures match the preregistered sets | PROVED | DISPROVED |
| F10: opponent body lacks λ support | All three closures match the preregistered sets | PROVED | DISPROVED |

Both generated programs pass the hierarchy and atom-level stratification checks, have exactly one stable model, and match the direct oracle plus all four expected query labels. Status is `PASS_PREREGISTERED_BOUNDARY_EXTENSION`.

## Provenance and reproduction

- Code commit at run: `980fb1f9f5b4ff8bc0181f51c43850ab9879011c`.
- Runner SHA-256: `cf8927261e0ce0ba48d0c989efc27459bcfc09ac572009b5d9ce3eb8d85a0aac`.
- Python 3.12.14; clingo 5.8.0 (MIT), cffi 2.1.1, pycparser 3.12 under `/tmp/legacy_revival_clingo_5_8_0`; no repository dependency changes.
- Raw ASP programs, closures, labels, stable-model counts, and stratification metadata: [observed.json](observed.json). SHA-256: [SHA256SUMS](SHA256SUMS).

```bash
PYTHONPATH=/tmp/legacy_revival_clingo_5_8_0 python scripts/check_boardgameqa_datalog_clingo_extension.py \
  --clingo-path /tmp/legacy_revival_clingo_5_8_0 \
  --output /tmp/boardgameqa_datalog_extension.json
```

This is added mechanics corroboration only; it does not establish BoardgameQA solver correspondence or architecture efficiency.
