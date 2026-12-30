# bAbI Task 19 sparse-feature MLP capacity diagnostic

Status: **COMPARATOR_ADEQUACY_FAIL**. This is a development diagnostic, not confirmatory H3. The run used only the rights-cleared v1.2 train (9,000 questions) and validation (1,000 questions) members. The test member was not read, hashed, counted or evaluated.

The frozen feature map is a binary bag of parsed directed-edge tokens and query endpoints (132 features). A one-hidden-layer ReLU MLP was trained at widths 256/512/1024, with seeds 11/22/33, using the registered Adam settings and at most 400 iterations. Candidate selection used mean exact validation accuracy; the 95% adequacy gate was fixed before this run.

| Width | Seed 11 | Seed 22 | Seed 33 | Mean |
|---:|---:|---:|---:|---:|
| 256 | 39.9% | 43.5% | 38.4% | 40.6% |
| 512 | 42.9% | 44.7% | 44.1% | 43.9% |
| 1024 | 45.2% | 45.8% | 45.9% | 45.6% |

The best width misses the threshold by 49.4 percentage points. All nine seed-specific story-cluster bootstrap 95% intervals are stored in `summary.json`; all exclude 95%. Width 1024 uses 593,968 parameter bytes, 1,791,248–1,792,096 serialized bytes, and 5.39–8.77 s fit time. Model-path inference including sparse feature transformation is 7.73–8.12 µs/question; parser-amortized end-to-end is 15.02–15.41 µs/question. The corresponding width-128 screen used 74,288 parameter bytes and roughly 6.06–6.79 µs model-path time, while reaching only 36.7% mean validation accuracy. These timings are diagnostics only: both neural screens and BFS have different execution paths and these figures do not form a controlled speed comparison. Whole-process peak RSS is 158,088 KiB, including all candidates and retained data/results.

Under the preregistered stopping rule, the capacity alternative is **not supported**, and this sparse bag-feature + single-hidden-layer MLP family is parked on this split. This does not show that lightweight neural models generally fail, and it does not test the classical algorithm. The earlier width-32/64/128 failure remains separately archived. H3 remains **NOT_RUN**; Task 19 test remains closed. The two failed short-commit invocations (rejected before data access by the runner's full-SHA check) are not fit attempts and generated no outputs.

## Reproduction

The runner was committed at `a8f5d8a39fb3e30a2dd7e679e2626b0fc00b395d` before execution:

```bash
python experiments/babi_task19/mlp_capacity.py \
  --run results/babi_task19_mlp_capacity_20261204_r1 \
  a8f5d8a39fb3e30a2dd7e679e2626b0fc00b395d
```

All nine model files, validation predictions, member digests, environment, metrics and `SHA256SUMS` are retained. Check with `sha256sum -c SHA256SUMS` from this directory. Attribution: Facebook, Inc., bAbI tasks v1.2, CC BY 3.0; Weston et al. (2015), arXiv:1502.05698.
