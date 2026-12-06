# R82 compact typed-record tokenizer fixture

Status: **PASS — data-free mechanics only.** This four-example preflight checks that the proposed one-line typed CPT/QE grammar can be represented and decoded exactly by the pinned FLAN-T5-small tokenizer. All examples round-trip byte-for-byte and contain no `<unk>` token. It does not exercise a parser/compiler or ProbLog and has no model, corpus, performance, H1, H2, H3, or historical-causation result.

The immutable JSON output records exact text, token IDs/tokens, decoded text and text hashes. Reproduce with:

```bash
python experiments/r82_typed_ir/tokenizer_preflight.py \
  --model-dir <local-pinned-flan-t5-small-snapshot> \
  --output /tmp/r82-tokenizer-preflight.json
```

The next step is to implement the frozen strict parser/compiler and independently verify literal ProbLog outputs before generating any R82 data. See [R82 plan](../../research/R82_TOKENIZER_COMPATIBLE_TYPED_IR_PLAN.md). Overall research goal remains **ACTIVE**.
