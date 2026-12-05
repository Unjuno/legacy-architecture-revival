# R26 bAbI Task 18 train-only parser/mechanics audit

This candidate audit reads exactly the licensed `en-10k/qa18_size-reasoning_train.txt` member and does not access validation or test. r1 is preserved as a failed full-world/exact-two-hop attempt. r2 streams facts by query time and evaluates transitive reachability in the available prefix, with a separate support-orientation check. This is train-only candidate triage, not H1, H2, H3, or an efficiency result. The generator source and released train member have an unresolved shortest-path detail; see the [candidate audit](../../research/R26_BABI_TASK18_CANDIDATE_AUDIT.md).

Reproduce after this script and verifier have been committed:

```bash
python experiments/r26_babi_task18/audit_train_v2.py \
  --archive data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz \
  --output results/babi_task18_candidate_20261205_r1/train_only.json
python scripts/verify_r26_babi_task18_train_v2.py \
  --archive data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz \
  --result results/babi_task18_candidate_20261205_r1/train_only.json \
  --output results/babi_task18_candidate_20261205_r1/independent_audit.json
```

The first implementation uses BFS to reconstruct the generator's shortest two-edge relation. The independent verifier uses direct one-edge/two-edge reachability with a separately written parser. Results store only world/query IDs, labels, predictions and support-line references; no sentence text is serialized. The test stays unopened until an H3 protocol and confirmatory runner are committed.
