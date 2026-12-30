# R119: active versus random DFA membership acquisition

Status: **registered numerical gate passed (`SUPPORTS_ACTIVE_ACQUISITION`); independent route audit PASS; fresh test data NOT_GENERATED**.

## Design

A fresh deterministic sample of 1,536 distinct minimal canonical four-state DFAs from the 56,014-structure grammar was partitioned into three 512-task blocks. For each task, both arms began from the same 12 random membership queries. At total budgets Q=12,16,24,32, the random arm added random unused words. The active arm selected the unused word that most evenly split the current grammar-consistent candidate set, with smallest word ID as tie-break; when no split remained, it selected the smallest unused word. Both arms used the same fixed candidate filter and lexicographic-first consistent DFA as final selector. The oracle supplied only requested membership answers. No fitted model, generator, or external service was used.

## Results

| Total membership budget | Random exact recovery | Active exact recovery | Random unique candidate | Active unique candidate |
|---:|---:|---:|---:|---:|
| 12 | 103/1,536 (6.7%) | 103/1,536 (6.7%) | 17/1,536 (1.1%) | 17/1,536 (1.1%) |
| 16 | 339/1,536 (22.1%) | 636/1,536 (41.4%) | 174/1,536 (11.3%) | 466/1,536 (30.3%) |
| 24 | 707/1,536 (46.0%) | 1,523/1,536 (99.2%) | 501/1,536 (32.6%) | 1,515/1,536 (98.6%) |
| 32 | 930/1,536 (60.5%) | 1,536/1,536 (100%) | 725/1,536 (47.2%) | 1,536/1,536 (100%) |

At the registered primary Q=24 endpoint, active−random exact recovery was +52.15 pp (95% CI +47.85 to +56.45) in block 1, +55.08 pp (+50.59 to +59.38) in block 2, and +52.15 pp (+47.85 to +56.45) in block 3. All block means exceed the +5 pp threshold and all interval lower bounds exceed zero. This is strong evidence in this synthetic grammar that spending the same number of oracle memberships on adaptive balanced-split queries can resolve structure ambiguity much better than random query acquisition.

## Cost and limits

Full route includes query selection, oracle membership, candidate update, and final selection. Process CPU was 40.87 s, wall time 40.88 s, peak RSS 166,212 KiB. One-time grammar and packed-table construction are included in run totals; task-file build took 2.38 s wall time separately. At Q=24, route median was 0.45–0.52 ms for random and 14.58–15.23 ms for active; p95 was 9.63–13.56 ms and 25.43–26.06 ms, respectively. Active query search is substantially more expensive in CPU time, though it used the same oracle-call budget. Energy and money were not measured. Host: Python 3.12.14, NumPy 2.3.5, Intel Xeon Platinum 8573C, CPU only.

**Sampling limitation:** the three blocks are disjoint chunks of one 1,536-structure sample drawn without replacement, not three independently seeded draws. The registered per-block paired intervals and numeric gate pass, but the all-block pattern is not three independent replications. Treat R119 as a strong development screen and replicate with independently sampled blocks before making a broader claim. The grammar is finite, all strings have length at most 8, targets are synthetic and uniform over the canonical catalog, and the active policy explicitly searches the full grammar. No historical failure cause or modern-model comparison follows.

The independent verifier rebuilt the grammar and task sample, reconstructed every initial query and random sequence, recomputed the adaptive split choice at every step, checked all candidate sets and exact language outcomes across 3,072 policy routes, and passed `PASS_R119_DATA_AND_ROUTE_AUDIT`. No test rows were generated.

## Preserved attempt001 failure

Attempt001 used the same preregistered method but completed route computation and then failed before writing output because the summary reader referenced timing data at the wrong nesting level. The first task file and failure log remain in the sibling attempt001 directory. Amendment 001 fixes only aggregation and requires a separate attempt002 task file bound to the corrected runner.

## Reproduction

```sh
python experiments/faustus_minimal/dfa_reconstruction/r119_adaptive_membership_acquisition.py build --out results/r119_adaptive_membership_acquisition_20261226_attempt002/tasks.json
python experiments/faustus_minimal/dfa_reconstruction/r119_adaptive_membership_acquisition.py run --data results/r119_adaptive_membership_acquisition_20261226_attempt002/tasks.json --out-dir results/r119_adaptive_membership_acquisition_20261226_attempt002/run001
python scripts/verify_r119_adaptive_membership_acquisition.py --data results/r119_adaptive_membership_acquisition_20261226_attempt002/tasks.json --summary results/r119_adaptive_membership_acquisition_20261226_attempt002/run001/summary.json --routes results/r119_adaptive_membership_acquisition_20261226_attempt002/run001/routes.json --out results/r119_adaptive_membership_acquisition_20261226_attempt002/run001/independent_audit.json
```

Raw task rows, per-task policy/query outputs, summary, audit, and hashes are preserved here.
