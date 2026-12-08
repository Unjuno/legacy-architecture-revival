# H1 tokenizer-offset BIO decoder mechanics, r1

Date: 2026-12-08. Status: **PASS_MECHANICS_ONLY**.

Source review found the existing synthetic BIO helper concatenates token spellings. That cannot be assumed valid for MiniLM subword tokenization. The new serving decoder reconstructs typed symbols from original-text character offsets and fails closed on malformed spans.

The hand-authored fixture passed both supported relation types with symbols split across multiple subword-like offsets and zero-width special/padding offsets. It rejected continuation-without-begin, a typed special token, and an out-of-range offset. The archived report records each case. The fixture does not call the pinned tokenizer, MiniLM, or a trained tag head; it is not a tokenizer alignment or H1 result. No registered data were generated or read.

Reproduce from the repository root:

```bash
python -m py_compile experiments/controlled_property_inheritance/runtime.py scripts/mechanics_controlled_property_offset_bio.py
python scripts/mechanics_controlled_property_offset_bio.py
```

See the [implementation audit](../../research/CONTROLLED_PROPERTY_INHERITANCE_IMPLEMENTATION_AUDIT_001.md). H1/H2/H3 remain NOT_RUN; the overall objective remains ACTIVE / NOT COMPLETE.
