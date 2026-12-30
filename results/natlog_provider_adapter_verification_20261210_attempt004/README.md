# WHiC provider adapter attempt004

Date: 2026-12-10. Status: **PASS_DATA_FREE_PROVIDER_ADAPTERS**.

## H / T / D / C / U

- **H:** The A/B/C local adapter mechanics can satisfy their frozen provider contract on existing registered WordNet examples and authored synthetic model inputs.
- **T:** Re-run the nine exact WordNet noun pairs from the earlier source audit, fit synthetic C and B logistic heads, check the MiniLM provider with a feature-extractor stub, and rerun strict schema fixtures. No benchmark rows/labels or model weights.
- **D:** All nine WordNet categories match; synthetic heads yield finite parameters and binary outputs; B makes exactly two swapped direction calls; strict schema mechanics pass 9/9.
- **C:** This validates mechanics only. The feature-extractor stub does not exercise MiniLM tokenization/weights; the synthetic logits do not measure task quality or real-data convergence. WordNet pairs are a small predeclared noun set.
- **U:** No WHiC/FraCaS payload, test fitting, end-to-end accuracy, benchmark coverage, deployment cost, H1/H2/H3 or historical-cause result.

## Results

- WordNet exact selected-category replay: 9/9 pass, including four reverse controls and OOV.
- Synthetic sparse TF-IDF head: 12 authored pairs, 180-term vocabulary, valid fallback evidence.
- Synthetic MiniLM pair head: 12×768 features, finite coefficients, binary outputs, exactly two ordered/swapped query feature calls, valid fallback evidence. Encoder/tokenizer replaced by a test stub; actual MiniLM weights were not loaded.
- Strict five-field schema and target-token audit: 9/9 pass.
- Attempts001–003 are retained as failed attempts; no failed result was overwritten.

## Reproduction

```bash
python -m py_compile experiments/natlog_h1/whic_provider_adapters.py experiments/natlog_h1/audit_whic_provider_adapters_attempt001.py
python -m experiments.natlog_h1.audit_whic_provider_adapters_attempt001
python -m experiments.natlog_h1.audit_whic_provider_adapters
```

The WordNet database remains outside Git at `/tmp/legacy-wn30/dict`; its complete official notice is included in `LICENSE_NOTICE.txt`. Both output JSON files and their source script are hash-identified in the repository commit.

Overall project remains **ACTIVE / NOT COMPLETE**.
