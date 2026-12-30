# bAbI Task 19 validation feasibility audit

Status: **FEASIBILITY_PASS** for the registered grammar-parser and graph-search assumptions. This is not a confirmatory H3 experiment, does not compare with a learned model, and does not validate complete FAUSTUS/KODIAK.

## Scope and data use

The pinned source archive is Facebook, Inc., bAbI tasks v1.2, licensed CC BY 3.0; see [`data/third_party/babi_v1.2/`](../../data/third_party/babi_v1.2/README.md). The preregistered audit opened only the `en-valid-10k` train and validation members. The training split has 9,000 stories/questions and was used for grammar/schema and coverage only; no fitting occurred. The validation split has 1,000 stories/questions and was scored once. All examples have five fact statements in this split. **No test member was read, hashed, extracted, counted or evaluated.**

The first run stopped on training line 6 because the parser omitted optional “the” in endpoint names; no validation content was opened. A corrected parser then passed feasibility. During report review, a timing field was renamed to clarify that it included answer serialization; the final run is archived here. The intermediate run and both protocol amendments are retained in [`research/R3_BABI_TASK19_FEASIBILITY_PLAN.md`](../../research/R3_BABI_TASK19_FEASIBILITY_PLAN.md) and `results/babi_task19_feasibility_20261204_r2/`.

## Validation result

Both methods return the exact gold direction sequence for all 1,000 validation questions. Each has a story-cluster bootstrap 95% interval of [100%, 100%]; no marker agenda cap was hit.

| Method | Exact match | Search time/query | Graph build + search + answer serialization | End-to-end including parser amortized per query | Mean expansions |
|---|---:|---:|---:|---:|---:|
| Queue BFS | 100.0% | 1.39 µs | 3.26 µs | 21.82 µs | 4.511 |
| Path-marker propagation | 100.0% | 2.15 µs | 4.01 µs | 22.57 µs | 4.908 |

This software path shows BFS was faster; parser amortization dominates both end-to-end means. Timings are single-thread Python 3.12.14 on AMD EPYC 9V74, Linux x86_64. Whole-process peak RSS was 48,492 KiB and includes parsed records and outputs. These are feasibility measurements, not a preregistered H3 speed decision. The marker method is a transparent project-authored simple-path propagation analogue, not the complete FAUSTUS/KODIAK implementation.

## Interpretation and next step

The source-faithful parser and both search methods can solve this fixed-template validation split. This does not demonstrate representation learning or a marker-passing advantage. A lightweight non-attention neural comparator remains to be evaluated on train/validation before deciding whether a held-test H3 comparison is scientifically useful. The held test split remains closed.

## Reproduction

The timing-label-correction protocol and runner were frozen at commit `a1992eeb01b1996d9cb3a75aab7cb03b9e50e6c5` before this repeat:

```bash
python experiments/babi_task19/feasibility.py \
  --run results/babi_task19_feasibility_20261204_r3 \
  a1992eeb01b1996d9cb3a75aab7cb03b9e50e6c5
```

The validation predictions exactly match the preceding successful run byte-for-byte (SHA-256 `f295e6e30bbd83845bdd1f8137fc71577a2c4ff8425d64d31190d9b506ac3cc9`); the rerun only corrects the timing field names and adds CPU metadata. The archive contains validation predictions, exact train/validation member hashes, source archive hash, environment, summary and `SHA256SUMS`. Run `sha256sum -c SHA256SUMS` from this directory. The CC BY 3.0 attribution is Facebook, Inc., bAbI tasks v1.2; cite Weston et al. (2015), arXiv:1502.05698; link the license and indicate any transformations.
