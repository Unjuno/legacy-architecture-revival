# R30 fresh independent replay r1

Date: 2026-12-07. **Independent verifier rerun PASS; same report bytes as original audit.**

## Outcome

The R30 verifier was rerun in a fresh Python 3.12 environment. It reloaded the official FewRel training and public validation files from the pinned author commit, verified their exact SHA-256 and Git blob identity, re-embedded all 6,186 unique sentences with the pinned MiniLM ONNX files, independently reconstructed all 120 episodes / 6,000 query predictions, refit the registered comparator, replayed all 20,000 bootstrap draws, and reproduced the original report byte-for-byte.

Original and fresh report SHA-256: `7ead24f8f0f5ed2d9bce45d1639b03ee9a8ece60657bb095307bfdad69fab12f`.

| Result | Reproduced value | Decision |
|---|---:|---|
| A lexical HDC accuracy | 70.3667% | comparator |
| B MiniLM→HDC accuracy | 78.1667% | H1 validation improvement |
| C logistic head on same hypervectors | 80.1500% | comparator |
| B−A class-macro hierarchical difference | +7.6805 pp, 95% CI [+1.4075, +13.7604] | `H1_PASS_PUBLIC_VALIDATION` |
| B−C difference | −1.9906 pp, 95% CI [−5.1619, +0.4692] | noninferiority not shown |
| C/B complete-path time ratio | 1.06163×, 95% CI [1.05690, 1.06620] | fails 2× H3 threshold |

**Interpretation unchanged:** this validates an H1 representation improvement for the registered public FewRel validation task, and a narrow H3 speed failure for this MiniLM-to-HDC setup. It does not establish H2, attention-free inference, a 2× runtime improvement, or historical failure causation. FewRel hidden test was not accessed.

## Reproduction

Dataset bytes were fetched only from the pinned official URLs and checked before parsing:

- train: 14,298,985 bytes; SHA-256 `8e9e58a05d559be773cbe18a8d4a16ba17e6d397663f9f05a056f894a94b92c1`; Git blob `4fee283724b455bab1fcbf76bfdef02283bb44f5`.
- public validation: 3,534,147 bytes; SHA-256 `76bb44c2485b6faed358a3ce040eadafcc8a8835245cd7e6afc1bef672d4a0bf`; Git blob `fe103ba5f52de1f0c070d66c7a8ba9de20c9f96c`.

The pinned model was fetched from `sentence-transformers/all-MiniLM-L6-v2`, revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`; all seven files in `experiments/r18_minilm_h1/model_manifest_v1.json` matched size and SHA-256. Dependencies came from the hash-locked R24/R18 lock.

```bash
uv venv /tmp/r30-audit-venv --python 3.12
uv pip install --python /tmp/r30-audit-venv/bin/python \
  -r experiments/r24_fewrel_minilm_hdc/requirements-lock.txt
python scripts/verify_r30_fewrel_validation_hdc.py \
  --data /tmp/r30-audit/data/val_wiki.json \
  --train-data /tmp/r30-audit/data/train_wiki.json \
  --model-dir /tmp/r30-audit/model \
  --archive results/fewrel_validation_hdc_20261205_r1/validation_predictions.json \
  --report /tmp/r30-audit/independent_audit.json
```

Environment package versions matched the archived audit: Python 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0 and ONNX Runtime 1.32.0. Full report: [`independent_audit.json`](independent_audit.json). No new latency or memory claim is made from this replay; its purpose is independent reproducibility. The source prediction and original audit archives were not overwritten.
