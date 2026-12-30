# Pinned MiniLM tokenizer offset mechanics, r1

Date: 2026-12-08. Status: **PASS_PINNED_TOKENIZER_OFFLINE_MECHANICS_ONLY**.

Loaded `BertTokenizerFast` for `sentence-transformers/all-MiniLM-L6-v2` at the frozen revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41` using local cached artifacts only. The tokenizer and model config Git blob IDs match the registered Hub metadata. The script rendered each of the eight fact templates across the train/development/confirmation partitions and both supported relations, aligned every typed symbol via character offsets, and decoded exact triples with the new strict offset decoder. All eight passed without truncation at 64 tokens.

No model weights, generated worlds, gold labels, teacher outputs, or task metrics were accessed. This establishes offset mechanics for the frozen template strings only; it does not measure model-based span extraction or H1. The integrated trainer/scorer and independent triple/graph audit remain prerequisites before registered data generation.

Reproduce from the repository root after the pinned tokenizer files are cached:

```bash
python -m py_compile experiments/controlled_property_inheritance/runtime.py scripts/mechanics_controlled_property_pinned_tokenizer_offsets.py
python scripts/mechanics_controlled_property_pinned_tokenizer_offsets.py
```

The complete report includes the tokenizer revision, file hashes, eight template cases, token counts, and decoded triples.
