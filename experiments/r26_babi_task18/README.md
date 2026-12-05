# R26 bAbI Task 18 train-only parser/mechanics audit

This preregistered candidate audit reads exactly the licensed `en-10k/qa18_size-reasoning_train.txt` member and does not access validation or test. It tests the candidate parser/edge mapping against answer labels and annotated support lines; it is not H1, H2, H3, or an efficiency result.

Reproduce after this script and verifier have been committed:

```bash
python experiments/r26_babi_task18/audit_train.py \
  --archive data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz \
  --output results/babi_task18_candidate_20261205_r1/train_only.json
python scripts/verify_r26_babi_task18_train.py \
  --archive data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz \
  --result results/babi_task18_candidate_20261205_r1/train_only.json \
  --output results/babi_task18_candidate_20261205_r1/independent_audit.json
```

The first implementation uses BFS to reconstruct the generator's shortest two-edge relation. The independent verifier uses direct one-edge/two-edge reachability with a separately written parser. Results store only world/query IDs, labels, predictions and support-line references; no sentence text is serialized. The test stays unopened until an H3 protocol and confirmatory runner are committed.
