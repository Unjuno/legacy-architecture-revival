# bAbI Task 19 MLP capacity diagnostic

Registered protocol: [`research/R3_BABI_TASK19_MLP_CAPACITY_PLAN.md`](../../research/R3_BABI_TASK19_MLP_CAPACITY_PLAN.md). This validation-only diagnostic uses the exact previously frozen sparse edge/query feature map and parser. It trains widths 256/512/1024 with seeds 11/22/33 and up to 400 iterations. The original adequacy failure remains preserved. No test member is opened or hashed.

After committing protocol and runner in a clean commit, execute from repository root:

```bash
python experiments/babi_task19/mlp_capacity.py \
  --run results/babi_task19_mlp_capacity_20261204_r1 REGISTERED_COMMIT_SHA
```

This may support or reject the single registered capacity alternative only. It is not confirmatory H3 and cannot be used as an efficiency comparison; inference inputs are parsed structured features. All candidate fits, predictions, source digests, metrics, environment and checksums are archived.
