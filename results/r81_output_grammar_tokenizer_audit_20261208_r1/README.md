# R81 output grammar tokenizer audit r1

Status: **EXPLORATORY / DATA-FREE / NO GRAMMAR FROZEN.** This audit addresses the known R81 development failure mechanism only: the pinned FLAN-T5 tokenizer maps JSON braces and XML angle brackets to `<unk>`. It evaluates eight hand-authored CPT/QE strings with the exact pinned tokenizer revision. It does not access R81 corpora, train or invoke a model, measure performance, or authorize a new data run.

| Grammar | QE tokens / UNK / exact round trip | CPT tokens / UNK / exact round trip |
|---|---:|---:|
| JSON (current) | 55 / 2 / no | 57 / 2 / no |
| XML tags | 47 / 8 / no | 57 / 10 / no |
| Compact delimited | 21 / 0 / yes | 22 / 0 / yes |
| Typed line tags | 16 / 0 / yes | 23 / 0 / yes |

Both line-oriented forms avoid unknown tokens on these examples; typed line tags use fewer tokens for the QE fixture, while compact delimited is one token shorter for the CPT fixture. This is not sufficient to select a grammar. Parser determinism, malformed/duplicate fields, escaping, semantic mapping, all registered structures, and independent human review remain to be specified and checked before any fresh corpus generation. A post-failure serializer change plus a fresh, frozen development corpus is required; this finding does not rescue attempt 001 or justify confirmation access.

## Reproduction

```bash
python scripts/audit_r81_output_grammar.py \
  --output results/r81_output_grammar_tokenizer_audit_20261208_r1/audit.json
```

Model/tokenizer: `google/flan-t5-small`, revision `0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab`; Transformers 4.46.3. The machine-readable report records the exact strings, decoded forms, token counts and unknown-token counts. Its SHA-256 is `57f2da3d56f1af240bbb1c0a28cb726bd5ab9179ad2725c4b91ff6a136c39109`.

## H/T/D/C/U

- **H:** A tokenizer-compatible, unambiguous line grammar can represent the frozen typed IR without unknown tokens, allowing a future fresh development attempt to test the representation hypothesis.
- **T:** Eight synthetic strings (two per grammar per record type) were encoded and decoded by the exact pinned tokenizer. No model or dataset was used.
- **D:** Exploratory result only. Advance to a new preregistration only after grammar design, round-trip/parser/mechanics checks, independent semantic review, clean freeze and fresh split generation are specified. No R81 H1 gate changed.
- **C:** The serializer is only one of several possible failures; target syntax may not be the causal performance bottleneck. Short token length does not imply learnability or correct execution.
- **U:** Tiny fixture coverage; no training, accuracy, uncertainty, efficiency, natural-language evidence, or independent reviewer judgment.
