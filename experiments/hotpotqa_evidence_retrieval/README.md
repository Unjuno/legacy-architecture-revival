# HotpotQA evidence retrieval pilot

This directory contains the preregistered public-split document-title retrieval pilot. It compares a per-query BM25 ranker with marker propagation over exact title mentions in the same ten supplied paragraphs. It does not run a learned extractor or answer generator.

## Run

The licensed source dataset must remain outside this repository. Download the pinned creator-published file and verify its hash:

```bash
curl -fL 'https://huggingface.co/datasets/hotpotqa/hotpot_qa/resolve/1908d6afbbead072334abe2965f91bd2709910ab/distractor/validation-00000-of-00001.parquet' \
  -o /path/to/distractor-validation.parquet
sha256sum /path/to/distractor-validation.parquet
```

Expected SHA-256: `c20b638ca82b21d04fe12e14ff417ad05153d4d215a65de54497fca4e972f7c6`.

Install the pinned Parquet reader, then run from the repository root with a new result path:

```bash
python -m pip install pyarrow==22.0.0
python experiments/hotpotqa_evidence_retrieval/run_pilot.py \
  --input /path/to/distractor-validation.parquet \
  --out results/hotpotqa_evidence_pilot_YYYYMMDD
```

The runner pins the expected input SHA-256 and fails closed on a different artifact. It saves numeric predictions by dataset ID and context index, timing observations, a summary, and an environment/source manifest. It does not copy question, paragraph, or answer text into the result directory.

Verify a saved run with `python scripts/verify_hotpotqa_evidence.py --input /path/to/distractor-validation.parquet --run results/hotpotqa_evidence_pilot_YYYYMMDD/run_01`, then check the per-run `SHA256SUMS` file.

The protocol and source/rights audit are in `research/R1_HOTPOTQA_EVIDENCE_RETRIEVAL_PLAN.md` and `research/R1_HOTPOTQA_DATASET_AUDIT.md`. The source split is CC BY-SA 4.0; see the result directory's attribution notice before redistributing derived artifacts.
