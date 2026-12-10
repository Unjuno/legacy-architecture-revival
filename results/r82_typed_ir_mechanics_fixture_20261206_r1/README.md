# R82 tokenizer-compatible record mechanics fixture

Status: **INDEPENDENT ORACLE MATCH — mechanics only.** The strict R82 parser accepts the frozen compact record grammar and compiles it through the shared validated ProbLog compiler. Four hand-computable queries match an independently implemented literal-program oracle under ProbLog 2.3.0. Four malformed record forms (extra field, duplicate evidence, invalid value, noncanonical probability) are rejected. The companion tokenizer fixture passes four encode/decode round-trips without unknown tokens.

| Query | Expected | Independent ProbLog | Absolute error |
|---|---:|---:|---:|
| P(road=true \| weather=true) | 0.8 | 0.8 | 0 |
| P(road=true \| weather=false) | 0.1 | 0.10000000000000002 | 1.39e-17 |
| P(road=true) | 0.59 | 0.59 | 0 |
| P(weather=true) | 0.7 | 0.7 | 0 |

The verifier does not import the R82 parser/compiler and reconstructs literal source rules and query clauses. Fixture and implementation hashes are in `manifest.json`; the independent result is in `independent_verification.json`. This does not validate a corpus builder, model route, natural-language generalization, efficiency, H1/H2/H3, or historical failure cause.

Reproduce from the repository root:

```bash
python experiments/r82_typed_ir/mechanics_fixture.py --output /tmp/r82-mechanics
python experiments/r82_typed_ir/verify_mechanics.py \
  --fixture /tmp/r82-mechanics/fixture.json \
  --output /tmp/r82-mechanics/independent_verification.json
```

Next: freeze the committed implementation and protocol, independently audit fresh fit/development data, and only then train paired model seeds. Overall goal remains **ACTIVE**.
