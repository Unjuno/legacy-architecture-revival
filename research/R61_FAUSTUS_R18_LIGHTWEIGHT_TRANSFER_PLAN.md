# R61 fresh FAUSTUS-style relation transfer and runtime screen

Status: **PREREGISTERED / NOT_RUN** (2026-12-05). This is a new synthetic confirmation cycle motivated by R18's positive H1 and its unmeasured H2/H3, plus the R25 finding that sparse distillation can be much faster while losing substantial quality. R18's viewed train/validation/test and R19/R21b inputs are closed to selection and tuning.

## Source and task boundary

R61 reuses the R18 typed-edge/path-existence task definition, but creates a new generator version with relation wording not used in R18/R19 and entirely new nonce entities and seeds. Four relation labels feed the same fixed query-directed typed-path executor. Each story has 4–8 facts, one fixed positive and one disconnected-negative query. Gold entity spans and source/target ordering are supplied in every comparison. This remains generated, English-like relation classification, not natural-text generalization or a reproduction of all FAUSTUS/KODIAK behavior.

Before data generation, commit a template manifest and automated overlap audit against all archived R18/R19 relation strings. Use 6,000 train stories, 600 development stories, and 2,000 confirmation stories grouped into 20 fresh seed clusters; no exact template or nonce entity crosses splits. Each of the four relation labels is balanced in every partition. Freeze generator seeds, data hashes, software lock, runner, and independent verifier before fitting. If template overlap, group leakage, or label imbalance exceeds the fixed checks below, record NOT_RUN/FAIL and do not repair using confirmation data.

## Separate hypotheses

- **H1:** On fresh held-out relation wording, MiniLM-derived features improve fixed-executor answer accuracy over the frozen exact-cue extractor. This is a representation-only question; R18's H1 result is not pooled.
- **H2:** An attention-free student trained from MiniLM teacher probabilities on training stories preserves the teacher's confirmation answer accuracy within 1 percentage point while reducing full-path batch-one latency by at least 2×, model bytes and peak RSS. Teacher probabilities are generated only for train/dev; no test query is used for fitting, selection or threshold changes. Student inference consists of sparse word/character features, a linear classifier, typed-edge construction, and the unchanged symbolic executor.
- **H3:** The classical typed-edge executor with the best development-selected extractor (selection rule fixed below) is no worse than a simple non-attention raw-text MLP by more than 1 pp and is at least 2× faster end to end under matched CPU/backend/thread conditions. The MLP receives concatenated story facts and query text with explicit separators, predicts yes/no, and does not receive gold edges.

## Groups and fixed choices

- **A:** Frozen exact-cue rules authored before generation; unsupported patterns count as extraction errors.
- **B:** Pinned R18 `all-MiniLM-L6-v2` frozen teacher embedding plus the R18 multinomial logistic relation head; attention encoder remains in its full inference path.
- **C:** Attention-free sparse linear student trained on B's temperature-1 class probabilities over train only; at inference, emit one relation label per fact, construct typed edges, then use the fixed symbolic executor. Fix feature hashing at 2^18 word 1–2 and character 3–5 grams, L2 normalization, multinomial logistic readout, and regularization selection over `{1e-5,1e-4,1e-3}` on development macro-F1. No confirmation-side refit.
- **E:** Same sparse features/readout, trained on gold train labels. This separates value of teacher transfer from ordinary supervised fitting; use the same dev selection grid.
- **F:** One-hidden-layer width-128 `sklearn.neural_network.MLPClassifier` on the same 2^18 hashed word/character features of story facts and query concatenated in source order with fixed separators; ReLU, Adam, `alpha=1e-4`, batch size 128, `max_iter=200`, `early_stopping=True`, `validation_fraction=0.1`, `n_iter_no_change=15`, and seeds `{17,23,41}`. It is supervised on train labels only and is an attention-free neural answer baseline for H3.
- **O:** Gold typed edges through the fixed executor; diagnostic ceiling only.

H2's teacher is B and its sole student is C. H3 compares the development-selected classical route among A/C/E (selection by answer accuracy, then lower development median latency, fixed deterministic tie-break A<C<E) against F. H1 compares B against A. Report all groups regardless of which one is selected.

## H/T/D/C/U and gates

- **H:** Fresh held-out relation wording preserves R18's H1 signal and admits a lightweight H2 student and a meaningful H3 baseline comparison.
- **T:** Generate the three splits above; run all groups on identical stories and queries. Time cold startup separately and measure complete batch-one paths from raw text through features, edge assembly or answer readout, fixed inference, and output. Capture fresh-process peak RSS; model bytes include all inference-required weights and lookup tables. Report offline teacher extraction/distillation/fitting separately. Record CPU model, affinity, clock/governor availability, batch size, dtype, backend, thread count, dependency versions, warmups and raw latency samples. Bootstrap paired results by seed cluster with 20,000 draws and a committed PRNG seed.
- **D/H1:** `PASS` only if B's answer-accuracy gain over A is ≥5 pp and its seed-cluster 95% CI lower bound is >0. H1 is adjudicated independently of H2/H3.
- **D/H2:** First require B development answer accuracy ≥0.95. On confirmation, `PASS` only if C is within 1 pp of B (paired 95% lower bound ≥−1 pp), C is ≥2× faster end to end (95% CI lower bound ≥2), C has no more inference bytes or isolated peak RSS, and online attention/teacher calls are zero. Otherwise FAIL or UNCERTAIN per CI; no post-hoc gate changes.
- **D/H3:** F must reach ≥0.95 development accuracy and converge. `PASS` for the classical route only if its paired confirmation accuracy lower bound is ≥−1 pp relative to F, full-path speedup lower 95% bound is ≥2×, and model bytes and peak RSS do not exceed F. If F fails adequacy, H3 is NOT_RUN/UNCERTAIN, not a classical win.
- **C:** Synthetic templates and supplied spans simplify language; MiniLM pretraining familiarity can inflate transfer; a sparse classifier may exploit surface cues; nonlinear baselines and CPU kernels matter; two-query structures may favor fixed execution. Offline teacher construction can be expensive even if serving is cheap.
- **U:** One generated task family, one CPU backend, no true human language variation, no graph database execution, no energy measurement without a meter, and no causal evidence about historical failures. The result cannot establish general FAUSTUS superiority.

## Stop, audit, and archive rules

Run a train/dev-only protocol smoke and teacher adequacy check before generating or reading confirmation labels. If any H2/H3 dev comparator fails its declared floor, preserve the result and leave the corresponding confirmation claim NOT_RUN; do not use confirmation to select another baseline. Confirmation may be opened once after the hashes, code, and gate artifacts are committed. Never overwrite R18/R19/R25 results. Save generated examples, predictions, raw timings, checkpoints or distilled readouts, environment, checksums, failed attempts, independent replay, and H1/H2/H3 decisions in a fresh `results/` directory. No external paid API, remote inference, or accelerator is permitted.

## Provenance

R18 primary report: `results/r18_minilm_h1_20261204_r1/README.md`; frozen task protocol: `research/R18_MINILM_RELATION_REPRESENTATION_PLAN.md`. R19's distinct negative replication is `results/faustus_r19_minilm_h1_20261205_r1/README.md`. R25 sparse distillation result and limits: `results/fewrel_sparse_distillation_20261205_r1/README.md`. These are rationale and controls only; no past scores or inputs are pooled into R61.
