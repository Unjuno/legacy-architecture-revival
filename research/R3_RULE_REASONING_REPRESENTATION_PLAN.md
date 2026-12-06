# R3 rule-reasoning representation transfer screen

Status: **initial protocol superseded before confirmatory evaluation** (2026-12-04). The mechanics scaffold revealed that its full grammar is exactly handled by deterministic parser A (72/72 structures). This is an implementation check, not a confirmatory H1/H2 benchmark: the target has no observed representation bottleneck. The thresholded H1/H2 protocol below is retained as the initial proposal, but **must not be executed or treated as registered confirmation** until a revised task and comparator audit are committed. H3 and historical causation are not tested.

## Motivation and source audit

RuleTaker studies whether language models can reason over natural-language rule theories and explicitly varies inference depth. ProofWriter extends the setting with proof generation and open-/closed-world conclusions. These tasks offer gold symbolic structures and proofs, making representation errors distinguishable from execution errors. They are related datasets, not independent replications.

- Clark, Tafjord & Richardson (IJCAI 2020), [Transformers as Soft Reasoners over Language](https://doi.org/10.24963/ijcai.2020/537), [arXiv:2002.05867](https://arxiv.org/abs/2002.05867), §§3–4 and tables on depth generalization. The paper describes generated English rule theories, depth-stratified evaluation and RoBERTa-based experiments. Its aim is to test neural reasoning, not to diagnose the historical failure of a symbolic executor.
- Tafjord, Dalvi & Clark (Findings ACL 2021), [ProofWriter](https://doi.org/10.18653/v1/2021.findings-acl.317), [ACL Anthology](https://aclanthology.org/2021.findings-acl.317/), §§3–4. It defines proof trees/graphs, proof and entailment tasks, and depth conditions. Some deep examples admit many proofs, so enumerating all proofs is not a suitable baseline objective.
- Official [RuleTaker repository](https://github.com/allenai/ruletaker), inspected at commit `abaacec9364992eff5ec4555b837e20fee2f2ff0`. Repository code is Apache-2.0 and links the `rule-reasoning-dataset-V2020.2.5.zip` release. The code license does **not** establish a license for that dataset payload. This screen therefore uses no official dataset content or generated templates copied from it. The checked-out generator uses Python `random` and NumPy random choices; its CLI does not expose a seed flag. Reproducible regeneration would require pinning generator dependencies and seeding both RNGs.
- A follow-up [release and mirror rights audit](R3_RULETAKER_DATA_RIGHTS_AUDIT.md) found the separate data ZIP README has no license statement or bundled license filename; a third-party Hugging Face mirror declares Apache-2.0 but does not explain the grant. RuleTaker payload remains excluded until its data rights are explicit. No train/dev/test examples were retrieved.
- Flan-T5 is a possible offline teacher, not yet selected or acquired: Chung et al. (2022), [Scaling Instruction-Finetuned Language Models](https://arxiv.org/abs/2210.11416). The `google/flan-t5-small` model card declares Apache-2.0 and 77M parameters; immutable model revision observed during the audit: `0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab`. This small checkpoint is a practical candidate, not a strong teacher by definition. Its capability and local CPU cost must be measured before it can serve as teacher. No weights have been downloaded.

## Scope and task definition

Project-authored synthetic positive Horn-rule theories only. Entities are opaque IDs with pronounceable, randomly assigned surface names. Each theory contains ground facts and rules with one or two premises; each query asks whether a target ground atom follows under least-fixed-point forward chaining. The dataset generator must sample theories and lexicalizations independently so no theory, entity assignment, or surface pattern crosses splits. The initial screen excludes negation, quantifiers, coreference, inconsistent theories and open-world proof generation. Therefore it tests compositional rule/fact extraction plus deterministic execution, not broad language understanding.

Three input realizations per underlying theory will be frozen before training: (i) canonical relation-first statements, (ii) held-out paraphrase templates for known lexicalized predicates, and (iii) nonce entity names. All splits are by theory and template family. Development validates implementation only; validation sets thresholds and decoding; test remains unopened until hashes, code and plan are committed. Project-authored text is synthetic and contains no external dataset material.

## Fixed mechanism and groups

Execution mechanism for A/B/C/O: one deterministic positive-Datalog closure engine. It materializes all consequences with a worklist until fixed point and answers queries by atom membership. The exact same engine, rule budget, indexing and data structures are used in all groups. This is a generic classical rule engine, **not** FAUSTUS/KODIAK, SHRUTI, or a faithful reproduction of RuleTaker.

- **A:** strong deterministic grammar/lexicon parser, frozen before test, maps statements to typed facts/rules.
- **B:** modern teacher parses the complete input theory to the same typed representation; invalid/unsupported output is an error, never dropped. The teacher is used only offline during dataset preparation/analysis and at the D reference path.
- **C:** a small no-attention student learns to emit the teacher's typed representation from input text; teacher pseudo-labels are generated on training inputs only. No test or validation gold structures enter training. Student and executor are both included in deployment timing.
- **D:** same pinned teacher directly predicts query labels; its complete tokenize/encode/decode path is measured.
- **E:** direct lightweight representation learner plus the fixed rule engine, trained from task supervision; report separately if feasible.
- **F/G:** small non-attention neural QA baseline with direct supervision / distillation, for the later H3 context. They are not needed to adjudicate H1/H2 and are deferred from this minimum screen.
- **O:** gold typed representation plus the fixed engine, a diagnostic ceiling, not a deployable result.

Because template-first strings may be trivially parsed, the primary H1 stratum is the held-out paraphrase-family set. Canonical strings are a sanity stratum. Report exact fact/rule accuracy, answer accuracy, proof-support validity, invalid parse rate, and performance by reasoning depth. The B−A result is H1; it is not evidence for H2. Compare C against B on the exact same new inputs and executor for H2.

## H/T/D/C/U

### H1 — representation intervention

- **H:** Holding the closure engine fixed, a teacher-derived typed representation improves query answer accuracy by at least 3 percentage points over the competent deterministic parser on held-out paraphrases, with a paired theory-bootstrap 95% CI lower endpoint above zero. The gold O path must answer 100% of well-formed positive-Horn queries; otherwise the engine/label contract is invalid and H1 is NOT_RUN.
- **T:** Fit only on project-generated training theories; freeze grammar, teacher prompt/checkpoint, schema, parser, rule budget, generator, and split hashes before test. Minimum confirmation: 3 student seeds (C/E), 1 fixed deterministic parser/engine; test at least 1,000 independently sampled theories, balanced by proof depth and lexicalization stratum. Bootstrap whole theories, not individual correlated queries, with 10,000 replicates and a recorded seed. Publish generated inputs and gold structures because project-authored; publish all predictions and failures.
- **D:** PASS if preregistered primary B−A answer accuracy gain is ≥3 pp and paired theory-bootstrap 95% CI lower endpoint >0, while O validates. FAIL if CI upper endpoint ≤0 or gain <3 pp; otherwise UNCERTAIN. Any post-hoc template/category exclusion invalidates confirmation.
- **C:** B may exploit leakage or schema regularities; A may still have incomplete grammar coverage. Report cue/template coverage and error classes. Synthetic results do not show that historical systems failed because of representation acquisition.
- **U:** Generated restricted grammar, one language, positive Horn logic, one teacher family, no broad language or commonsense inference, no historical corpus.

### H2 — representation transfer to light runtime

- **H:** C can reproduce B's answer quality within 1 pp while reducing complete-path batch-1 latency by ≥2× and staying at or below D's persistent bytes and peak RSS. Include tokenizer, student, output parsing, rule closure, and query decoding. Report offline teacher labeling/training separately.
- **T:** Same new test theories and prompts as H1. Measure B+engine, C+engine and D. CPU, software, thread settings, batch=1, precision, warmups, 100 measured requests per theory sample, isolated-process RSS, serialized bytes. 3 training seeds; paired bootstrap by theory. No external inference APIs or runtime teacher calls.
- **D:** PASS only if C's quality-drop upper 95% CI ≤1 pp, speedup lower 95% CI ≥2×, and C model+schema bytes and peak RSS are each ≤ D, with the entire path measured. FAIL if quality-drop lower CI >1 pp or speedup upper CI <2×. Otherwise UNCERTAIN. If teacher B validity on held-out validation is <95%, H2 is NOT_RUN because the proposed transfer target is not adequate; do not relax criteria.
- **C:** Teacher outputs can contain errors; student may learn teacher mistakes. Different execution backends or tokenization costs can confound. Python object graphs may dominate RSS. Report exact environment and backend. Offline extraction cost may be high but is not hidden from lifecycle reporting.
- **U:** A synthetic parser pipeline is narrower than natural text and does not imply efficient general-purpose inference. No energy claim unless instrumented.

## Historical interpretation boundary

Even a positive H1/H2 result would establish only that this modern parser/student can supply useful structures to this fixed rule engine on the registered synthetic task. It would not prove that past expert systems failed for that reason. Historical causal claims require source evidence about original systems and a faithful, historically contextualized reproduction; those are separate work packages.

## Pre-confirmatory benchmark adequacy amendment (2026-12-04)

The project-authored 72-theory scaffold was generated only to validate the engine/schema contract. After its first run, deterministic parser A recovered all facts, rules and queries exactly (72/72); both independent closures matched the labels. This makes B−A improvement impossible on those generated records unless evaluation includes an input condition not covered by A. The scaffold uses restricted relation-first syntax and exposes relation symbols and argument structure directly. It therefore cannot support an informative test of the claim that modern representation learning supplies missing semantic structure. The committed sample is permanently labeled **mechanics-only** and is excluded from all confirmatory H1/H2 claims.

Before any teacher training or test evaluation, replace or extend the task with a rights-cleared, semantically meaningful condition in which representation errors are possible, and register a fresh A comparator that has been independently audited for coverage on development data. Keep O as a separate diagnostic. If A remains ceiling-level, do not run H1; choose a harder task rather than weakening A. Any new teacher checkpoint, prompts, split, sample size, thresholds, and end-to-end path require a new dated preregistration. The original registered thresholds are not retroactively treated as a valid confirmatory registration.

## Sources / rights and operational constraints

RuleTaker/ProofWriter papers and official source were used to specify task properties; no paper text, dataset payload, generator templates or checkpoint are included in the experiment data. The official RuleTaker repository is Apache-2.0, but dataset-specific rights remain unverified, so its zip and derived text are excluded. Flan-T5 checkpoint acquisition is pending an execution preflight and will use only a public, locally runnable checkpoint if the pinned license/model dependencies and CPU budget are acceptable. No paid API or external compute is authorized or required.
