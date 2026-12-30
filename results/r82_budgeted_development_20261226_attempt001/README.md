# R82 budgeted typed-record screen, attempt001

Status: FAIL_ADEQUACY; early stop after paired seed101. Fit/development synthetic data only; no confirmation data. This is one development screen, not confirmation or a broad architecture result.

## Frozen H/T/D/C/U

H: On fresh generated Bayesian networks, B typed-record output improves numeric accuracy by >=5 percentage points over paired A direct ProbLog, every B seed is >=95% solver-valid, and B accuracy is >=50%.

T: Nine fit networks (200 QEs each), sixteen development networks (64 QEs each; 1,024 total), two epochs, same pinned FLAN-T5-small and ProbLog route, methods A/B, seeds 101/113/127. Stop after seed101 if B validity <95%.

D: O oracle exact; each B seed validity >=95%; B accuracy >=50%; paired mean B-A >=5 pp. Observed B seed101 validity 4.8828%, so the conjunction fails and seeds 113/127 were not run.

C: Nine fit structures and two epochs may underfit; full-network execution requires each CPT premise to compile; A may be inadequate; synthetic grammar is narrow; good QE records may be blocked by CPT errors.

U: One seed, 16 network clusters, no seed uncertainty/full bootstrap; synthetic only; no confirmation, H2/H3, broad efficiency or historical-cause claim.

## Data and independent audit

Built at registered source commit 1b8154210e2eb971ffcb72d1be567768d0f8d55b. New aliases/templates were checked against old attempt002 metadata before generation. Builder produced 1,861 fit rows and 1,142 development rows, including 1,024 QEs in four balanced 256-row novelty cells. Independent audit passed: all 1,024 gold ProbLog replays matched; no fit answer leakage; 3,003 typed targets round-tripped through the pinned tokenizer; zero unknown target tokens. Raw data and audit are in data/.

## Paired seed101

| Metric | A direct ProbLog | B typed record |
|---|---:|---:|
| QE target exact | 251/1,024 (24.51%) | 939/1,024 (91.70%) |
| CPT target exact | 0/118 | 26/118 (22.03%) |
| CPT records parser-valid | n/a | 70/118 (59.32%) |
| QE records parser-valid | n/a | 955/1,024 (93.26%) |
| Full network solver-valid QEs | 195/1,024 (19.04%) | 50/1,024 (4.88%) |
| Numeric answers correct | 6/1,024 (0.59%) | 5/1,024 (0.49%) |
| Full-path serving seconds | 738.77 | 715.36 |
| Throughput QEs/s | 1.386 | 1.431 |

Both verifiers replayed the gold oracle exactly. A/B share the same attention model and CPU backend; the approximately 1.03x serving ratio misses the 2x threshold and is not a classical-executor speed result. Model payload: 307,844,608 bytes each. Whole-process peak RSS, including training: A 3,200,249,856 bytes; B 3,088,125,952 bytes.

Failure attribution: 955 B QE records parsed and 939 matched exactly, but only 70/118 CPTs parsed and only 1/16 networks had every CPT parse. Thus 974/1,024 full queries failed at premise assembly and 50 reached numeric ProbLog. This is post-hoc attribution, not a new gate or causal claim. Raw runs and partial gate are archived.

## Cost and limitations

Intel Xeon Platinum 8573C, 5 logical CPUs, 2 training / 1 serving thread, FP32 CPU; torch 2.6.0+cpu, transformers 4.46.3, tokenizers 0.20.3, sentencepiece 0.2.0, ProbLog 2.3.0, safetensors 0.4.5, numpy 2.3.5. No GPU/API/energy meter.

Data build: 12.82 s wall (8.76 user + 3.83 system CPU). Independent audit: 16.20 s wall (11.95 user + 4.58 system CPU). Summed epoch wall: A 1,752.87 s; B 1,673.75 s. Verification serving includes tokenization, generation, compile, assembly and ProbLog inference. Model-fit process CPU was not captured; run_manifest.fit_seconds_this_process is summed epoch wall time, not CPU. Checkpoints are not in Git (923,797,337 bytes each); their SHA-256 stays in run manifests.

R82 development H1: FAIL_ADEQUACY on solver-validity and accuracy gates. Full three-seed aggregate/bootstrap NOT_RUN; H1 confirmation NOT_RUN; H2/H3 NOT_TESTED. No old R82 output was repaired, tuned or reused.

## Reproduction

From clean registered commit with the pinned local model:
1. experiments/r82_budgeted/build_development.py --stage development --registered-commit 1b8154210e2eb971ffcb72d1be567768d0f8d55b --output /tmp/r82-budgeted-dev-attempt001
2. experiments/r82_budgeted/audit_data.py --data-dir /tmp/r82-budgeted-dev-attempt001 --tokenizer-dir /tmp/legacy-r82-followup-model --output /tmp/r82-budgeted-dev-attempt001/audit.json
3. Run experiments/r82_budgeted/run_route.py then verify_route.py for A_direct/101 and B_typed_ir/101 with unique /tmp outputs. Do not run later seeds after the frozen gate fails.

SHA256SUMS covers the archive.