# bAbI Task 19 validation feasibility audit, corrected parser timing

Status: **FEASIBILITY_PASS** for the registered parser and graph-search assumptions. This is not confirmatory H3 and does not test learned representation, H1/H2, or complete FAUSTUS/KODIAK.

The audit read only the licensed `en-valid-10k` train and validation members. Training: 9,000 stories/queries, five facts per story, used for parser/schema coverage only. Validation: 1,000 stories/queries, five facts each, scored once. The test member was not read, hashed, extracted, counted or evaluated.

Both methods return the exact gold direction sequence for all 1,000 validation queries (story-cluster bootstrap 95% CI [100%, 100%]); the marker agenda reaches no cap.

| Method | Exact match | Search | Graph build + search + answer serialization | End-to-end, including input parser amortized | Mean expansions |
|---|---:|---:|---:|---:|---:|
| Queue BFS | 100.0% | 1.69 µs | 3.82 µs | 21.78 µs | 4.511 |
| Path-marker propagation | 100.0% | 2.21 µs | 4.33 µs | 22.29 µs | 4.908 |

The end-to-end field now uses input-only decode/fact/query parsing time (17.96 µs per validation question), excluding gold-answer parsing. Search and path serialization remain tiny relative to parser cost. These are Python single-thread measurements on AMD EPYC 9V74, Linux x86_64, Python 3.12.14; whole-run peak RSS is 48,504 KiB and includes retained examples/output records. This does not establish an architecture-level speed advantage. The marker procedure is a project-authored simple-path propagation analogue, not Norvig's complete FAUSTUS/KODIAK implementation.

## Corrections and reproducibility

The prior successful [`r3` run](../babi_task19_feasibility_20261204_r3/README.md) has byte-identical validation predictions (SHA-256 `f295e6e30bbd83845bdd1f8137fc71577a2c4ff8425d64d31190d9b506ac3cc9`), but its end-to-end parser timing included gold-answer parsing and is superseded for deployment-cost interpretation. Accuracy and graph/search outputs are unchanged. The first parser failure and mislabeled timing run remain preserved in earlier archives and amendments.

The corrected input-parser timing code and protocol were frozen in commit `098a22b7a4861d6397eb02016a86526202476926`:

```bash
python experiments/babi_task19/feasibility.py \
  --run results/babi_task19_feasibility_20261204_r4 \
  098a22b7a4861d6397eb02016a86526202476926
```

The archive includes predictions, exact source/train/validation hashes, environment, summary and `SHA256SUMS`. Check with `sha256sum -c SHA256SUMS` from this directory. Data attribution: Facebook, Inc., bAbI tasks v1.2, CC BY 3.0; cite Weston et al. (2015), arXiv:1502.05698.
