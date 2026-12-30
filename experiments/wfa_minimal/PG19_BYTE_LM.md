# PG-19 byte-level WFA screen

This run follows the [PG-19 protocol](../../research/R2_PG19_SCREEN_PLAN.md), including its logged pre-fit train-sample rule refinement. It downloads the pinned PG-19 book assets into an external cache, deterministically selects complete training books under the 16 MiB cap (stopping when less than 64 KiB remains), selects WFA and n-gram settings on the full 50-book validation split, and opens the 100-book test split only after those settings are fixed. It stores source hashes, metadata, and numeric per-book metrics, but no book text or fitted checkpoints in Git.

The runner reuses the checked WFA Baum–Welch kernel and byte 5-gram implementation from `wikitext_byte_lm.py`. It measures isolated-process scoring with local source-file reads included. This remains a two-method, byte-level H3 screen; it does not measure teacher transfer or H1/H2.

Run the synthetic mechanics check before data access:

```bash
python experiments/wfa_minimal/pg19_byte_lm.py --self-check
```

After this runner and the protocol are committed, install the pinned WFA dependencies and run:

```bash
uv pip install -r experiments/wfa_minimal/requirements_wikitext.txt
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  python experiments/wfa_minimal/pg19_byte_lm.py \
  --cache /tmp/legacy_pg19_cache \
  --out results/pg19_byte_lm_20261204
```

The first run requires network access to the immutable Hugging Face manifests and public Google Storage book assets. The complete 11.7 GB PG-19 training corpus is not fetched: only deterministic train books up to the registered cap and the fixed validation/test books are downloaded. Set `--cache` outside the repository. Preserve the immutable output directory; use a new path for any rerun.
