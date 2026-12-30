# R80 fit-only token length audit

This post-run diagnostic measures the exact R80 pinned tokenizer on the five official-train fit groups only. It does not inspect HAILFINDER, official validation/test, or confirmation groups and does not alter the frozen 384-token input / 256-token target limits.

## Result

**NO_FIT_EXAMPLE_TRUNCATION.** Across 430 premise pairs and 153 QE pairs, zero inputs exceeded 384 tokens and zero targets exceeded 256. Premise input/target maxima were 102/126 tokens; QE maxima were 97/111. Thus silent length truncation does not explain the malformed parser generations in the first random-initialized seed.

## Reproduction

```sh
python scripts/audit_r80_train_token_lengths.py \
  --train-jsonl results/r80_quite_h1_schema_archive_20261206_r2/train.jsonl \
  --tokenizer-dir <local-pinned-flan-t5-small-snapshot> \
  --output results/r80_fit_token_length_audit_20261206_r1/summary.json
```

The report records the source and tokenizer artifact hashes and dependency versions in `summary.json`. This result diagnoses one potential confound only; it does not explain why the random parser failed or establish an architecture limitation.
