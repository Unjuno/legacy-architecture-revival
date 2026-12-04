# bAbI Task 19 feasibility audit

This script parses only the pinned `en-valid-10k` training and validation members from the CC BY 3.0 source archive. It has no test-member path and does not fit a model. The frozen protocol is [`research/R3_BABI_TASK19_FEASIBILITY_PLAN.md`](../../research/R3_BABI_TASK19_FEASIBILITY_PLAN.md).

After the plan, implementation amendment and runner are committed, run from repository root:

```bash
python experiments/babi_task19/feasibility.py \
  --run results/babi_task19_feasibility_YYYYMMDD REGISTERED_COMMIT_SHA
```

The runner checks the source archive SHA-256 and clean registered Git commit, reads only `qa19_train.txt` and `qa19_valid.txt`, and writes validation predictions, story-cluster bootstrap intervals, parser coverage, latency components, environment and checksums. It refuses to overwrite a nonempty result directory. The test split is not opened, hashed, extracted or evaluated.
