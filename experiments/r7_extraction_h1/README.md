# R7 synthetic extraction H1

Frozen protocol: [`research/R7_SYNTHETIC_EXTRACTION_H1_PLAN.md`](../../research/R7_SYNTHETIC_EXTRACTION_H1_PLAN.md).

`generate.py` creates nonce-entity relational chains, distractor facts and template-disjoint test records. `run.py` compares a frozen exact-cue parser with pinned offline `google/flan-t5-small` triple extraction; both use the same fixed marker-path executor. `scripts/verify_r7_extraction_h1.py` independently recomputes path answers and the registered paired analysis. The teacher is offline and is not an H2 deployment system.

After the preregistration commit, create the deterministic archive:

```sh
python experiments/r7_extraction_h1/generate.py --out results/r7_synthetic_extraction_h1_20261204_r1/inputs
uv venv --python 3.12 .venv-r7
uv pip install --python .venv-r7/bin/python torch==2.6.0 --index-url https://download.pytorch.org/whl/cpu
uv pip install --python .venv-r7/bin/python transformers==4.46.3 sentencepiece==0.2.0
.venv-r7/bin/python experiments/r7_extraction_h1/run.py --examples results/r7_synthetic_extraction_h1_20261204_r1/inputs/test.jsonl --out results/r7_synthetic_extraction_h1_20261204_r1/run
python scripts/verify_r7_extraction_h1.py --examples results/r7_synthetic_extraction_h1_20261204_r1/inputs/test.jsonl --predictions results/r7_synthetic_extraction_h1_20261204_r1/run/predictions.jsonl --environment results/r7_synthetic_extraction_h1_20261204_r1/run/environment.json --out results/r7_synthetic_extraction_h1_20261204_r1/analysis.json
```

Save the exact resolved package versions and CPU wheel hashes before the confirmatory model run. Keep generated archives out of Git until the full audit passes. Preserve any failed attempt under a separate dated directory.

The FLAN candidate screen did not produce parseable extractions. A new follow-up, [R7b](../../research/R7B_REBEL_EXTRACTION_H1_PLAN.md), uses a relation-extraction-specific checkpoint with a frozen relation/direction mapping, fresh validation-seed gate, and test-run guard. Its runner is `run_rebel.py`; verifier is `scripts/verify_r7b_rebel_h1.py`. REBEL's CC BY-NC-SA 4.0 license and full provenance/resource audit are in `research/R7_TEACHER_CANDIDATE_AUDIT.md`.

R7b reproduction (after its preregistration commit):

```sh
python experiments/r7_extraction_h1/generate.py --out results/r7b_rebel_h1_20261204_r1/inputs --validation-seed 20261208
.venv-r7/bin/python experiments/r7_extraction_h1/run_rebel.py --examples results/r7b_rebel_h1_20261204_r1/inputs/validation.jsonl --out results/r7b_rebel_h1_20261204_r1/validation
python scripts/verify_r7b_rebel_h1.py --mode validation --examples results/r7b_rebel_h1_20261204_r1/inputs/validation.jsonl --predictions results/r7b_rebel_h1_20261204_r1/validation/predictions.jsonl --environment results/r7b_rebel_h1_20261204_r1/validation/environment.json --out results/r7b_rebel_h1_20261204_r1/validation/analysis.json
```

Only after `candidate_status` is `PASS_VALIDATION_GATE` may the test runner be invoked. Pass the validation analysis JSON to `run_rebel.py --validation-analysis`; the runner blocks a 1,000-example input if this gate is absent or failed.


R7b validation is complete and fails the preregistered adequacy gate; the R7b test was not run. See [the report](../../results/r7b_rebel_h1_20261204_r1/README.md). Do not repeat or tune these candidates against the held-out split.
