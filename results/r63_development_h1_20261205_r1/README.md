# R63 development data and pre-score audit

Status: **DEVELOPMENT DATA PASS; H1 NOT SCORED YET.** The development corpus was generated only after the H1 preregistration was committed. Model predictions, latency results, and H1 decision do not exist yet. Launcher attempt 001 aborted before model fit; see its preserved partial artifact and error in [`run_001`](run_001/README.md). The corrected preregistered attempt is run 002.

## Frozen corpus

- Preregistration: [`research/R63_DEVELOPMENT_H1_PREREGISTRATION.md`](../../research/R63_DEVELOPMENT_H1_PREREGISTRATION.md)
- Generator: [`experiments/r63_text_to_graph/generate_development_v1.py`](../../experiments/r63_text_to_graph/generate_development_v1.py)
- Independent data verifier: [`scripts/verify_r63_development_v1.py`](../../scripts/verify_r63_development_v1.py)
- Training corpus: R63 attempt 005, SHA-256 `056f0981de9c74792155abf47020761015b8acf2e9109a97c41c697adfcbd777`
- Development seed: `6304`; clusters: 4,800; data: [`development.jsonl`](development.jsonl), SHA-256 `2d8feaa5cdd94e68fa0a149293be60e899f3a3abe951e241dc52c2bb995b5bd8`
- Manifest SHA-256: `3b09e1bf93565b8235fab5e1d22c22eb93b93d26f76afaca144ec4b08204e19b`
- Initial audit report is preserved as [`verification.json`](verification.json). Its schema-cell expectation was copied from a train verifier and is marked invalid for dev; the corrected [`verification_v2.json`](verification_v2.json) passes with zero row-integrity and coverage errors. [`verification_v3.json`](verification_v3.json) additionally pins the registered train/dev hashes and is the latest audit.

The corpus has 100 examples in each of 24 rule schemas × 2 path orientations, 38,400 fact sentences, 4,800 TRUE queries, and 4,800 UNKNOWN queries. Each relation occurs 9,600 times, with 4,800 examples in each tagged direction. All four development templates are used in each family and no train template IDs occur. The verifier confirmed no entity ID overlaps with the 12,000-cluster training corpus and recomputed every one-step label from observed facts and the rule.

The exact text-only rule/query grammar preflight parsed all 4,800 rules and all 9,600 queries correctly. This validates the registered deterministic parser on this generated file; it is not a model result or evidence of general language parsing. The pre-score counts are archived in [`pre_score_parser_preflight.json`](pre_score_parser_preflight.json).

## Reproduction

```sh
python experiments/r63_text_to_graph/generate_development_v1.py \
  --output results/r63_development_h1_20261205_r1/development.jsonl \
  --count 4800 --seed 6304
python scripts/verify_r63_development_v1.py \
  --input results/r63_development_h1_20261205_r1/development.jsonl \
  --train results/r63_train_feasibility_20261205_r5/train.jsonl \
  --report results/r63_development_h1_20261205_r1/verification_v2.json
```

## Next

The only authorized next evaluation is the frozen A/F/B/O H1 run using three seeds. It must use the committed runner and independent replay verifier, preserve every raw fact prediction, and report H1 PASS/FAIL/UNCERTAIN/NOT_RUN under the registered thresholds. Confirmation data remain closed; H2 and H3 require separate registrations.

## Scored H1 result

The frozen development H1 evaluation is complete and independently verified. H1 is **FAIL**: MiniLM B scores 58.375% exact query answers versus cue A 62.198% (paired difference −3.823 percentage points; 95% cluster-bootstrap CI [−4.604, −3.010]). Sparse lexical F scores 67.927%; O's gold-structure diagnostic is 100%. B gets 100% relation accuracy but only 43.568% direction accuracy. Descriptive path timing is not a confirmation speed test. Full results, runtime caveats, failed attempts, raw predictions, and next steps are in [run 006](run_006/README.md). Confirmation remains closed; H2/H3 are separate untested claims.
