# R82 order-invariant typed-record H1 follow-up — preregistration

Registered 2026-12-26 before follow-up implementation and any new task data/model execution. Status: **DESIGN FROZEN; CODE, RESOURCE PREFLIGHT, DATA, MODEL RUNS `NOT_RUN`.** R82 attempt002 remains immutable and closed to repair, retuning, or confirmation use.

## Scope

This is a fresh synthetic H1 development screen. It tests whether the order-invariant typed-record output route B improves a fixed ProbLog executor's valid-answer performance over direct ProbLog output route A. It is motivated by, but does not use or score, the old R82 failure counts. The study does not test natural-language understanding, H2 deployment without a large encoder, H3 executor superiority, or historical failure causes. Any FLAN-T5-small call is part of the serving path and cannot be described as lightweight attention-free operation.

## H / T / D / C / U

- **H:** On fresh generated Bayesian-network descriptions, B (typed record with distinct evidence/parent pairs canonicalized by schema order, then deterministic compilation) has at least 5 percentage points higher mean numeric-answer accuracy than A (direct ProbLog source generation), while every B seed is at least 95% solver-valid and B mean accuracy is at least 50%. Both use the same pinned model, fit rows, query inputs, ProbLog 2.3.0 executor, and serving backend.
- **T:** Freeze and verify the follow-up implementation and local FLAN-T5-small snapshot; generate only new fit/development networks; independently audit schemas, fresh identifiers, aliases/templates, target/source round trips, tokenizer unknown-token absence, fit/development disjointness, and exact gold ProbLog answers; then run paired model seeds in order 71, 83, 97. After seed 71's independent replay, stop without running 83/97 if B has <95% validity. If the first seed clears that necessary gate, continue through the remaining two seeds. Generate no confirmation data.
- **D:** Development screen `PASS_ADEQUACY` only if O is exact on all 1,024 development QEs; all three B seeds achieve ≥95% solver-valid; B mean answer accuracy is ≥50%; and the paired mean B−A numeric-answer difference is ≥5 percentage points. Any observed violation is `FAIL_ADEQUACY`; interrupted or unrun seeds remain explicit and cannot be imputed. If all adequacy conditions hold, this only authorizes a separately preregistered confirmation study; it is not H1 confirmation. Preserve the original R82 thresholds without post-outcome changes.
- **C:** The typed route may benefit from syntax being easier than direct ProbLog, while model alias/semantic errors can persist; the fixed synthetic grammar may overstate learnability; network generator and gold oracle could share a defect; and a stronger symbolic parser could solve the task without learned representations. The independent data/oracle audit and paired A/B comparison reduce but do not eliminate these alternatives.
- **U:** Generated language and closed four-node Bayesian networks are narrow; 16 development network clusters and three optimizer seeds limit uncertainty. A passing screen would not show broad semantic transfer, attention-free inference, end-to-end superiority over a teacher, or historical causation. A failed screen would reject only this frozen candidate setup.

## Frozen data and language design

- Fit network seeds: `4200–4211` (12 networks). Development network seeds: `5300–5315` (16 networks). Each development network has 64 QEs, 16 per alias-novelty × language-template-novelty cell (1,024 total; 256 per cell). No confirmation seed is generated or reserved as a file.
- New alias bank, in node-role order:
  1. `goblet, pitcher, canister, skillet, ladle, colander, griddle, whisk`
  2. `plover, ibis, finch, tern, albatross, warbler, egret, osprey`
  3. `ballast, turbine, crankshaft, radiator, axle, gearbox, alternator, flywheel`
  4. `magnolia, marigold, hyacinth, camellia, zinnia, aster, lilac, holly`
- Fit samples only indices 0–3 for each role. Each development network uses 0–3 for the seen-alias cell and 4–7 for held-out-alias cells; no exact alias crosses the held-out/fit role boundary. Search repository artifacts and registered manifests for identity collisions before generation; any collision is a pre-generation stop requiring a new seed range recorded before regeneration.
- Fit CPT templates:
  1. `Set {child} to true with chance {p} if {conditions}.`
  2. `For conditions {conditions}, P({child}=true) equals {p}.`
  3. `Chance of the true state of {child} under {conditions}: {p}.`
  4. `Assign true to {child} at probability {p} when {conditions}.`
  5. `When {conditions} hold, true for {child} has likelihood {p}.`
  6. `The probability that {child} takes the true state, conditional on {conditions}, is {p}.`
  7. `For {child}, the true-state probability given {conditions} is {p}.`
  8. `Use {p} as the probability of {child} being true under {conditions}.`
- Fit QE templates:
  1. `Using observations {evidence}, find the posterior for {query} being true.`
  2. `What probability does true {query} have after {evidence}?`
  3. `Compute Pr({query}=true | {evidence}).`
  4. `From {evidence}, calculate the chance of {query}'s true state.`
  5. `Report the probability of true {query}, conditioned on {evidence}.`
  6. `Given observations {evidence}, estimate whether {query} is true and its probability.`
  7. `Determine P(true for {query}) with {evidence}.`
  8. `After {evidence}, how likely is {query} to be true?`
- Development CPT templates:
  1. `Under the listed condition {conditions}, assign {child} a probability {p} of truth.`
  2. `For state {conditions}, give {child}'s chance of truth as {p}.`
- Development QE templates:
  1. `With observations {evidence}, evaluate the posterior probability for {query}=true.`
  2. `Conditioned on {evidence}, report the probability that {query} is true.`

The builder must create all outputs from these strings and the registered generator only. It must not inspect old R82 predictions or derive labels, forms, thresholds, or hyperparameters from attempt002. B's canonical target remains the original brace-free R82 record grammar. At inference, its parser accepts any ordering of distinct valid parent/evidence pairs and canonicalizes to schema order. Duplicate aliases, invalid values, self-parent links, malformed fields, and evidence/query overlap still fail closed.

## Model, execution, and budget

- Routes: A direct ProbLog target; B order-invariant typed record → deterministic compiler → ProbLog; O exact gold programs as a diagnostic. Same inputs, fit examples, model revision `google/flan-t5-small@0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab`, paired seeds `{71,83,97}`, optimizer/hyperparameters from R82's frozen recipe, CPU FP32, and same inference backend.
- Keep full-path serving timing from tokenizer through generation, record parsing/compilation, ProbLog inference, and answer extraction. Report model loading, offline fit, serialized record/program bytes, model bytes, throughput, per-query latency, and peak process RSS separately. Do not call A/B speed differences an architecture-level advantage because both use the same attention model.
- Total execution cap: **32,000 process CPU-seconds** across resource preflight and all paired runs. Before generating task data, perform only a data-free pinned-environment/resource preflight. If the projected full three-seed run exceeds the cap or local model/dependencies cannot be obtained from permitted public sources, record `NOT_RUN_RESOURCE_LIMIT`/`NOT_RUN_DEPENDENCY` and stop before generation; do not relax model, seeds, or gates after seeing outcomes.
- No paid API, remote model inference, or external compute. Retain all raw outputs, seeds, hashes, environment, and failures append-only. No energy claim without a supported meter.

## Statistical and reporting contract

Report exact numeric-answer accuracy and solver-valid rate per seed and novelty cell. For the overall paired B−A accuracy difference, use 10,000 deterministic hierarchical bootstrap resamples: sample the three paired model-seed IDs with replacement, then sample the 16 development network clusters with replacement within each selected seed; keep all queries from each selected network together. Freeze bootstrap seed `20261226`. Report the percentile 95% interval, all seed-level values, and cluster counts. The interval is descriptive for this synthetic development screen; it is not confirmation. No threshold may be selected or changed using development outcomes.

## Required implementation and stop gates

1. Implement a distinct follow-up builder/auditor/runner/verifier path with an exact commit and dependency lock. It must detect aliases/seed/template collisions against tracked prior study manifests without reading previous predictions.
2. Add independent all-permutation compiler fixtures and malformed-input rejection fixtures. Verify the canonical parser on each generated target before data generation is enabled.
3. Run resource/dependency preflight without any task data. If its projected full run is over 32,000 CPU-s, stop as NOT_RUN.
4. Generate only fit/development and require an independent audit PASS before any training.
5. Run seed 71 A/B, independently replay; then apply the necessary B-validity stop gate. If it fails, archive and stop. If it passes, run seeds 83/97 and finalize the frozen screen.
6. Do not generate confirmation even after a development PASS; write a separate confirmatory preregistration first.

This design tests H1 only. H2, H3, historical-cause claims, and the overall project goal remain separate and unresolved. Overall objective remains **ACTIVE / NOT COMPLETE**.
