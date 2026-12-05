# R11: generated path-finding with structured relation-cue exposure

Status: **INITIAL RUN INVALID; CORRECTED R11b SCREEN REGISTERED.** The first implementation's independent audit found the executor reversed the meaning of “X is north of Y”; O scored 0%, so its candidate metrics are invalid and archived at [`results/r11_feasibility_20261204_r1/`](../results/r11_feasibility_20261204_r1/). The corrected study uses fresh training and validation seeds and does not reuse the viewed invalid-run validation set. R11b is a new H1 representation study motivated by R10's independently verified transfer failure and remains bounded to synthetic path-finding; it cannot establish H2/H3 or historical causation.

## Motivation and source basis

R10 showed perfect internal canonical holdout performance but poor transfer to paraphrase templates. Its validation-only breakdown was P1 11.61%, P2 68.48%, P3 42.04%, and P4 50.29%, with O=100%. This localizes the candidate failure to relation-cue extraction under its fixed grammar; it does not establish that current contextual models cannot generalize, nor that graph search is limited. R11 tests whether exposing structured lexical/semantic relation variation during offline representation construction improves a fixed edge graph and BFS execution mechanism.

Primary task sources retained from R10:

- Weston et al. (2015), *Towards AI-Complete Question Answering: A Set of Prerequisite Toy Tasks*, arXiv:1502.05698, §3.19, p.5, https://arxiv.org/abs/1502.05698. Path-finding task: infer direction sequence between locations; paper describes it as involving search.
- Facebook archived bAbI generator `PathFinding.lua`, commit `ccd8fd6af76d35346109e7bb5f7de9138d055e01`, https://github.com/facebookarchive/bAbI-tasks/blob/ccd8fd6af76d35346109e7bb5f7de9138d055e01/lua/babi/tasks/PathFinding.lua. Informs grid/path/decoy task structure only. R11 will not read any released bAbI split records.

## Hypotheses separated

- **H1 (primary):** Holding graph construction, shortest-path BFS, questions, and answer serialization fixed, relation-head training on structured cue variation improves exact path accuracy by ≥10 percentage points over canonical-only training on a held-out cue family, with story-cluster bootstrap 95% CI lower bound >0 and absolute B accuracy ≥0.95.
- **H2:** NOT_TESTED. No compilation, distilled runtime representation, or inference cost comparison in R11.
- **H3:** NOT_TESTED. No lightweight neural graph/path baseline comparison in R11.

## H/T/D/C/U

- **H:** H1 as above. Oracle O must score 100%; otherwise invalidate the study.
- **T:** Generate 1,200 fresh training stories using seed `2026120401`, 400 validation stories using seed `2026120402`, and reserve test seed `2026120403` for a one-time run only if the pretest gate passes. Each story has a random 2–4-edge self-avoiding grid path, two leaf distractors, 5–7 entities selected from a 12-name vocabulary, and all ordered distinct-pair queries. Thus validation yields exactly 400×(5–7)×(4–6) or 8,000–16,800 query rows; generation output and manifest record the exact count. R11 uses its own generator source and mechanics verifier; it imports no R10 generator/data. Train canonical-only group B uses only canonical edge text. Train structured-cue group C uses canonical plus eight cue families. Validation and (if authorized by gate) test each use disjoint cue families, not seen in training; each story uses one template family consistently. New world seeds and entity vocabulary separate records from R10.
- **Groups:** A is a deterministic relation parser that recognizes only canonical cues, followed by fixed BFS. B is frozen DistilBERT `distilbert-base-uncased` revision `12040accade4e8a0f71eabdb258fecc2e7e948be` with a four-class linear head, trained on generated canonical facts only. C uses the identical encoder/head and optimization schedule but trains on balanced generated canonical plus structured cue-variation facts. O receives gold edges and uses the same BFS. A/B/C share entity/query parsing, graph builder, BFS and serializer. R11 tests representation only; all route timing is exploratory and cannot support H2.
- **D:** Three seeds `{17,23,41}` for B and C; fixed tokenization, max length, batch, optimizer and epoch cap (matching R10). Validation gate: C exact path accuracy ≥0.85 and O=1.0; otherwise do not generate test. Confirmatory H1 PASS requires C−B ≥10 pp, bootstrap story-cluster 95% lower bound >0, C ≥0.95 absolute exact accuracy, and O=1.0. FAIL if C−B's 95% upper bound ≤0 or C<0.85; otherwise UNCERTAIN. The frozen threshold is not modified after validation. Use 10,000 stratified story bootstrap replicates with recorded RNG seed `2026120404`; preserve per-seed results and cluster story, not query rows, as the sampling unit.
- **C:** The synthetic language deliberately limits semantic ambiguity and the relation vocabulary to four directions. Pretraining corpus overlap of the pinned encoder is not auditable. Structured train cues may encode the test task's lexical semantics; this estimates effect under controlled cue coverage, not spontaneous natural-language transfer. The lexical parser A is a deliberately narrow baseline, not a strong general parser. H1 only tests relation representation with fixed symbolic execution.
- **U:** One CPU/software stack, fixed encoder revision, one generated grid family, finite directions, no real language, no open-world graph, no energy measurement, no H2/H3, and no claim about historical system failure. The generator and verifier must have independent implementations and no R10 imports.

## Cue families and leakage boundary

The complete template inventory is frozen with this plan; literal template overlap is disallowed across train/validation/test:

| Family | Directional fact forms (subject X, object Y) | Role |
|---|---|---|
| Canonical | `X is north of Y`; `X is south of Y`; `X is east of Y`; `X is west of Y` | B-only training and A baseline |
| Train structured (8) | `X is one cell north/south/east/west of Y`; `X sits north/south/east/west from Y`; `X is positioned north/south/east/west relative to Y`; `X lies immediately north/south/east/west of Y`; `X is directly to the north/south/east/west of Y`; `X is a single step north/south/east/west from Y`; `X is located immediately north/south/east/west from Y`; `X stands on the north/south/east/west side of Y` | C-only training, balanced by direction and template |
| Validation (4) | `X has a position north/south/east/west of Y`; `X is on the north/south/east/west-facing side of Y`; `X sits at a point north/south/east/west from Y`; `X is placed to the north/south/east/west of Y` | Both B and C validation, held out from training |
| Test (4) | `X lies north/south/east/westward of Y`; `X lies on a compass bearing north/south/east/west from Y`; `X occupies the location north/south/east/west of Y`; `X sits at compass point north/south/east/west relative to Y` | Test only after frozen gate passes; all cue strings withheld from fitting and validation |

Direction ordering in the row is N/S/E/W. One validation or test template is selected per story by story ID modulo family size; all fact edges in a story use that template. Train examples use the canonical sentence and all eight structured templates for the same fact; B receives only canonical rows, while C receives all rows. The sentence template inventory is disjoint across split roles. Every class/template cell has equal facts by sampling or deterministic replication at story generation. Questions retain a fixed surface grammar and are identical across routes. The full literal templates, IDs, label map, balancing algorithm, and counts must be implemented and committed before data generation. Train/validation/test world seeds and entity vocabularies are disjoint; no template ID or literal cue overlaps between training and validation/test except the canonical-only route B baseline. No viewing of test strings or records before the candidate gate.

## Execution and evidence rules

Before fitting, commit the generator, independent mechanics verifier, locked train/validation generator, training/evaluation runner, output verifier, environment capture and immutable manifest. The pretest runner accepts only train and validation paths and has no test-generation option. The test coordinator, if needed, must be a separate later commit with a clean-head guard and refuse overwrite. Save raw per-edge predictions, per-story path predictions, model heads, configuration, data hashes, environment, stdout, attempt log, verifier report, checksums, and offline fit costs. Any failure is append-only. No benchmark/API charges or external compute.

No runtime or memory claims are made in this study. The follow-on H2 plan, if H1 succeeds, will include complete route timing and separately measured offline costs; H3 will use an adequately tuned lightweight baseline and its own frozen protocol. If the validation gate fails, preserve results and choose a different historical mechanism or task without opening R11 test.

## Current decision

## R11b amendment after executor audit

The R11 initial run is `INVALID_EXECUTOR`, not a model candidate FAIL. Its route evaluator attached a relation's direction to the wrong traversal orientation, so the gold-edge oracle returned zero. The broken outputs and independent audit failure are preserved. The corrected rule is: for a fact `X is north of Y`, the edge Y→X is north and X→Y is south.

Before any corrected-model output is examined, the follow-up changes are frozen:

- Use new train seed `2026120406` with 200 stories (instead of 1,200) and new validation seed `2026120405` with 400 stories. This yields approximately 18,000 train relation rows after cue augmentation and roughly 4,000 validation relations. Exact counts are fixed in the generated manifest and audited before fitting.
- The old 1,200-story train and 400-story validation remain archived. The old validation seed `2026120402` is permanently excluded from R11b selection. R11b has a fresh mechanics archive and result path; outputs never overwrite r1.
- Reduce training volume because the invalid r1 run spent 1,640.15 CPU seconds encoding the 1,200-story training corpus. This is a resource-budget amendment, not a performance-driven data selection. Model revision, train/validation template families, three seeds, training algorithm, H1/H2/H3 separation, and all adequacy/effect thresholds remain fixed.
- Fix the executor orientation in both runner and independent output verifier. Before reading model predictions, require O=100% and a zero-error mechanics audit. Any O mismatch invalidates all model route metrics and blocks test generation.
- Candidate gate remains structured-cue C ≥0.85 exact path accuracy and O=1.0. If the gate fails, the new R11b test is never generated. H1 confirmatory requires the previously registered C−B ≥10 pp, positive story-cluster CI, and C ≥0.95. H2/H3 remain NOT_TESTED.

The corrected code was frozen and pushed before R11b data generation. Its fresh 200-story train / 400-story validation data pass independent mechanics audit, and the independent model verifier passes all saved predictions. R11b candidate C reaches 69.08% versus B at 38.69% (story-cluster validation diagnostic +30.40 pp, 95% CI +27.92 to +32.89), with O=100%; because C is below 85%, the candidate gate **FAILS** and its test remains ungenerated. H1 is **NOT_CONFIRMED** (validation suggests an effect but cannot meet adequacy); H2 **NOT_RUN**; H3 **NOT_TESTED**. Do not tune this validation set. The full report is [`results/r11_feasibility_20261204_r2/`](../results/r11_feasibility_20261204_r2/README.md). Continue with a distinct, preregistered candidate or mechanism, not another tuning round on these examples.
