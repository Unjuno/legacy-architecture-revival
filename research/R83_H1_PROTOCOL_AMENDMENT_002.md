# R83 H1 protocol amendment 002: fair seen/held-out lexical split

Date: 2026-12-07. Status: **PRE-DATA DESIGN CORRECTION; NOT REGISTERED.** This amendment supersedes Amendment 001 where it required cue-family disjointness across entire train/dev/test partitions and where Amendment 001 stated per-theory edge/non-edge record counts. The earlier amendment is retained unchanged as historical design context; this amendment is authoritative for current proposed counts. No corpus or model outputs exist. The change corrects a pre-data contradiction: if every evaluation premise used an unknown cue, parser A would leave every edge unparsed and answer balanced reachability queries at roughly chance, inconsistent with the proposed 55% minimum-adequacy gate.

## Frozen candidate question

With the relation schema, graph, and marker executor held fixed, does a learned text representation improve directed-link extraction over an explicit symbolic cue parser, especially on fresh held-out lexicalizations? H1 only. H2 (attention-free transfer), H3 (executor advantage), general language ability, and historical causal claims remain outside scope.

## Task and systems

Each example is one sentence pairing two proposition aliases. The candidate pair is passed in deterministic lexical alias order, regardless of mention order. The label is `A_TO_B` when implication runs from the first candidate to the second, `B_TO_A` for the reverse direction, or `NO_EDGE`. The generator balances the two edge directions within each split. The controlled theory contains unary implication edges only; the fixed executor uses reachability, and an independent synchronous least-fixed-point oracle supplies query labels. A and B receive the same input sentence, proposition-alias inventory, candidate pair, and deterministic mention spans. A applies an explicit regex/cue lexicon; B uses the frozen BGE-small encoder and 3-class logistic readout proposed in Amendment 001, with span features ordered to match the candidate pair. Unknown A forms are `UNPARSED` and contribute no edge; they are never guessed as `NO_EDGE`.

## Exact cue-family allocation

Each cue string has placeholders `{x}` and `{y}`. The fit families are:

1. `If {x} holds, then {y} follows.`
2. `Whenever {x} holds, {y} follows.`
3. `{x} implies {y}.`
4. `From {x}, it follows logically that {y}.`
5. `{y} follows from {x}.`
6. `Given {x}, {y} is guaranteed.`
7. `Under the assumption {x}, {y} must hold.`
8. `{x} is a sufficient condition for {y}.`

Development-only held-out families:

1. `Provided that {x} is true, {y} must also be true.`
2. `Every model with {x} has {y}.`
3. `There is no case in which {x} holds but {y} does not.`
4. `When {x} is satisfied, {y} is necessarily satisfied.`

Confirmation-only held-out families:

1. `All interpretations satisfying {x} also satisfy {y}.`
2. `The implication from {x} to {y} is valid.`
3. `It is impossible for {x} to hold while {y} fails.`
4. `In every possible world where {x} holds, {y} holds.`

All relation forms explicitly express material implication or its equivalent in the stipulated fragment; causal paraphrases are excluded. They are authored, generated benchmark text and released CC0. A must implement all eight fit forms and the fixed `NO_EDGE` control before data generation. The shared no-edge form is `The record lists {x} alongside {y}.` It is a control, not an implication cue. Before registration, independently review each string for unambiguous direction and reject any ambiguous form rather than editing it after evaluation begins. Data-free fixture strings are not training/evaluation corpus rows.

## Split and query construction

Use disjoint theory IDs and proposition aliases: fit IDs/seeds `101000–101799` (800 theories), development `202000–202199` (200 theories), confirmation `303000–303399` (400 theories). Each fit, development, and confirmation theory has 12 directed edges and six `NO_EDGE` pairs. Fit edges use only seen cue families and are labeled premise-pair extraction examples only; training query answers are not a model target. Development and confirmation each have 10 reachability queries per theory (five reachable, five unreachable). Fit edges use only the eight seen fit forms. Development and confirmation theories each use six seen-form edges and six stage-specific held-out-form edges, with the four held-out families balanced. Per theory, choose three positive queries whose shortest proof has depth 2–5 using seen-form edges, and two positive queries whose shortest proof has depth 2–6 (development) or 2–8 (confirmation) and requires at least one held-out-form edge. The latter are in a separate held-out component, so no all-seen alternative proof exists. All five negative queries are unreachable in the full gold graph. Prohibit alternative all-seen proofs for held-out-dependent positives. The generator must prove these strata and the oracle labels before it can emit records.

Seen forms are an intentional in-domain control shared with fit; held-out lexicalization families are stage-specific and never used for training or selection. The primary diagnostic is query accuracy on held-out-dependent positives, reported alongside all positive/negative results. The registered overall H1 endpoint remains exact query accuracy across the balanced ten queries per evaluation theory, so A's control performance is retained in the aggregate. Models never train on query answers; B fits only relation/direction labels on fit-split premise pairs.

## Frozen gates, revised

- Integrity: zero hand-oracle mismatches; disjoint theory IDs and aliases; exact fit/seen/held-out strata and label balance; O exact for every query.
- Development adequacy: A aggregate exact-query accuracy in `[55%, 99.5%)`; B edge macro-F1 `>=0.90`; B aggregate exact-query accuracy `>=90%`; B exceeds A by `>=5` percentage points; B reaches `>=80%` on held-out-dependent positive queries. Any failure stops before confirmation; preserve exact status as `NOT_RUN_INADEQUATE_BASELINE`, `NOT_RUN_MODEL_ADEQUACY`, `NOT_RUN_NO_B_ADVANTAGE`, or `NOT_RUN_CEILING`.
- B training-head seeds: `[17,23,41,73,101]`. Confirmation H1 PASS requires O exact, B aggregate exact-query accuracy `>=99%` (within 1 percentage point of O), B−A `>=5` percentage points, a 10,000-replicate paired hierarchical bootstrap 95% lower bound above zero, and B accuracy `>=90%` on held-out-dependent positives. Bootstrap resamples paired model seed, then theory cluster, then query. H1 FAIL if the bootstrap upper bound for B−A is `<=0` or B misses an absolute floor; otherwise UNCERTAIN. Report per-seed query accuracy by query stratum with 95% theory-cluster/query-bootstrap intervals, and per-seed edge accuracy by lexical cue family with 95% theory-cluster intervals.
- Measure full raw-text-to-answer serving cost for A/B, including deterministic mention lookup, BGE tokenize/forward/pooling/head, graph assembly, marker execution, and answer extraction; record model bytes, peak RSS, hardware/backend/thread/precision, raw timings, startup and offline training. Speed is descriptive for H1 and cannot establish H2/H3.

## Data-free review gate and next action

The intended classical baseline is complete on known training syntax and has a matched seen-form evaluation control. Its degradation on held-out forms is the registered lexical-transfer challenge, not an unreported parser defect. Before registration, independently review all cue semantics and a hand-authored graph fixture; implement the eight training cues exactly; demonstrate A handles every fit form and returns `UNPARSED` only for held-out cues; verify the planned evaluation query strata by construction; then check the pinned local encoder download/inference and resource use. Freeze generator, split manifest, oracle, parser, scorer, lockfile, exact model file hashes and thresholds before emitting fit/development data. If these conditions cannot be met, retain the protocol as not registered and redesign from fresh fixtures.

The data-free cue manifest and fixture now verify the eight fit forms, eight held-out forms, candidate-pair direction mapping, and the intended A 8/10 versus O 10/10 result on one hand-authored graph; the fixture's first version did not explicitly bind labels to candidate-pair order, so it was corrected before data. The pinned BGE model passed a local resource smoke and produced finite CLS/span features of shape `[4,1152]` on four hand-authored inputs. Neither smoke scored quality. See the [cue-design archive](../results/r83_predata_cue_design_20261207_r1/README.md), [model resource report](../results/r83_model_resource_smoke_20261207_r1/README.md), and [feature-pooling report](../results/r83_feature_pooling_smoke_20261207_r1/README.md). The first pooling-run import failure is preserved separately.

This amendment changes design only. No corpus, model, benchmark score, H1/H2/H3 result, speed result, or historical-cause result has been produced. Overall goal remains ACTIVE.
