# R103 KQA Pro Feasibility Preregistration 001

**Registered:** 2026-12-08 UTC

**Scope:** source/rights, program-shape split viability, gold-program executor parity, and CPU/RAM budget only. This preregistration is not an H1, H2, or H3 performance experiment. Model fitting and confirm-answer inspection are out of scope.
**Status before execution:** FROZEN; no KQA Pro archive or dataset rows accessed.

## Question and falsifiable hypothesis

**H:** The first-party KQA Pro release can support a reproducible study of natural-language-to-KoPL representations executed by one shared local symbolic engine, with a program-shape-disjoint development/confirmation split of adequate size and with the registered three-seed H1 recipe projected within this cycle's 21,600 process-CPU-second limit and 12 GiB peak-RSS limit. The 21,600-second ceiling is newly registered for R103 as a six-CPU-hour budget on the observed five-CPU Cloud host; it is not a global limit inherited from RAMS.

This is a candidate-feasibility hypothesis. Passing it does not demonstrate better representation, retained teacher quality, efficiency over neural models, FAUSTUS equivalence, or historical failure causation.

## Minimum test

1. Check the original first-party archive URL for response code, content type, declared size, and redirect host. Download only if it is the source repository's linked archive, the archive is at most 3 GiB, and at least 3 GiB of free space will remain afterwards. Do not follow community mirrors. Record final URL host, response headers, byte length, SHA-256, and any redirect; redact transient tokens if a redirect is signed.
2. Inspect only the archive's top-level manifest and README/license files first. Continue only if their usage terms are compatible with the source repository's CC BY-SA 4.0 statement and they identify the source version. No question/answer/program/KB row is opened until this terms gate passes.
3. From official `train.json` and `val.json`, compute only the preregistered grouping key, split sizes, shape/function/depth coverage counts, duplicate-question hashes, and length/cost aggregates. Do not print or archive question text, argument literals, or KB facts. Official `test.json` remains unopened; validation answers remain unopened.
4. Create a small synthetic KB and hand-written KoPL programs, independent of KQA Pro rows. Cover each of the 27 source-listed functions once (`FindAll`, `Find`, `FilterConcept`, `FilterStr`, `FilterNum`, `FilterYear`, `FilterDate`, `QFilterStr`, `QFilterNum`, `QFilterYear`, `QFilterDate`, `Relate`, `And`, `Or`, `What`, `Count`, `SelectBetween`, `SelectAmong`, `QueryAttr`, `QueryAttrUnderCondition`, `VerifyStr`, `VerifyNum`, `VerifyYear`, `VerifyDate`, `QueryRelation`, `QueryAttrQualifier`, `QueryRelationQualifier`), plus branched, nested, and invalid-sequence fixtures. Compare an independently implemented literal reference evaluator to the pinned local KoPL engine. Preserve each fixture and both outputs.
5. On the assigned fit-partition training rows, replay the gold programs through the shared engine and compare answers using the first-party `evaluate.py::whether_equal` rule (numeric normalization and date/year equivalence, otherwise exact string equality). This is an O-style executor/data-integrity diagnostic, not a model result; require at least 99.5% parity. Save only counts, failure categories, and SHA-256 row fingerprints; never save question, answer, literal, or KB content. No dev/confirmation answer may be read.
6. After the rights gate, load `kb.json` through the engine without emitting facts. Record only byte length, counts by object type, initialization CPU/wall time, and peak RSS. Do not write KB facts into logs or results.
7. On a deterministic sample of 256 **fit-partition train rows only**, profile tokenization and forward/backward for both H1 candidate routes using one CPU worker. Route A is the first-party `Program/Parser` two-layer GRU (300 word dimensions, 1,024 hidden dimensions, batch 64, learning rate 0.001, weight decay 1e-5, 100 epochs, max decode length 20) initialized from Stanford GloVe `glove.840B.300d` vectors (2.03 GB source archive, PDDL 1.0 per the [official GloVe page](https://nlp.stanford.edu/projects/glove/)). Route B is `facebook/bart-base` revision `aadd2ab0ae0c8268c7c9693540e9904811f36177` (Apache-2.0), fine-tuned with batch 16, learning rate 3e-5, weight decay 1e-5, 25 epochs, 10% linear warmup, AdamW epsilon 1e-8, gradient clipping 1.0. The fit-only sample is the same for A/B and the projection includes three seeds (17, 23, 41), full tokenizer and model initialization, and checkpoint saves. Fix source/target limits at 512 tokens; the train/dev/confirmation length scan must show zero gold-target truncation and zero overlength programs for A before any model scoring. Both routes' predicted function/input lists and gold programs are converted to the same `kopl==0.0.5` MIT `KoPLEngine`; do not mix in `Program/executor_rule.py` during scoring. The profile is a budget screen only: no dev/confirmation rows or quality metrics. Record process CPU time, wall time, max RSS, shapes, backend, precision, and software/source hashes. The first-party scripts are not run unmodified: `Bart_Program/train.py` hard-codes seed 666 despite a CLI seed argument; the launcher must seed Python, NumPy, and Torch with the registered seed.

## Registered group split

The grouping key is the canonical program shape, built from the released program's ordered steps while excluding all literal `inputs`:

```text
shape = [(step.function, step.dependencies), ...]
group_id = SHA256(UTF8("LRAR-R103-KQA-PRO-v1\n" + canonical_json(shape)))
bucket = integer(first_8_hex_digits(group_id)) mod 10
```

- Fit: buckets 0–7, official `train.json` only.
- Development: bucket 8, official `train.json` only.
- Confirmation: bucket 9, official `val.json` only.
- Any question whose NFC-normalized, lowercase, whitespace-collapsed question-text SHA-256 appears in more than one assigned partition is removed from all affected partitions and counted; text is never written to the audit output.
- No validation question, answer, program literal, candidate answer, or test file may enter training, vocabulary construction, hyperparameter selection, or model selection. The confirmation questions and programs may be structurally fingerprinted for split assignment and coverage counts after this preregistration; confirmation answers remain sealed until a later performance protocol and one-time scoring are approved by code freeze.
- The standard public random test is not used as independent confirmation. The custom confirmation is public validation data with a new program-shape group restriction, not a hidden test set.

## Feasibility decision rules

`PASS_FEASIBILITY` requires every item below:

1. Archive license/source manifest is internally consistent and compatible with the first-party CC BY-SA 4.0 statement; model/code licenses are separately recorded. No text or rows are republished.
2. A separately written literal reference evaluator and the pinned `kopl==0.0.5` MIT `KoPLEngine` match every expected answer on all registered synthetic fixtures, with zero unresolved mismatches. The same `KoPLEngine` instance/configuration is the only executor used for A, B, and gold O in any later performance study.
3. After duplicate-question removal, fit has at least 10,000 examples and 100 distinct shapes; dev and confirmation each have at least 500 examples and 30 distinct shapes.
4. At least 20 distinct KoPL functions occur in dev and confirmation, and every function in those partitions occurs at least 100 times in fit. At least three distinct reasoning-depth strata (one, two, and three-or-more operators) each have at least 50 examples in dev and confirmation.
5. The fit-only gold program replay reaches at least 99.5% exact answer parity with gold answers.
6. No gold program in fit, dev, or confirmation exceeds route A's 20-step decode limit; no gold target for either route exceeds 512 tokenizer tokens.
7. The fixed 256-row profile plus the exact registered fit recipe projects to at most 21,600 process-CPU seconds total across the three seeds and both H1 routes, and at most 12 GiB peak RSS. Fit recipes are not scaled or shortened after observing dev/confirmation outcomes. If this budget gate fails, do not train; retain the candidate and profile as a resource failure and draft a separate, explicitly narrower preregistration if justified.

If any gate fails, mark this candidate stage `FAIL_FEASIBILITY` or `NOT_RUN` with the exact failed condition; do not describe it as an H1/H2/H3 failure. If a gate cannot be determined without opening protected fields, mark it `UNCERTAIN` and keep those fields closed.

## Cost scope and host

This task's recorded preflight host is the selected Cloud executor: Linux x86_64, Python 3.12.14, CPU PyTorch 2.6.0, Transformers 4.46.3, five visible CPUs, no CUDA/NVIDIA device, 17 GiB RAM, and 11.29 GiB free disk at registration. These are point-in-time values; the execution report must capture them again. No paid API or external compute is permitted.

The full intended path for a future learned route includes input tokenizer, encoder, autoregressive decoder, program parser/validity checks, shared KoPL engine, answer normalization, and all required loaded KB indexes. This preflight records tokenization, train-step, model storage, executor fixture and KB-loading costs separately; a 64-row projection is not a measured full-run result. No inference-speed claim follows from this screen.

## H1/H2/H3 boundaries

- **H1 `NOT_RUN`:** Future comparison is BART-base text-to-KoPL versus the first-party two-layer GRU-with-question-attention parser, both fed into the same pinned KoPL executor. This tests the representation/parser package with the execution engine held fixed. A positive result would not isolate pretraining from model architecture/capacity. BART uses the public Apache-2.0 Hugging Face checkpoint, not the author-hosted fine-tuned KQA Pro checkpoint.
- **H2 `NOT_RUN`:** Future study may compare an attention-free compact GRU student to the BART-base parser/engine route on the same frozen confirmation groups. Any offline teacher generation/distillation is reported separately from inference. The required accuracy and full-path resource thresholds will be frozen in a later preregistration before dev labels are opened or confirmation answers are accessed.
- **H3 `NOT_TESTED_BY_THIS_TASK`:** A matched neural program executor on the same symbolic program and KB inputs has not been implemented or shown adequate. Gold-program engine parity is an O-style diagnostic only and cannot pass H3. A separate, source-appropriate H3 protocol is required.
- Historical claims: this dataset and study cannot prove why FAUSTUS or another historical method underperformed in its original setting.

## Controls, alternatives, and uncertainty

- **Alternative explanations:** split shape sparsity, question paraphrase or entity memorization, answer vocabulary, executor-version differences, model underfitting, tokenizer truncation, CPU threading, KB-load amortization, and source-parser implementation differences.
- **Controls:** exact pinned archive hash, deterministic group hashing, no confirmation-answer access before later code freeze, a shared runtime executor, executor parity fixtures, source and row hashes, and full-path cost accounting.
- **Uncertainty:** archive-level terms/version, split coverage, model token lengths, BART fine-tune compute, runtime compatibility with current PyTorch/Transformers, and availability of any author-provided checkpoint rights remain unresolved before the preflight.

## Preservation and next action

Archive failed downloads and partial runs without overwriting them. Store only manifest/hash information and aggregate results in the public repository; do not upload raw KQA Pro question/answer/KB payloads or fitted checkpoints. The first artifact after this preregistration is the source/rights and split-feasibility report. H1/H2 training requires a separate frozen performance protocol after this gate passes. H3 remains separate.
