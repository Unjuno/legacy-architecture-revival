# R29 candidate audit: SDM for bAbI Task 16 Basic Induction

Status: **conditional candidate only; no task data examples have been opened and no R29 experiment has run.** This is the next source/data-fit audit following the R28 synthetic SDM mechanics result. It is not an experiment plan or evidence of SDM performance.

## Primary source and task meaning

Weston et al. (2015), *Towards AI-Complete Question Answering: A Set of Prerequisite Toy Tasks*, arXiv:1502.05698v10, DOI [10.48550/arXiv.1502.05698](https://doi.org/10.48550/arXiv.1502.05698).

- §3, printed p. 4, describes Task 16 as “Basic Induction,” in contrast with Task 15's “Basic Deduction.” The example gives `Lily is a swan`, `Lily is white`, and `Greg is a swan`; the answer to `What color is Greg?` is `white`. The required operation is generalizing a property from one member of a category to another.
- §5, printed pp. 6–8 and Table 3 on p. 7, reports 1,000 training and 1,000 test questions per task. Task 16 scores are 23% for the LSTM, 24% for the structured SVM, and 100% for the original MemNN; adaptive-memory variants also score 100%. The combined model trained jointly over tasks scores 94% on Task 16. The paper says adaptive memory improves tasks 3 and 16 because they require more than two supporting facts. These are the authors' 2015 reported results, not current baselines or expected R29 performance.
- §6, printed pp. 9–10, emphasizes the synthetic tasks are controlled complements to real data, not substitutes; the authors also distinguish learned QA from hand-coded solutions and note their strongest system receives supporting-fact supervision.

## Dataset provenance and access boundary

The repository retains the original bAbI v1.2 archive under the embedded Facebook, Inc. CC BY 3.0 data license, with archive hash and provenance documented in [`data/third_party/babi_v1.2/README.md`](../data/third_party/babi_v1.2/README.md). Tar member names confirm `qa16_basic-induction_train.txt` and `qa16_basic-induction_test.txt` exist. This audit inspected names only; it did not extract or read either file. Other bAbI tasks have been used in earlier project cycles, but their records are not part of this candidate audit.

## Fit to SDM and main risks

Task 16 is closer to SDM's associative-memory purpose than ordinary classification: a system must associate a category with an attribute and transfer the attribute to a different entity in that category. A potentially source-faithful symbolic form would store typed facts and let the fixed inference path combine `entity→category` and `entity→property` associations. Yet Task 16 may be solved by a compact class-property table after parsing, making an optimized symbolic lookup a strong comparator. The R28 result also warns that unstructured overlap can destroy exact values as memory load grows.

The representation choice is central. A predeclared slot extractor or transformer-derived entity/category/property representation could be supplied to the fixed SDM for H1; any transformer required to encode test-time stories or questions must be charged in an end-to-end H2 comparison. A gold tuple or oracle parse is diagnostic only and must not be reported as a deployable learned representation. Because the task is generated and template-controlled, success cannot establish open-domain semantic generalization or a historical failure cause.

## H1/H2/H3 separation and next decision

- **H1 candidate:** compare a frozen SDM write/read mechanism under a deliberately weak-but-competent lexical/typed baseline representation (A) and a modern learned relation representation (B), holding the memory mechanism and evaluation examples fixed. Include oracle facts (O) only as a diagnostic ceiling. Register exact tuple parsing, memory construction, collisions, and value decoding before training.
- **H2 candidate:** only proceed if a compact runtime can encode unseen test stories/questions or a precompiled data structure can serve without the large teacher. Compare the complete story/question encoder + SDM write/read + decoder path against the teacher and lightweight baselines. Offline teacher/compilation cost is separate; it cannot be hidden from deployment size or online latency.
- **H3 candidate:** compare SDM against exact category/property lookup, a tuned small non-attention model, and the 2015 model only if its implementation/checkpoint can be faithfully obtained. The paper's reported 100% MemNN result is not enough to satisfy a modern matched-cost baseline by itself.

Before adopting Task 16, inspect train-only records for class/property semantics, annotation leakage, story lengths, split independence, and exact support facts; confirm that the frozen SDM representation can express the inheritance operation without directly encoding the answer. Keep the test member closed until a source-accurate plan, strong comparator, seeds, accuracy/cost criteria and independent verifier have been committed. If the deterministic parser or direct rule table solves the task at ceiling with lower cost, reject it for H3 and use it only for the H1 representation question or select another task.

## H / T / D / C / U (candidate-stage)

- **H:** Modern learned input representations may improve a fixed SDM on this task, but the task may be solved more simply by explicit typed rules; no SDM advantage is assumed.
- **T:** Not frozen. Candidate train/test source members are named above; test remains unopened. Sample size, train/validation partition, seed plan, representation, and baselines require a train-only audit and a new committed protocol.
- **D:** No PASS/FAIL criterion yet. Proceed only if data semantics and rights are clear, the task is not answer-leaking under the chosen representation, a competent symbolic baseline is defined, and the end-to-end runtime boundary is executable.
- **C:** Low lexical variety, fixed templates, tiny vocabulary, known generator, direct class-property rule extraction, and 2015 strong supervision can overstate performance. A transformer encoder retained online would not establish lightweight H2.
- **U:** Synthetic English v1.2 only; no Hindi/shuffled variant audit, no real-world text, no current reproduction of the MemNN checkpoint, and no dataset examples inspected in this audit.
