# bAbI Task 19 MLP adequacy screen

The registered protocol is [`research/R3_BABI_TASK19_MLP_ADEQUACY_PLAN.md`](../../research/R3_BABI_TASK19_MLP_ADEQUACY_PLAN.md). It uses the pinned CC BY 3.0 source archive and reads only the train and validation members; it never opens or hashes test content.

The runner trains nine fixed one-hidden-layer scikit-learn MLP candidates on 9,000 training examples, selects width by mean accuracy over three seeds on the 1,000 validation examples, and applies the fixed 95% comparator adequacy gate. Inputs are binary bag-of-feature vectors for parsed directed facts and query endpoints. Output classes are exact direction sequences. This is a learned comparator over structured input, not a raw-text parser and not confirmatory H3.

After committing the protocol and runner, run from repository root:

```bash
python experiments/babi_task19/mlp_adequacy.py \
  --run results/babi_task19_mlp_adequacy_YYYYMMDD REGISTERED_COMMIT_SHA
```

The new run directory stores all candidate model files, validation predictions, source split hashes, fit/latency/resource metrics, environment, and checksums. It refuses to overwrite a nonempty directory and requires the registered commit to match a clean worktree.
