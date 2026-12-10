# R22 FewRel HDC study

Frozen study plan: [`research/R22_FEWREL_HDC_PLAN.md`](../../research/R22_FEWREL_HDC_PLAN.md). Source and rights audit: [`research/R22_FEWREL_HDC_CANDIDATE_AUDIT.md`](../../research/R22_FEWREL_HDC_CANDIDATE_AUDIT.md). Pinned author files and license notes are in [`source_manifest.json`](source_manifest.json).

The train split has been accessed only after the protocol, runner, verifier and source manifest were committed. It was used for the registered train-only feasibility screen; public validation and hidden test were not accessed. Retrieve only `data/train_wiki.json` from the pinned author commit; the download endpoint is `https://raw.githubusercontent.com/thunlp/FewRel/278a2315d2138810a379cd8d5718914dc56e2582/data/train_wiki.json`. Do not retrieve the hidden test. The training run checks Git blob SHA-1 before parsing and makes the deterministic episode manifest:

```bash
python -m pip install -r experiments/r22_fewrel_hdc/requirements.txt
python experiments/r22_fewrel_hdc/runner.py \
  --split train --data /tmp/fewrel_train_wiki.json \
  --output results/fewrel_hdc_20261205_r1/train_only.json
python scripts/verify_r22_fewrel_hdc.py \
  --data /tmp/fewrel_train_wiki.json \
  --archive results/fewrel_hdc_20261205_r1/train_only.json \
  --report results/fewrel_hdc_20261205_r1/train_only_audit.json
```

The train-only run establishes lexical HDC episode feasibility and is not a test of unseen-relation generalization. Validation may be run only after independent audit passes and the contextual-model adequacy gate is defined in the registered protocol. The official hidden test is unreleased. H2 and attention-free deployment are out of scope.
