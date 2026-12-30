# R83 clean environment replay r1

Date: 2026-12-07. **PASS_CLEAN_ENVIRONMENT_AND_FEATURE_SHAPE; no corpus or quality score.** A temporary Python 3.12 environment was created, synchronized from the hash-pinned R83 lock, and used to replay the hand-authored mechanics fixture and BGE ordered-span shape smoke.

## H / T / D / C / U

- **H:** the frozen R83 CPU dependency lock can be installed cleanly and supports the authored executor fixtures plus the pinned local BGE feature path.
- **T:** create a temporary CPython 3.12.14 venv; `uv pip sync --index-strategy unsafe-best-match` from `requirements-lock.txt`; run `python -m experiments.r83_logic_inference.mechanics_fixture`; run `scripts/r83_feature_pooling_smoke.py` on the local pinned BGE assets.
- **D:** all 29 locked package versions install; mechanics fixture passes six closure cases, three rule roundtrips and three malformed-input rejections; four authored strings produce finite `[4,1152]` ordered CLS/span vectors.
- **C:** this checks installation and tensor mechanics only. It does not validate semantic quality, generator/verifier parity on the final full split, model quality, speed, memory efficiency relative to a baseline, or H1/H2/H3.
- **U:** no generated split, head, prediction set, score, confirmation data or performance comparison was created.

## Environment and assets

- Python: 3.12.14
- Lock SHA-256: `5a07e147b1af7f838f24098a7e2272b244cfaa3a0b244d4c368da80f278b89ce`
- R83 model asset manifest SHA-256: `091e2850d62689bdb0183e482d856ecc0c35db4b8873592c1c0826ce0fb793bc`
- BGE model: `BAAI/bge-small-en-v1.5`, revision `5c38ec7c405ec4b44b94cc5a9bb96e735b38267a`; all eleven manifest assets were checked against local file hashes and sizes.
- Feature smoke reported finite shape `[4,1152]`, `quality_scored=false`, 477,708 KiB process peak RSS and a 0.058-second first batch. These are smoke-run diagnostics only, not benchmark timings or a speed/memory claim.
- Model files remained outside the repository; the temporary venv was deleted after the replay; no model artifact or data payload was committed.

## Reproduction

```bash
uv venv .venv-r83 --python 3.12
uv pip sync --index-strategy unsafe-best-match --python .venv-r83/bin/python experiments/r83_logic_inference/requirements-lock.txt
.venv-r83/bin/python -m experiments.r83_logic_inference.mechanics_fixture
.venv-r83/bin/python scripts/r83_feature_pooling_smoke.py --model-dir /path/to/pinned/BAAI-bge-small-en-v1.5
```

This establishes environment reproducibility for the pre-data path only. R83 remains **PRE-DATA / NOT_REGISTERED**; independent cue-semantic review, scorer/adjudicator review and final source hash freeze remain. Overall objective remains ACTIVE.
