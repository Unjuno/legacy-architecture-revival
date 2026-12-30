# R101 teacher depth-adequacy pilot 001 — attempt 004

**Decision: `FAIL_ADEQUACY`; confirmation NOT_RUN.** The pilot is a prerequisite screen for a later, separate R101 H2/H3 study. It is not an H1/H2/H3 performance result, does not compare serving efficiency, and says nothing about natural-language acquisition or historical failure causes.

## H / T / D / C / U

- **H:** A five-round attention-free relational teacher trained separately for each of three fixed linear rule programs will meet the preregistered development depth-accuracy gate and recover each rule table exactly from 64 two-edge pair probes, across three initialization seeds.
- **T:** Train 9 CPU models on 1,200 fit clusters per program; select checkpoints by development BCE; evaluate 1,200 independent development clusters per program and all 64 ordered relation-pair probes for each model. Input-only and full target/depth audits precede fitting and scoring.
- **D:** All 36 program × depth × seed graph-cluster-bootstrap one-sided simultaneous lower bounds must be ≥0.99, all 9 rule tables must be exactly recovered, and independent audits must have zero errors.
- **C:** The result is bounded by the restricted graph generator, three rule programs, fixed within-program split, this teacher and training recipe, and synthetic symbolic inputs. Strong development fit can reflect the regular planted topology; probe failure may reflect rule-extraction/generalization gaps or learned decision-boundary calibration.
- **U:** No unseen-program confirmation, text extraction, open-domain knowledge, H1, H2 transfer, H3 comparison, full serving-path cost comparison, power, or historical-cause test. Attempts 001–003 are preserved as pre-label implementation/data-generation failures and excluded from this fit.

## Result

The independent pre-label graph audit and independent full target/depth audit both passed with zero errors. There are 3 programs × 2 splits × 1,200 graph clusters (7,200 graph rows total); each graph has 32 nodes, 21 input edges, and the complete 992 ordered non-self candidate pairs per derived head. There are 57,600 target query labels across fit/development. Only the eight selected query rows per graph entered fit/dev evaluation; rule tables, candidate pools, and proof-depth audit sidecars were excluded from serving features. Each model seed was fit separately for each program, producing 86,400 model-query development predictions total.

All **36/36 development accuracy cells passed**. Mean exact query accuracy across cells was 0.999236; cell range 0.997083–1.000000. The registered Bonferroni-adjusted graph-cluster bootstrap lower bounds ranged 0.993333–1.000000. The rule-table probe gate failed for **all 9/9 model/program cells**: exact pair vectors ranged 59–61 out of 64, mean 60.111; correct individual head bits ranged accordingly (mean 251.333/256). Thus the overall preregistered pilot fails even though development depth accuracy passes. There is no confirmation split and no right to claim H2/H3 or efficiency from this screen.

A separate post-run replay recomputed all 86,400 development predictions, all 36 bootstrap lower bounds, and all 576 probe vectors from archived logits and the frozen program tables. It reported `PASS_INDEPENDENT_REPLAY` while reproducing the experiment decision `FAIL_ADEQUACY` and 0/9 exact rule tables. See `r101_teacher_pilot_independent_replay_004.json`.

The post-hoc [probe diagnostic](POSTHOC_DIAGNOSTIC.md) shows most probe failures are missed rule-positive pairs, especially for D1–D3. It identifies a plausible mismatch between the depth-stratified development task and the one-step rule-table probe; this is not a causal finding and does not change the frozen FAIL decision.

## Compute and artifacts

Training ran on CPU only, FP32, PyTorch 2.6.0+cpu, Python 3.12.14, NumPy 2.3.5, one intra-op/inter-op thread, visible CPU quota 4 (cgroup `400000 100000`), AMD EPYC 9V74 80-Core Processor under KVM. Training used 1,959.43 process CPU seconds / 1,961.53 wall seconds; peak process RSS was 308,868 KiB. Each model has 175,505 parameters; nine checkpoint files total 6,471,972 bytes. No energy meter was available. The compute estimate was for this pilot only and is not an architecture speed comparison.

Reproduction commands from the repository root (Python dependencies already present):

```sh
PYTHONPATH=. python scripts/freeze_r101_teacher_pilot.py --out /tmp/r101-freeze.json
PYTHONPATH=. python scripts/smoke_r101_teacher_pilot.py --report /tmp/r101-smoke.json
PYTHONPATH=. python -m experiments.r101_teacher_pilot.generate_inputs --out /tmp/r101-data --freeze /tmp/r101-freeze.json
PYTHONPATH=. python scripts/audit_r101_teacher_pilot_inputs.py /tmp/r101-data --report /tmp/r101-input-audit.json
PYTHONPATH=. python -m experiments.r101_teacher_pilot.label_inputs /tmp/r101-data --prelabel-audit /tmp/r101-input-audit.json
PYTHONPATH=. python scripts/audit_r101_teacher_pilot_labels.py /tmp/r101-data --prelabel-audit /tmp/r101-input-audit.json --report /tmp/r101-full-audit.json
PYTHONPATH=. python -m experiments.r101_teacher_pilot.train --data /tmp/r101-data --out /tmp/r101-models --independent-audit /tmp/r101-full-audit.json
PYTHONPATH=. python -m experiments.r101_teacher_pilot.score --data /tmp/r101-data --models /tmp/r101-models --out /tmp/r101-score --independent-audit /tmp/r101-full-audit.json
PYTHONPATH=. python scripts/replay_r101_teacher_pilot_attempt004.py /tmp/r101-score --data /tmp/r101-data --report /tmp/r101-replay.json
```

The source freeze embedded in `r101_teacher_pilot_code_freeze_attempt004.json` points to commit `05ffa96a1389ede031be6ce335748592b8a519bd`. The independent replay script was added post-score as an audit aid; it does not alter the frozen trainer or score outputs. All source/data/checkpoints, training histories, target audits, raw prediction logits and decision reports are archived in this directory.

## Next step

Do not tune the failed probe using these development outputs. Register a fresh attempt that separates per-program graph-query adequacy from exact rule-table extraction, or revise the task so the probe is a genuine held-out abstraction test with a predeclared adequacy requirement. Before any new data or fit, perform an independent code audit of query/head semantics and feature construction. Any fresh H2/H3 comparison must separately register direct MLP baselines, classical executor, complete-path timing/memory, and fresh confirmation data.
