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

## R-GCN adequacy preregistration

The prefix-aware train audit now independently passes 10,000/10,000 rows; it is a mechanics/oracle check only. The next stage is frozen in [R26 H3 plan](../../research/R26_BABI_TASK18_H3_PLAN.md): three two-layer attention-free R-GCNs trained on disjoint story groups (80% fit, 10% early stop, 10% score), with a fixed 95% mean / 90% per-seed adequacy gate. The runner reads the Task 18 train member only. Its independent verifier rebuilds train features and replays all saved score predictions. This screen cannot access the official test and does not itself establish H3.

After the protocol and scripts are committed at a clean commit, reproduce with:

```bash
python experiments/r26_babi_task18/rgcn_adequacy.py \
  --run results/babi_task18_rgcn_adequacy_20261205_r1 <REGISTERED_COMMIT>
python scripts/verify_r26_babi_task18_rgcn.py \
  --archive data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz \
  --run results/babi_task18_rgcn_adequacy_20261205_r1
```

The score holdout is viewed once by this fixed protocol. Preserve the full archive whether it passes or fails; do not tune on it. Only a pass plus a separately committed H3 protocol and resource-measurement harness can justify opening the official test.

The fixed run now **passes comparator adequacy**: all three score splits are 100.00% (997/993/996 questions); the independent checkpoint replay has zero mismatches. Full outputs and the exact seed-11 checkpoint digest are preserved in [`results/babi_task18_rgcn_adequacy_20261205_r1`](../../results/babi_task18_rgcn_adequacy_20261205_r1/README.md). The Task 18 test remains unopened; no H3 claim has been tested.

Runtime: Python 3.12.14, CPU PyTorch 2.6.0 and NumPy 2.5.5; see [`requirements-lock.txt`](requirements-lock.txt). This environment already exists as `.venv-r7` in the research workspace; no paid API or external compute is used.

## Frozen test confirmation

The candidate gate passed and the separate [H3 confirmation protocol](../../research/R26_BABI_TASK18_H3_CONFIRMATION_PLAN.md) is now frozen with a seed-11 checkpoint hash, three isolated one-thread workers, 7 paired passes, story-cluster confidence intervals, and `/proc/self/status` peak RSS. The runner refuses a dirty checkout, a different commit, changed source archive or changed checkpoint and refuses to overwrite nonempty output. **Do not run the coordinator until this plan, runner and independent verifier are committed and `git status` is clean.** The committed run command is:

```bash
.venv-r7/bin/python experiments/r26_babi_task18/h3_confirm.py \
  --run results/babi_task18_h3_20261205_r1 --registered-commit <FULL_COMMIT_SHA>
```

After the run, independently replay it with:

```bash
.venv-r7/bin/python scripts/verify_r26_babi_task18_h3.py \
  --archive data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz \
  --run results/babi_task18_h3_20261205_r1
```

Before freezing, the paired parsers, marker/BFS/oracle and R-GCN checkpoint passed a three-query synthetic fixture; see [`R26 mechanics preflight`](../../results/babi_task18_h3_mechanics_20261205_r1/README.md). The fixture does not open a bAbI member.


## Frozen H3 result

The one preregistered test run is archived at [`results/babi_task18_h3_20261205_r1`](../../results/babi_task18_h3_20261205_r1/README.md). Marker, BFS and the adequate seed-11 R-GCN all score 100% on 1,000 questions. Marker meets the narrow H3 criteria: 236.18× full-path speed advantage over R-GCN (story-bootstrap 95% CI 228.44–243.08), with 28,672 KiB peak RSS and zero learned bytes versus R-GCN 214,616 KiB and 138,416 checkpoint bytes. BFS is slightly faster than marker. Independent audit PASS. H1/H2 and historical causes remain untested; the released test is closed to tuning and this result does not complete the overall research program.
