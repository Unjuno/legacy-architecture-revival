# R87 formal View Application H1 plan (pre-registration draft)

Date: 2026-12-07. Status: **DRAFT; no corpus rows or model outputs created.** This draft follows the data-free R87 candidate audit and mechanics audit. It must not be treated as frozen until the generator, runtime, fixtures, independent semantic oracle, evaluation runner, and environment lock are reviewed and committed before any train/development data generation.

## Purpose and source boundary

Test whether a modern learned text-to-typed-graph representation can improve a fixed, partial FAUSTUS-style View Application pipeline on fresh controlled-language inputs. This is H1 only. It is not a reproduction of all KODIAK knowledge, ordinary-language metonymy, or the historical FAUSTUS system.

Primary source: Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” *Cognitive Science* 13(4), 569–620, DOI [10.1207/s15516709cog1304_4](https://doi.org/10.1207/s15516709cog1304_4). Use Table 1 (printed p. 595) for `I,D,S,C,V`; Tables 2–3 and Figure 8 / §8.2 (pp. 599–601) for `Constraint = I D* S`, `View = I D* V D* C^-1`, and their View Application pairing; §9.3 (pp. 608–609) for violation-triggered traversal, repair eligibility, specificity and deferral. The implementation and source gaps are recorded in [the R87 candidate audit](R87_VIEW_APPLICATION_CANDIDATE_AUDIT.md) and [implementation evidence matrix](FAUSTUS_IMPLEMENTATION_EVIDENCE_MATRIX.md).

## Formal task semantics

This project-defined task uses a finite closed-world type lattice so every generated case has an unambiguous executable interpretation. That operational choice is not attributed to Norvig or KODIAK.

Each scenario has (1) an event instance and role, (2) one actual filler and its exact leaf type, (3) one or more active role constraints represented as `C` links, (4) candidate `V` mappings from the filler type to alternate types, and (5) a partial `D` subtype lattice. `I` attaches instances to types; `D` connects subtype to supertype; `S` connects event types to roles; `C` connects roles to constrained filler types; `F` records the actual role-to-filler assignment; `V` connects a type to a context-specific alternate type. The finite disjoint-type sidecar is common structured background knowledge given identically to A/B/F/O; it is not a target label and is not learned from the sentences. Disjointness declared for type classes is inherited by descendants in the `D` lattice. This screen therefore measures language-to-six-link acquisition with shared type-compatibility knowledge, not extraction of disjointness facts. A violation is declared when the actual type is disjoint from at least one active `C` type. A proposed view repairs the violation only if its target is a subtype of **every** active `C` type. Thus a path-valid candidate may fail to repair a second active constraint. Syntactic spans for every entity are supplied so this screen isolates typed-link acquisition, not entity recognition.

The R87 DFA runner preserves the Table-2/3 mechanism but extends its visited key with the exact traversed `V` edge. The existing partial helper's `(marker, concept, state)` key collapses distinct view paths that converge on the same role: on the data-free two-view fixture, that helper yields 1 proposal where both the direct regex oracle and provenance-preserving DFA yield 2. The original helper remains unchanged to protect earlier results. R87 uses the same provenance-preserving runner for A/B/F/O, with the candidate `V` edge carried as path state; this is an explicit project implementation correction, not a claim that the partial helper or original FAUSTUS implementation had this defect. The independent oracle directly enumerates the path regexes and does not import the DFA tables or runtime.

The separate formal decision rule is:

1. A type violation exists when a predicted actual type from an `I` link and at least one predicted active `C` type match a declared disjoint pair after walking `D` ancestors of both types. Missing graph evidence alone does not count as a violation.
2. A candidate view repairs the violation only when its alternate type is compatible (a subtype of) every active role-constraint type.
3. No violation means no View Application is accepted in this task; this models only violation-triggered cases described in §9.3 and excludes source-acknowledged preferred figurative readings without a violation.
4. If exactly one candidate repairs the violation, accept it. If multiple repairing views form a strict specificity chain, select the most specific. If top candidates tie or are incomparable, return `DEFER`. If none repairs, return `NO_REPAIR`.

An independent evaluator must reconstruct typed facts from the rendered statements, identify violations from the shared disjoint type table, independently enumerate the Table-2/3 paths and candidate pairs, and apply this frozen formal decision rule. The gold endpoint uses four statuses (`NO_VIOLATION`, `ACCEPT`, `DEFER`, `NO_REPAIR`) plus the selected `view_id` set. A route that lacks the facts needed to decide returns `INDETERMINATE`; this always counts as an error against the generated gold labels, and its rate is reported separately. The implementation must separately report path candidates, repair-eligible candidates, and final agenda outcomes. Operational routes receive only text, entity spans/query IDs, the shared disjoint sidecar, and their own predicted typed edges; they do not receive gold types, expected-type lists, subtype closure, or answer/status labels.

## H / T / D / C / U

- **H (H1):** Holding the partial marker/path engine and formal View Application decision rule fixed, the frozen BGE text representation plus fitted typed-link heads improves exact final view-decision accuracy over the frozen classical cue extractor on fresh held-out grammar lineages and held-out type/view families.
- **T:** Create project-authored controlled-English fact statements from a frozen compositional grammar. Use fresh training, development and gated confirmation namespaces. Balance `I,D,S,C,F,V`, forward/reversed mention order, actual violation/no-violation, repairing/non-repairing views, single/competing views, and all four outcomes `NO_VIOLATION`, `ACCEPT`, `DEFER`, `NO_REPAIR`. Keep all entities unique by split. No R19, R63, R64 or R75 text, graph, labels, predictions, models, or validation examples may be reused.
- **A:** Frozen pre-data cue and argument-order rules that map the six relations `I,D,S,C,F,V` and supplied mention spans to typed directed edges. Rules are committed before train generation and are not updated from development or confirmation data. `C` and `F` contrasts remain independently balanced.
- **B:** New, R19-independent `BAAI/bge-small-en-v1.5`, immutable revision `5c38ec7c405ec4b44b94cc5a9bb96e735b38267a`, MIT-declared model card at that revision; use pinned PyTorch CPU `model.safetensors` (133,466,304 bytes; SHA-256 `3c9f31665447c8911517620762200d2245a2518d6e7208acc78cd9db317e21ad`) and tokenizer files in [the model manifest](../experiments/faustus_r87_view_application/model_manifest.json). Freeze transformer weights. At `max_length=96`, concatenate the last-layer CLS vector and mean-pooled hidden states for the two supplied surface-ordered entity spans. Train a six-way relation head and a binary direction head on train only, using `LogisticRegression(solver="saga", penalty="l2", C=1, max_iter=3000, tol=1e-4)`; 3 head seeds `[17,23,41]`. At inference, the pair is in surface order and the direction head selects source→target orientation. No R19 model artifact, features, weights, text, graphs, labels, predictions or validation examples are reused. No external service or confirmation fitting.
- **F:** Sparse word 1–2-gram / character 2–5-gram TF-IDF logistic comparator, fit on the same training rows. This is reported as a lightweight NLP control, not a classical mechanism.
- **O:** Gold typed graph passed through the same violation detector, marker paths, candidate proposer and agenda. O is a diagnostic ceiling only and is never an operational result.
- **H1 development gate:** Independent data/oracle audit passes; O exact decision accuracy is 100%; A is below the 99.5% ceiling; B reaches ≥90% exact decision accuracy and ≥0.85 macro-F1 over the four final statuses. If any gate fails, do not generate or score confirmation; classify `NOT_RUN_INADEQUATE_BASELINE` or `NOT_RUN_CEILING` as applicable.
- **H1 confirmation PASS:** B exact decision accuracy ≥95%; B−A is at least +3 percentage points with a paired ontology-cluster bootstrap 95% lower bound >0; O is exactly 100%; independent audit/replay has zero mismatches. An `INDETERMINATE` prediction is an error against every generated gold label and is also reported separately. `FAIL` if the CI upper bound is ≤0 or the candidate misses the absolute floor; otherwise `UNCERTAIN`. The gates are provisional until the code review locks them before any data are generated.
- **C:** The finite grammar may favor A or expose lexical shortcuts; BGE may map text to relation labels but fail on role direction or view-family transfer; the synthetic type lattice may be too easy or too detached from real semantics; one shared formal spec can contain an unnoticed assumption.
- **U:** Controlled language, project-authored type semantics, supplied entity spans, one frozen encoder, one CPU backend, no independent human agreement, no open-domain language or historical-cause evidence. H2, H3 and energy are not tested.

## Proposed data design (must be frozen with code)

The frozen manifest contains 12 authored surface families per link: families 0–7 train, 8–9 development, 10–11 confirmation. The initial split plan is 160 train ontology clusters (2,560 graph queries), 80 development clusters (1,280), and 80 confirmation clusters (1,280), with 16 queries per ontology cluster and four examples per gold status in each cluster. Train scenarios use view families NF0/NR0/AC0/DE0/NF1/NR1/AC1/DE1; development holds out NF2/NR2/AC2/DE2; confirmation holds out NF3/NR3/AC3/DE3. These abbreviations mean no-violation, no-repair, accept, and defer. All ontology IDs, graph entities, and type/view families are disjoint across splits. All graph records and statements in a cluster stay together for bootstrap resampling. Confirmation templates, cluster seeds, and family IDs are preregistered but confirmation rows cannot be generated until the development gate passes. Use 3 classifier seeds `[17,23,41]`. Cross these factors within every split:

- actual type violation: yes/no, including multiple active `C` constraints;
- all six typed links `I,D,S,C,F,V`, with `C` (admissible type) and `F` (actual filler) represented by separate balanced contrasts;
- candidate set: none, one repairing, one path-valid non-repairing, one repairing plus one non-repairing, specific plus general repairing, incomparable/tied repairing;
- view relation and type depth, including `D*` path lengths 0–3;
- argument mention order and template lineage;
- distractor types/views with matched graph degree and concept frequency.

No R75 candidate strings, reviews, or labels are reused. The language is explicitly controlled synthetic English and is not presented as independently human-annotated natural language. One project author will review the semantic grammar; a separately authored renderer/parser/oracle and adversarial fixtures must independently validate every generated row. If a second human reviewer is unavailable, record that limitation; do not claim agreement.

## Measurement

Report edge exact match and per-link precision/recall/F1; trigger-violation accuracy; candidate proposal precision/recall; accepted-view exact-set accuracy; `DEFER` and `NO_REPAIR` accuracy; accuracy by type/view-depth and template-lineage; per-seed metrics; and paired ontology-cluster bootstrap 95% CIs. Preserve all prediction rows and independently replay them.

Measure complete online latency from raw text through tokenizer/encoder, span pooling, relation and direction heads, typed-edge decoding, graph construction, violation checking, marker propagation, Table-3 pairing, agenda selection and output serialization. Report cold start separately; include every B and F online model. Record checkpoint/model bytes, peak isolated-worker RSS, CPU model/affinity/thread settings, backend, numeric precision, warmups, timing samples, dependencies and environment. The draft environment lock targets Python 3.12, CPU-only `torch==2.6.0+cpu`, `transformers==4.46.3`, NumPy 2.3.5, and scikit-learn 1.8.0; final install/import verification is still required. Separate offline feature extraction/fitting and conversion costs. H1 does not claim lightweight inference; B invokes attention at runtime. Energy is `NOT_MEASURED` without a meter.

## Pre-data implementation and verification gates

Before registration, implement data-free fixtures for:

1. no type violation, despite a present view mapping;
2. a true violation with one repairing view;
3. a true violation with only non-repairing candidates;
4. one repairing and one non-repairing view;
5. two repairing views in a strict specificity chain;
6. incomparable/tied repairing views that must defer;
7. inverse-C traversal, D* path lengths 0–3, dead-end transitions, cycles, and same-origin collision exclusion;
8. a corrupt-labeled adversarial row rejected independently.

The data-free mechanics fixture now passes 15 typed-graph cases and three diagnostic/integrity checks (including inherited disjointness from a base `Bad` type to a depth-two leaf, a deliberately corrupted decision, gold-metadata poisoning, missing-evidence handling, V-path multiplicity loss in the old helper, path-valid repair and nonrepair candidates, specificity, tie/defer, cycles, inverse-C, wrong direction, and same-origin exclusion). The scenario manifest also audits its finite status definitions with inherited disjointness. See [mechanics code](../experiments/faustus_r87_view_application/mechanics.py), [independent verifier](../scripts/verify_r87_view_application_mechanics.py), and [fixture README](../experiments/faustus_r87_view_application/README.md). This is not a data generator, H1 result, or preregistration freeze. The fixture oracle is separate from the runtime. It must remain independent of any future generator, and no gold repair/status label may be passed to learned or operational routes. Freeze code hashes, template manifest, dataset seed plan, analysis scripts, environment lock and reproduction commands before generating training/development data. If the source crosswalk or candidate semantics cannot be implemented without using gold labels during runtime, stop at data-free audit and do not score H1.

## Execution boundary

After code review and commit, generate train/development only, run independent data and mechanics audits, fit A/B/F, and apply the development gate once. Confirmation data may be generated only after the gated inputs/code/hashes and H1 verifier are committed. Preserve failures, partial runs, and corrections in new numbered archives. Do not use R19's ungenerated test or opened validation for selection; do not access R75's candidate payload. Update README, status and agenda whether the screen passes or fails. The overall research goal remains ACTIVE across this cycle.
