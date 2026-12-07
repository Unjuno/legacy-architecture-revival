# R87 formal View Application H1 plan (pre-registration draft)

Date: 2026-12-07. Status: **DRAFT; no corpus rows or model outputs created.** This draft follows the data-free R87 candidate audit and mechanics audit. It must not be treated as frozen until the generator, runtime, fixtures, independent semantic oracle, evaluation runner, and environment lock are reviewed and committed before any train/development data generation.

## Purpose and source boundary

Test whether a modern learned text-to-typed-graph representation can improve a fixed, partial FAUSTUS-style View Application pipeline on fresh controlled-language inputs. This is H1 only. It is not a reproduction of all KODIAK knowledge, ordinary-language metonymy, or the historical FAUSTUS system.

Primary source: Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” *Cognitive Science* 13(4), 569–620, DOI [10.1207/s15516709cog1304_4](https://doi.org/10.1207/s15516709cog1304_4). Use Table 1 (printed p. 595) for `I,D,S,C,V`; Tables 2–3 and Figure 8 / §8.2 (pp. 599–601) for `Constraint = I D* S`, `View = I D* V D* C^-1`, and their View Application pairing; §9.3 (pp. 608–609) for violation-triggered traversal, repair eligibility, specificity and deferral. The implementation and source gaps are recorded in [the R87 candidate audit](R87_VIEW_APPLICATION_CANDIDATE_AUDIT.md) and [implementation evidence matrix](FAUSTUS_IMPLEMENTATION_EVIDENCE_MATRIX.md).

## Formal task semantics

This project-defined task uses a finite closed-world type lattice so every generated case has an unambiguous executable interpretation. That operational choice is not attributed to Norvig or KODIAK.

Each scenario has (1) an event instance and role, (2) one actual filler and its exact leaf type, (3) one or more active role constraints represented as `C` links, (4) candidate `V` mappings from the filler type to alternate types, and (5) a partial `D` subtype lattice. `I` attaches instances to types; `D` connects subtype to supertype; `S` connects event types to roles; `C` connects roles to constrained filler types; `F` records the actual role-to-filler assignment; `V` connects a type to a context-specific alternate type. A violation is declared when the actual type is disjoint from at least one active `C` type. A proposed view repairs the violation only if its target is a subtype of **every** active `C` type. Thus a path-valid candidate may fail to repair a second active constraint. Syntactic spans for every entity are supplied so this screen isolates typed-link acquisition, not entity recognition.

The R87 DFA runner preserves the Table-2/3 mechanism but extends its visited key with the exact traversed `V` edge. The existing partial helper's `(marker, concept, state)` key collapses distinct view paths that converge on the same role: on the data-free two-view fixture, that helper yields 1 proposal where both the direct regex oracle and provenance-preserving DFA yield 2. The original helper remains unchanged to protect earlier results. R87 uses the same provenance-preserving runner for A/B/F/O, with the candidate `V` edge carried as path state; this is an explicit project implementation correction, not a claim that the partial helper or original FAUSTUS implementation had this defect. The independent oracle directly enumerates the path regexes and does not import the DFA tables or runtime.

The separate formal decision rule is:

1. A type violation exists when the actual filler leaf type is declared disjoint from at least one active `C` type in the scenario's finite type lattice. Missing evidence alone does not count as a violation.
2. A candidate view repairs the violation only when its alternate type is compatible (a subtype of) every active role-constraint type.
3. No violation means no View Application is accepted in this task; this models only violation-triggered cases described in §9.3 and excludes source-acknowledged preferred figurative readings without a violation.
4. If exactly one candidate repairs the violation, accept it. If multiple repairing views form a strict specificity chain, select the most specific. If top candidates tie or are incomparable, return `DEFER`. If none repairs, return `NO_REPAIR`.

An independent evaluator must reconstruct typed facts from the rendered statements, identify violations from the declared disjoint type table, independently enumerate the Table-2/3 paths and candidate pairs, and apply this frozen formal decision rule. The evaluation endpoint is the exact selected `view_id` set/status (`ACCEPT`, `DEFER`, or `NO_REPAIR`), not a path collision count alone. The implementation must separately report path candidates, repair-eligible candidates, and final agenda outcomes.

## H / T / D / C / U

- **H (H1):** Holding the partial marker/path engine and formal View Application decision rule fixed, the frozen MiniLM text representation plus fitted typed-link head improves exact final view-decision accuracy over the frozen classical cue extractor on fresh held-out grammar lineages and held-out type/view families.
- **T:** Create project-authored controlled-English fact statements from a frozen compositional grammar. Use fresh training, development and gated confirmation namespaces. Balance `I,D,S,C,V`, forward/reversed mention order, actual violation/no-violation, repairing/non-repairing views, single/competing views, and `ACCEPT/DEFER/NO_REPAIR` outcomes. Keep all entities unique by split. No R19, R63, R64 or R75 text, graph, labels, predictions, models, or validation examples may be reused.
- **A:** Frozen train-only cue parser that maps the six relations `I,D,S,C,F,V` and mention offsets to typed directed edges. No development or confirmation updates. `C` and `F` contrasts remain independently balanced.
- **B:** Pinned `all-MiniLM-L6-v2` immutable revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`, local quantized ONNX CPU asset; attention-mask mean-pooled sentence representation plus train-fitted six-way relation and source-role heads. No finetuning, external service, or confirmation fitting.
- **F:** Sparse word 1–2-gram / character 2–5-gram TF-IDF logistic comparator, fit on the same training rows. This is reported as a lightweight NLP control, not a classical mechanism.
- **O:** Gold typed graph passed through the same violation detector, marker paths, candidate proposer and agenda. O is a diagnostic ceiling only and is never an operational result.
- **H1 development gate:** Independent data/oracle audit passes; O exact decision accuracy is 100%; A is below the 99.5% ceiling; B reaches ≥90% exact decision accuracy and ≥0.85 macro-F1 over the three final statuses. If any gate fails, do not generate or score confirmation; classify `NOT_RUN_INADEQUATE_BASELINE` or `NOT_RUN_CEILING` as applicable.
- **H1 confirmation PASS:** B exact decision accuracy ≥95%; B−A is at least +3 percentage points with a paired ontology-cluster bootstrap 95% lower bound >0; O is exactly 100%; independent audit/replay has zero mismatches. `FAIL` if the CI upper bound is ≤0 or the candidate misses the absolute floor; otherwise `UNCERTAIN`. The gates are provisional until the code review locks them before any data are generated.
- **C:** The finite grammar may favor A or expose lexical shortcuts; MiniLM may map text to relation labels but fail on role direction or view-family transfer; the synthetic type lattice may be too easy or too detached from real semantics; one shared formal spec can contain an unnoticed assumption.
- **U:** Controlled language, project-authored type semantics, supplied entity spans, one frozen encoder, one CPU backend, no independent human agreement, no open-domain language or historical-cause evidence. H2, H3 and energy are not tested.

## Proposed data design (must be frozen with code)

Use separate grammar lineages for train and development, with confirmation lineages and type/view combinations withheld until the preregistered development gate passes. Stratify clusters, not sentences: all statements and view candidates belonging to one type/view ontology stay in the same split. Use at least five disjoint ontology seed clusters and three classifier seeds. Cross these factors within every split:

- actual type violation: yes/no, including multiple active `C` constraints;
- all six typed links `I,D,S,C,F,V`, with `C` (admissible type) and `F` (actual filler) represented by separate balanced contrasts;
- candidate set: none, one repairing, one path-valid non-repairing, one repairing plus one non-repairing, specific plus general repairing, incomparable/tied repairing;
- view relation and type depth, including `D*` path lengths 0–3;
- argument mention order and template lineage;
- distractor types/views with matched graph degree and concept frequency.

No R75 candidate strings, reviews, or labels are reused. The language is explicitly controlled synthetic English and is not presented as independently human-annotated natural language. One project author will review the semantic grammar; a separately authored renderer/parser/oracle and adversarial fixtures must independently validate every generated row. If a second human reviewer is unavailable, record that limitation; do not claim agreement.

## Measurement

Report edge exact match and per-link precision/recall/F1; trigger-violation accuracy; candidate proposal precision/recall; accepted-view exact-set accuracy; `DEFER` and `NO_REPAIR` accuracy; accuracy by type/view-depth and template-lineage; per-seed metrics; and paired ontology-cluster bootstrap 95% CIs. Preserve all prediction rows and independently replay them.

Measure complete online latency from raw text through tokenizer/encoder, typed-edge decoding, graph construction, violation checking, marker propagation, Table-3 pairing, agenda selection and output serialization. Report cold start separately; include every B and F online model. Record checkpoint/model bytes, peak isolated-worker RSS, CPU model/affinity/thread settings, backend, numeric precision, warmups, timing samples, dependencies and environment. Separate offline feature extraction/fitting and conversion costs. H1 does not claim lightweight inference; B invokes attention at runtime. Energy is `NOT_MEASURED` without a meter.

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

The data-free mechanics fixture now passes 14 checks (including a deliberately corrupted decision, V-path multiplicity loss in the old helper, path-valid repair and nonrepair candidates, specificity, tie/defer, cycles, inverse-C, wrong direction, and same-origin exclusion). See [mechanics code](../experiments/faustus_r87_view_application/mechanics.py), [independent verifier](../scripts/verify_r87_view_application_mechanics.py), and [fixture README](../experiments/faustus_r87_view_application/README.md). This is not a data generator, H1 result, or preregistration freeze. The fixture oracle is separate from the runtime. It must remain independent of any future generator, and no gold repair/status label may be passed to learned or operational routes. Freeze code hashes, template manifest, dataset seed plan, analysis scripts, environment lock and reproduction commands before generating training/development data. If the source crosswalk or candidate semantics cannot be implemented without using gold labels during runtime, stop at data-free audit and do not score H1.

## Execution boundary

After code review and commit, generate train/development only, run independent data and mechanics audits, fit A/B/F, and apply the development gate once. Confirmation data may be generated only after the gated inputs/code/hashes and H1 verifier are committed. Preserve failures, partial runs, and corrections in new numbered archives. Do not use R19's ungenerated test or opened validation for selection; do not access R75's candidate payload. Update README, status and agenda whether the screen passes or fails. The overall research goal remains ACTIVE across this cycle.
