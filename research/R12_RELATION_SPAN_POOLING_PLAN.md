# R12: relation-span pooling for fixed symbolic path reasoning

Status: **VALIDATION_CANDIDATE_FAIL; TEST NOT GENERATED.** R12 follows the R11b validation screen, where structured cue training improved B by 30.40 pp but reached only 69.08% exact path accuracy. R12 tests one distinct representation hypothesis: pool contextual encoder states only over the relation cue span, instead of the first ([CLS]) token. The graph builder and BFS executor remain fixed. No R10/R11 validation or test records are reused.

## Question and source basis

Weston et al. (2015), *Towards AI-Complete Question Answering: A Set of Prerequisite Toy Tasks*, arXiv:1502.05698, §3.19, p.5 (https://arxiv.org/abs/1502.05698) defines path finding over direction-labelled locations and describes it as involving search. The Facebook archived bAbI `PathFinding.lua` at commit `ccd8fd6af76d35346109e7bb5f7de9138d055e01` (https://github.com/facebookarchive/bAbI-tasks/blob/ccd8fd6af76d35346109e7bb5f7de9138d055e01/lua/babi/tasks/PathFinding.lua) informs grid/path/decoy mechanics only; no bAbI split examples are used.

R11b showed that cue-augmented [CLS] features still missed the frozen adequacy floor. The next representation hypothesis is that the cue-span contextual vectors carry a more local and transferable direction signal than a sentence-initial pooled state. This is a testable hypothesis, not an assumed explanation of R11b's errors.

## Hypotheses, separated

- **H1:** With the same generated fact rows, labels, encoder, linear head, graph construction, BFS, questions and answer formatting, contextual mean pooling over the text span between the two entity mentions yields at least 10 pp higher exact path accuracy than first-token ([CLS]) pooling on held-out cue templates. Confirmatory PASS also requires a positive story-cluster 95% CI, absolute span-pooled accuracy ≥0.95, and O=100%.
- **H2:** NOT_TESTED. R12 does not compile features or remove the encoder from inference. Feature extraction is offline for training; complete inference/deployment costs are outside this study.
- **H3:** NOT_TESTED. No comparison with a lightweight neural path model or other modern baseline.

## H/T/D/C/U

- **H:** H1 as stated; O must exactly reproduce the coordinate-derived direction route on every input or the run is invalid.
- **T:** Generate 200 new training worlds (seed `2026120410`), 400 validation worlds (seed `2026120411`), and reserve test seed `2026120412` for one-time use only if validation qualifies. Each has a self-avoiding 2–4 edge grid path, two leaf distractors, 5–7 entities from a fresh 12-name vocabulary, and all ordered distinct-pair path questions. This is an independent R12 generator; it reads no R10/R11 data and no released bAbI split. Train facts use canonical plus eight frozen direction templates; validation and reserved test each use their own four-template family. Exact per-split counts and data hashes are frozen before fit.
- **Groups:** A uses a fixed canonical cue parser; B uses a frozen `distilbert-base-uncased` (revision `12040accade4e8a0f71eabdb258fecc2e7e948be`) relation vector from the first token plus a four-class linear head; C uses the same encoder, same linear head, labels and train rows, but represents each fact by the mean last-layer hidden states whose tokenizer offsets lie strictly between the subject and object mention spans. For both B and C, the head fits the same canonical+structured training facts with story-grouped internal holdout and seeds `{17,23,41}`. A/B/C feed the same entity/fact parsing, directed graph construction, fixed BFS and serializer. O uses generated gold edges and the same path executor; an independently coded coordinate oracle also verifies O.
- **D:** Before test generation, C exact path accuracy must be ≥0.85 and O=1.0. Otherwise status `VALIDATION_CANDIDATE_FAIL`, H1 confirmatory `NOT_RUN`, and no test generation. If qualified, test H1 passes only if C−B≥10 pp, the story-cluster bootstrap 95% CI lower bound is >0, C≥0.95, and O=1.0; fail if the difference CI upper bound≤0 or C<0.85; else UNCERTAIN. Use 10,000 story-cluster bootstrap samples, seed `2026120413`, resampling stories and pooling all questions within a sampled story. The threshold is immutable after validation.
- **C:** Synthetic short English relation sentences with explicit cardinal words, controlled entity spans and a finite grammar. Pretraining data overlap is unknown. Cue-span offsets are rule-derived from provided entity mention boundaries, so R12 does not test open-domain entity extraction. A deliberately narrow lexical baseline is not a strong parser.
- **U:** One small generated grid family, three head seeds, pinned model revision, CPU float32, one backend. No natural-language generalization, attention-free runtime, H2, H3, energy, or historical-cause claim. Any runtime number is descriptive only and cannot establish efficiency.

## Frozen cue templates

Train templates (N/S/E/W direction slot):

1. `The X is exactly one grid step {d} from Y.`
2. `On this grid, X occupies the cell immediately {d} of Y.`
3. `X has a map coordinate one tile {d} from Y.`
4. `The location of X is directly {d} of Y.`
5. `X is the neighboring location {d} of Y.`
6. `X lies at a point one unit {d} from Y.`
7. `The map places X on the {d} side of Y.`
8. `X is situated one square {d} relative to Y.`

Validation templates:

1. `Coordinates place X one unit {d} from Y.`
2. `X is on the {d}-adjacent cell from Y.`
3. `X is found one step toward the {d} from Y.`
4. `X lies to the {d} side of Y on the map.`

Test-only templates (do not generate before gate):

1. `X is located one cell {d} from Y.`
2. `X is positioned one grid unit to the {d} of Y.`
3. `X's grid position is immediately {d} relative to Y.`
4. `X occupies the {d} neighboring cell adjacent to Y.`

All placeholders are rendered with distinct entity names and lower-case direction words. Each story uses one template for all facts, balanced by story ID modulo family size. The exact generated sentence and character spans are saved; independent verifier recomputes the span mask and geometric relation. Test templates remain in the plan but are not passed to any pretest runner.

## Execution and evidence rules

Before data generation, commit the generator, mechanics verifier, span-offset tests as deterministic fixtures, train/validation-only runner, independent prediction verifier and environment capture. The candidate runner accepts only fixed train/validation archives and rejects other seeds/counts. It must assert a clean full registered commit and refuse overwrite. Independent verifier re-encodes the validation facts with the pinned local model, reloads both heads, recomputes B/C relations and every A/B/C/O query answer, checks O and hashes, and reports each mismatch. Save raw outputs, all attempts, model heads, environment, offline feature extraction/fitting times and checksums. Any output-verifier failure invalidates the model result and blocks test generation. No paid API or external compute.

R10 and R11 test records remain permanently ungenerated. Do not tune their viewed validation examples. R12 validation reports 81.83% SPAN and 55.96% CLS exact path accuracy, difference +25.87 pp (95% story-bootstrap CI +22.50 to +29.07); O=100% and the independent output verifier reports zero errors. The fixed 85% candidate gate fails by 3.17 pp. Exploratory breakdown finds 27.79% SPAN path accuracy on P2 and 100% on P1/P3/P4; P2's phrasing may be less idiomatic, a limitation not grounds to change the gate. The R12 test remains ungenerated and H1 confirmatory is NOT_RUN; H2/H3 are NOT_TESTED. Preserve this as a validation-only representation result, not a final H1 confirmation. See [`results/r12_feasibility_20261204_r1/`](../results/r12_feasibility_20261204_r1/README.md). Do not tune the viewed validation set. The overall research objective remains active.
