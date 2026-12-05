# R26 bAbI Task 18 R-GCN train-only adequacy

Status: **COMPARATOR_ADEQUACY_PASS; official test unopened.** This is only a gate for a separately registered H3 comparison.

## Frozen setup and source

The committed preregistration and runner are in commit `bbeb24d1b646239fd8fdf69603c644e212f89082`. The runner accessed only `tasks_1-20_v1-2/en-10k/qa18_size-reasoning_train.txt` from the bAbI v1.2 archive (archive SHA-256 `0364ebde659f14d11bc21744516c5ec49d3d06cb692733f66680771244998898`; train member SHA-256 `9e7c15107067d2070170ef12579a8bfe34dfc35a7ac9ebd13f2001dc1a7488f9`). No validation or test member was opened, hashed, parsed or evaluated. The data is attributed to Facebook, Inc. under CC BY 3.0; provenance is documented in [`data/third_party/babi_v1.2/README.md`](../../data/third_party/babi_v1.2/README.md).

The model is a two-layer, width-128 single-relation R-GCN, with a shared root transform, sum aggregation, ReLU, two query-indicator node features, target-node readout and yes/no output. It has no attention, entity-name embeddings, pretrained model or symbolic test-time calls. The fixed story-disjoint split allocates 80% fit, 10% early-stop and 10% score stories per seed. Training used CPU PyTorch 2.6.0, NumPy 2.5.5, one thread, Adam lr=0.001, batch 128, maximum 100 epochs, patience 10 and gradient norm cap 1.0.

## Result

| Seed | Score questions | Best epoch | Score accuracy | Story-cluster bootstrap 95% CI | Checkpoint bytes |
|---:|---:|---:|---:|---:|---:|
| 11 | 997 | 1 | 100.00% | [100.00%, 100.00%] | 138,416 |
| 22 | 993 | 1 | 100.00% | [100.00%, 100.00%] | 138,416 |
| 33 | 996 | 1 | 100.00% | [100.00%, 100.00%] | 138,416 |

Mean and minimum seed scores are both 100.00%, passing the frozen ≥95% mean and ≥90% per-seed adequacy gates. Train-prefix reachability also matched all score labels. All three runs selected epoch 1, illustrating that the released task is highly regular under this input encoding. This is not H3, evidence of an architecture advantage, or evidence about historical failure causes.

An independent verifier uses a separate parser, reconstructs all graph tensors, loads every checkpoint and matches every score-set prediction, grouped split and bootstrap result. [`independent_audit.json`](independent_audit.json) reports PASS, zero errors and 10,000 train examples; test remains unopened. The seed-11 checkpoint is selected for the next comparison by the preregistered lowest-seed tie break. Its SHA-256 is `0d40525a12156a6cc0f281784bd1b0bd457ee6ef231c180406571ee680b193ff`.

## Interpretation and next step

The generated language is parsed into prefix size-order graphs and query endpoints; this does not assess text understanding. The R-GCN's perfect score shows it is an adequate learned comparator on the fixed train holdouts, not that it learned a general size theory. The source generator's `steps=2` discrepancy with released data remains documented in the [candidate audit](../../research/R26_BABI_TASK18_CANDIDATE_AUDIT.md).

The frozen [H3 plan](../../research/R26_BABI_TASK18_H3_PLAN.md) now permits preparing, but not yet running, a separate official-test comparison. That run must commit its dedicated runner and independent verifier, pin this checkpoint hash, isolate each method in a fresh one-thread CPU process, capture `/proc/self/status` `VmHWM`, preserve all test predictions and seven-pass component times, and use the preregistered story-cluster confidence intervals and unchanged decision thresholds. Do not tune this viewed train split or claim test evidence until that frozen run is independently audited.

Exact commands from the frozen runner commit:

```bash
.venv-r7/bin/python experiments/r26_babi_task18/rgcn_adequacy.py \
  --run results/babi_task18_rgcn_adequacy_20261205_r1 bbeb24d1b646239fd8fdf69603c644e212f89082
.venv-r7/bin/python scripts/verify_r26_babi_task18_rgcn.py \
  --archive data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz \
  --run results/babi_task18_rgcn_adequacy_20261205_r1
```

All predictions, checkpoints, split IDs, summaries, environment data, audit output and per-file hashes are preserved in this directory. The independent report itself is included in the updated `SHA256SUMS`.
