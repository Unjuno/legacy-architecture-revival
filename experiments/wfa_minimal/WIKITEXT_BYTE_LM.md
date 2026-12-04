# WikiText-2 byte-level WFA screen

The implementation follows the frozen protocol in [research/R2_WIKITEXT_CHARACTER_LM_PLAN.md](../../research/R2_WIKITEXT_CHARACTER_LM_PLAN.md).

It trains a two-state stochastic WFA using a C Baum–Welch kernel and fits a byte 5-gram modified Kneser–Ney baseline in Python. The selected systems are scored in isolated subprocesses. WikiText-2 files are downloaded from the pinned Hugging Face revision into an external cache (default `/tmp/legacy_wikitext2_cache`); source text and fitted models are not written to the repository.

Before any dataset fetch, run the synthetic fixture:

```bash
python experiments/wfa_minimal/wikitext_byte_lm.py --self-check
```

Install the pinned Python dependencies with:

```bash
uv pip install -r experiments/wfa_minimal/requirements_wikitext.txt
```

Only after this runner and protocol are committed, reproduce the study with:

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  python experiments/wfa_minimal/wikitext_byte_lm.py \
  --cache /tmp/legacy_wikitext2_cache \
  --out results/wikitext_byte_lm_20261204
```

The runner hashes each Parquet split before parsing it, verifies row and article-group counts, selects smoothing from train/validation only, and opens test after selection. It archives numeric per-article losses and system metadata, never corpus text or checkpoints. Temporary model files for isolated benchmarks are deleted at process exit.
