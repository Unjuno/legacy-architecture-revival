# bAbI Task 19 sparse-feature MLP comparator adequacy

Status: **COMPARATOR_ADEQUACY_FAIL**. This development run is not a confirmatory H3 result. It uses only the rights-cleared `en-valid-10k` train and validation members; no test member was read, hashed, counted or evaluated.

## Fixed experiment

The one-hidden-layer ReLU MLP was trained on 9,000 examples, selecting width from `{32,64,128}` over three random seeds. Input features were a binary bag of 132 parsed fact-edge and query endpoint tokens; output classes were exact direction sequences. The width was selected by mean exact-match validation accuracy across seeds, with ties favoring smaller width. The 95% adequacy threshold was fixed before fitting.

## Results

| Width | Seed 11 | Seed 22 | Seed 33 | Mean |
|---:|---:|---:|---:|---:|
| 32 | 27.5% | 9.2% | 12.2% | 16.3% |
| 64 | 33.1% | 37.5% | 33.1% | 34.6% |
| 128 | 41.2% | 32.5% | 36.3% | 36.7% |

Selected width 128 remains 58.3 percentage points below the fixed 95% adequacy gate. All seeds report no unseen validation labels. Training converged under sklearn early stopping, although validation accuracy varied substantially by seed at smaller widths. The MLP is **not an adequate comparator** under the registered rule; therefore H3 remains **NOT_RUN** and no test split should be opened under this protocol.

At width 128, parameter storage is 74,288 bytes and serialized model size is 233,408 bytes (seed 33); the learned vocabulary has 132 features. Fit time ranges from 2.08 to 4.18 seconds across width-128 seeds. Model-path inference including sparse feature transformation and answer conversion is approximately 6.7–7.2 µs/question; parser-amortized end-to-end is approximately 13.9–14.6 µs. These are adequacy diagnostics and should not be directly compared as a speed claim: the MLP consumes a pre-parsed edge-token input while BFS constructs a graph, and their feature/search paths differ. Whole-process peak RSS is 150,308 KiB and includes all candidate fits and stored records.

## Failed implementation attempts

The first fit attempt failed in sklearn 1.8.0 early-stopping scoring because string labels with NumPy object dtype triggered `isnan` on a string array. Changing to Unicode strings reproduced the same error. The final run maps the training-only sorted label inventory to integer IDs, then maps predictions back to direction sequences; this leaves the task labels and selection criterion unchanged. Both failed attempts emitted no fit metrics or predictions and accessed no test member. The amendments are retained in the preregistration.

## Reproduction

The corrected runner was frozen at commit `4c1e3756caae3cc3f95df9ec62e44d4ef8fbcea8` before fitting:

```bash
python experiments/babi_task19/mlp_adequacy.py \
  --run results/babi_task19_mlp_adequacy_20261204_r3 \
  4c1e3756caae3cc3f95df9ec62e44d4ef8fbcea8
```

The archive stores all nine model files, every validation prediction, the train/validation hashes, vocabulary, warnings, fit and timing metrics, environment and `SHA256SUMS`. Verify with `sha256sum -c SHA256SUMS` from this directory. Attribution: Facebook, Inc., bAbI tasks v1.2, CC BY 3.0; Weston et al. (2015), arXiv:1502.05698.
