# R1 HotpotQA supporting-document retrieval pilot

Status: **UNCERTAIN** under the preregistered narrow H3 criterion. This is a public validation-split pilot for document-title evidence retrieval, not blind confirmation or full question answering.

Protocol and provenance: [R1 HotpotQA evidence-retrieval plan](../../research/R1_HOTPOTQA_EVIDENCE_RETRIEVAL_PLAN.md), [dataset and rights audit](../../research/R1_HOTPOTQA_DATASET_AUDIT.md), and [post-run audit](../../research/R1_HOTPOTQA_POST_RUN_AUDIT.md).

## Setup and source

The evaluated data is the creator-published `hotpotqa/hotpot_qa` distractor validation Parquet, pinned to revision `1908d6afbbead072334abe2965f91bd2709910ab`, SHA-256 `c20b638ca82b21d04fe12e14ff417ad05153d4d215a65de54497fca4e972f7c6`. The source data is licensed CC BY-SA 4.0. It is not included here. See [DATA_NOTICE.md](DATA_NOTICE.md) for attribution and redistribution terms.

The pinned split contains 7,405 rows. The eligible bridge subset has 5,899 examples after excluding 19 bridge rows that did not contain exactly ten contexts. No examples were replaced. H1 and H2 were not tested.

## Results

| Method | Exact support-title pair accuracy | Support-title F1 at 2 | Median latency / query | P95 latency / query | Throughput |
|---|---:|---:|---:|---:|---:|
| BM25 over the ten contexts | 31.90% | 62.37% | 0.316 ms | 0.454 ms | 2,930 q/s |
| Title-link marker propagation | 36.26% | 54.09% | 0.882 ms | 1.304 ms | 1,063 q/s |

Marker propagation improved exact two-title set accuracy by **4.36 percentage points** (paired example-bootstrap 95% CI: **+2.66 to +6.05 pp**) but lowered title F1 and was about **2.79× slower** at the median. It missed all exact context-title seeds on 2,018/5,899 examples (34.2%). The graph and BM25 statistics are rebuilt per query; no model or persistent index is used. These results therefore show a quality/latency tradeoff for this exact matching implementation, not a compute-efficiency advantage.

Under the frozen rule, the outcome is **UNCERTAIN**: the quality gain clears the registered threshold, but the latency condition fails. This does not settle broad H3. It is a document retrieval task over the public development split, not answer generation, sentence-proof evaluation, relation extraction, or full FAUSTUS.

## Reproduction and integrity

Install `pyarrow==22.0.0`, download the pinned Parquet file using the command in [`experiments/hotpotqa_evidence_retrieval/README.md`](../../experiments/hotpotqa_evidence_retrieval/README.md), then run:

```bash
python experiments/hotpotqa_evidence_retrieval/run_pilot.py \
  --input /path/to/distractor-validation.parquet \
  --out results/hotpotqa_evidence_pilot_YYYYMMDD/run_01
```

Verify a run with:

```bash
python scripts/verify_hotpotqa_evidence.py \
  --input /path/to/distractor-validation.parquet \
  --run results/hotpotqa_evidence_pilot_20261203/run_02
(cd results/hotpotqa_evidence_pilot_20261203/run_02 && sha256sum -c SHA256SUMS)
```

`run_02/` is the canonical reproducibility archive: the manifest records the committed runner SHA and uses the preregistered bootstrap seed for both intervals. `run_01/` is retained unchanged as the initial run; its manifest records a different latency-bootstrap seed (314160) than the frozen plan (314159). Its predictions and primary accuracy results were independently reproduced; its latency interval is not pooled with run_02. Both archives preserve numeric predictions by source ID/context index and per-query timing/work records without copying HotpotQA text.
