# R83 H1 protocol amendment 001: frozen task and model candidate

Date: 2026-12-07. Status: **PRE-DATA DESIGN AMENDMENT; NOT REGISTERED.** This amendment narrows the H1 draft to relation/role extraction followed by a fixed marker executor. No corpus has been generated, model weights loaded, or confirmation split accessed. Final registration is blocked on implementation review and resource verification.

## Hypothesis boundary

- **H1 only:** with a shared proof graph and query executor, a learned pretrained text representation improves extraction of directed implication links from controlled English compared with a frozen rule-based parser, on held-out cue-word families. H2 and H3 are not tested here.
- This tests representation transfer for a narrow semantic-link acquisition task. It cannot establish open-domain inference or explain why historical systems failed.
- **T:** each theory is a directed graph of atomic propositions and implication edges. A fixed forward marker executor answers reachability. The oracle independently computes transitive closure and balanced positive/negative queries. The initial experiment excludes conjunction rules, negation, quantifiers, and contradictions; it extends the data-free prototype only if a separate preregistered amendment is approved.

## Candidate comparison

- **A:** frozen deterministic parser using explicit cue lexicons and templates for the eight training cue families. It extracts either `A_TO_B`, `B_TO_A`, or `NO_EDGE`; unknown forms yield `UNPARSED`, never guessed labels. No training labels, development tuning, or confirmation information are used.
- **B:** `BAAI/bge-small-en-v1.5` at immutable revision `5c38ec7c405ec4b44b94cc5a9bb96e735b38267a`, using the audited model manifest in `experiments/faustus_r87_view_application/model_manifest.json` as the initial pinned-file reference (MIT declared there; weight SHA-256 `3c9f31665447c8911517620762200d2245a2518d6e7208acc78cd9db317e21ad`, 133,466,304 bytes). Freeze encoder weights. Form one vector from final-layer CLS plus mean-pooled token vectors for the two deterministically detected proposition spans; fit a three-class scikit-learn logistic head (`saga`, L2, `C=1`, `max_iter=3000`, `tol=1e-4`) on training records only. Candidate seeds: `[17,23,41]`. Exact preprocessing, package lock and file hashes must be revalidated before final registration.
- **O:** independently generated gold graph through the same marker executor; diagnostic ceiling only.
- Inputs to both A/B include the same proposition-alias inventory and candidate pair. Span detection/alias lookup is deterministic and charged to both routes. B is an online attention model for this H1 study; it makes no lightweight-serving claim.

## Proposed frozen data design

Create 16 distinct, semantically unambiguous cue families: eight training, four development, and four confirmation. Each family realizes forward implication, reverse mention order, and a non-implication control. The exact wording and word-to-label mapping must be committed before any corpus generation. Keep each cue family disjoint across partitions. Each development/confirmation theory has 12 implication edges plus 6 non-edge controls; each fit theory has six implication edges plus 6 non-edge controls (the held-out component is absent); theories and proposition aliases are disjoint by split. Use 800 fit theories, 200 development theories, and 400 confirmation theories; each theory contributes 10 balanced reachability queries (five positive and five negative) with proof depths 2–5 in fit, 2–6 in development, and 2–8 in confirmation. Assign immutable independent theory-generator seeds before generation. Do not make confirmation rows until all development gates pass.

Generate all training and development records from a deterministic CC0 project-authored generator. Freeze the generator, split manifest, oracle, baseline, scorer, environment lock, and exact cue families first. Independently audit graph closure, split disjointness, label balance, and rendered meaning on hand-authored examples. Preserve raw generated records, model predictions, timing samples, and every seed output without overwriting.

## Proposed H1 gates (must be confirmed before registration)

- Data/oracle integrity: zero mismatches; no split overlap in theories, aliases, or cue families; O answers every query exactly.
- Development adequacy: A exact query accuracy in `[55%, 99.5%)`; B edge macro-F1 at least `0.90`; B exact query accuracy at least `90%`; and B−A at least `5` percentage points. Failure closes confirmation (`NOT_RUN_INADEQUATE_BASELINE`, `NOT_RUN_MODEL_ADEQUACY`, or `NOT_RUN_CEILING` as appropriate); do not relax a threshold after seeing results.
- Confirmation uses three paired training seeds and 4,000 queries from 400 independent theory clusters. H1 PASS requires O exact, B exact query accuracy at least `95%`, B within 1 pp of O, B−A at least `5` pp, and a 10,000-replicate paired hierarchical bootstrap 95% lower bound above zero, resampling model seed then theory cluster then query. H1 FAIL if the 95% upper bound for B−A is at or below zero or if B misses the absolute floor; otherwise UNCERTAIN.
- Report edge exact match, edge precision/recall/F1, exact query accuracy, positive/negative strata, proof depth, cue family, individual seed, and paired intervals. Measure full raw-text-to-answer path for A/B; include tokenizer, BGE forward, pooling, head, graph assembly, marker propagation, and answer extraction. Record model bytes, peak RSS, CPU/backend/thread/precision, raw latency, startup and offline fitting costs. H1 is quality-first; a speed result is descriptive and does not satisfy H2/H3.

## Current decision and open gate

The explicit held-out cue-family design creates a deliberate lexical-transfer challenge while holding proof computation fixed. This is appropriate only if A is complete for all training forms and unknown test forms are treated as unknown; the result would concern bounded lexical-semantic transfer, not general language. A data-free review must check that the cue families are genuinely unambiguous, that A implements every training construction, and that the independent oracle is not imported by the runtime. Then verify local BGE download/inference and memory/time before registration. If the frozen task does not support a fair comparison or B cannot run within available resources, record the gate and redesign before data generation.

Amendment 002 supersedes this amendment's cue-family-disjointness rule and development baseline floor; see [Amendment 002](R83_H1_PROTOCOL_AMENDMENT_002.md). Overall objective remains ACTIVE. This amendment is not a registered protocol and authorizes no benchmark data generation or performance claim.
