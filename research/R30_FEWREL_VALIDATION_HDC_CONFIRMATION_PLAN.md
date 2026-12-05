# R30: FewRel validation confirmation of MiniLM-to-HDC representation transfer

Registered 2026-12-05 **before downloading, parsing, or embedding `val_wiki.json`**. Status: `PREREGISTERED_NOT_RUN`. This is a public development split, not blind confirmation. The hidden FewRel test is unavailable and will not be accessed.

## Motivation and scope

R24's train-only episodic screen found MiniLM-to-bipolar HDC at 74.40% mean accuracy versus lexical HDC at 62.02% on 120 episodes (H1 screen PASS, +12.38 pp, 95% hierarchical CI +9.47 to +15.25). R24 did not inspect official validation; it therefore did not test transfer to unseen relation classes. R30 repeats the frozen representation/mechanism comparison on FewRel's author-provided public validation split, which has relation classes disjoint from train. This is a separately registered public-validation confirmation, not a hidden test or uncontaminated generalization result. The HDC mechanism, encoder, projection, and thresholds are not tuned from validation.

R22's lexical-only candidate failed its train-only continuation gate; R30 is permitted as an additive candidate version because R24 separately passed its preregistered train-only H1 screen. R30 does not retroactively change R22/R24 outcomes.

## Hypotheses and comparisons

- **H1:** With the prototype HDC executor fixed, contextual MiniLM representations (B) improve 5-way, 5-shot accuracy by at least 3 percentage points over deterministic lexical n-gram HDC (A) on the same validation episodes. The screen also requires B ≥50% and the hierarchical paired 95% CI lower bound for B−A >0. This carries forward R24's frozen gate.
- **H3:** On identical projected bipolar vectors and episodes, HDC (B) is noninferior within 1 pp to multinomial logistic regression (C), and the full benchmark path is at least 2× faster for HDC. The complete suite includes the common tokenizer, MiniLM attention encoder, projection, feature generation, per-episode fit/prediction, and one-time startup amortized over the fixed 120-episode suite. This is a narrow same-input classifier comparison. Since the common encoder remains in both paths, this cannot establish attention-free H2.
- **H2:** Not tested. No model or feature is removed from online input encoding.
- **Historical cause:** Not tested. A public few-shot text benchmark cannot establish why a historical architecture underperformed.

## Data, sample, and fixed methods

- Source: author-maintained FewRel 1.0 repository at commit `278a2315d2138810a379cd8d5718914dc56e2582`, dataset-specific CC BY-SA 4.0. Validation file `data/val_wiki.json` has pinned Git blob SHA-1 `fe103ba5f52de1f0c070d66c7a8ba9de20c9f96c`, 3,534,147 bytes, as recorded in the R22 source audit. Verify blob and SHA-256 before parsing. Do not read hidden test.
- Verify that train and validation relation-key sets are disjoint using the pinned train file; train sentence content is not re-fit or embedded by R30. Record train-file provenance and overlap count only.
- Build 120 deterministic episodes: seeds `63012001`, `63012002`, `63012003`, `63012004`, 30 episodes per seed; sample 5 of 16 relation classes uniformly without replacement; sample 15 examples per class without replacement; use 5 support and 10 query examples per class. PCG64 and sorted relation keys; identical episode manifests for A/B/C. Keep data text out of the archive; store source IDs, predictions, counts, and hashes.
- **A:** frozen R24 word/character 2–5-gram feature hashing into 10,000-dimensional normalized vectors; bundle support vectors and classify by cosine to normalized class prototypes.
- **B (H1):** frozen `sentence-transformers/all-MiniLM-L6-v2`, immutable revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`, author R18 quantized ONNX CPU artifact; role-marked entities and published mean-pooling/L2 normalization. Project with R24's fixed PCG64 seed `22061206` Gaussian matrix (384×10,000, N(0,1)/sqrt(10,000)); sign-threshold to bipolar float32; use the exact A prototype HDC executor.
- **C (H3):** scikit-learn multinomial LogisticRegression on the same B vectors and episode support (`C=0.1`, `lbfgs`, `max_iter=200`, `random_state=20261205`, one thread). Record convergence warnings/iterations. No model selection or hyperparameter tuning on validation.
- Pin all downloaded model artifact hashes against `experiments/r18_minilm_h1/model_manifest_v1.json`. Single-thread ORT CPU, NumPy/BLAS and sklearn; feature embedding batch size 32; float32 features. Record CPU, software versions, initialization, tokenization, encoder, projection, feature, fit and query timings; model/storage bytes and peak process RSS. Report energy only if directly measurable.

## Analysis and decision rules

- Mean episode accuracy per method; paired B−A and B−C differences; 10,000-resample hierarchical bootstrap (relation-class resampling followed by seed-cluster and episode resampling), PCG64 analysis seeds `63012005` (quality) and `63012006` (speed). Report per-class distributions, macro and micro accuracy, confusion matrices, ties, and 95% intervals.
- H1: **PASS** iff B≥50%, mean B−A≥3 pp, and CI lower bound >0; **FAIL** iff B<50% or CI upper bound <3 pp; otherwise **UNCERTAIN**. This preserves the R24 fixed screen without tuning.
- H3 comparator adequacy requires C≥50% and no convergence warnings across 120 fits. If inadequate, H3=`NOT_RUN_COMPARATOR_INADEQUATE`. Otherwise **PASS_NARROW** iff B−C CI lower bound >−1 pp and complete-path C/B speed ratio CI lower bound ≥2; **FAIL_NARROW** if quality CI upper bound <−1 pp or speed CI upper bound <2; otherwise **UNCERTAIN**.
- Missing/failed runs are `NOT_RUN` or `UNCERTAIN`, never silently omitted. No validation-driven settings changes. If the external split fails H1, preserve R24's train-only pass and report the distribution-shift evidence separately.

## Independent audit and run sequence

1. Commit this plan, pinned validation source manifest, runner, independent verifier, dependency instructions, and exact commands before accessing validation examples.
2. Download only pinned train/validation files from the official repository; verify blob/SHA, split key disjointness, schema, counts, and within-class sample adequacy before generating episodes. No hidden test retrieval.
3. Freeze/hash episode manifests before embedding. Run A/B/C once; preserve failures and raw outputs additively.
4. Independent verifier reimplements episode sampling, marked text generation, feature hashing, MiniLM ONNX embedding, projection, HDC prototypes, logistic refits/predictions, bootstrap, gates, and hashes without importing runner helpers.
5. Archive only licensed-safe aggregate/ID artifacts; no sentence payloads. Report the public validation as development evidence and keep H1/H2/H3 and historical-cause claims separate.

## Limits

FewRel validation is public and may have influenced prior work or model pretraining; benchmark and Wikipedia/Wikidata overlap cannot be ruled out. The result concerns one 5-way/5-shot episode design and a projected MiniLM representation. R30 does not test natural-language knowledge extraction into an attention-free deployed artifact, multi-hop reasoning, FAUSTUS/SHRUTI, hidden test performance, or historical failure causation. Overall research objective remains **ACTIVE**.


## Post-run outcome (2026-12-05)

The independent verifier passes all 120 episodes / 6,000 predictions, independently re-embeds all 6,186 unique validation examples, verifies the 64/16 train/validation class split is disjoint, and reproduces all model fits and gates. A/B/C accuracy is 70.37% / 78.17% / 80.15%. H1 B−A class-macro hierarchical effect is +7.68 pp (95% CI +1.41 to +13.76): `PASS_PUBLIC_VALIDATION`. H3 B−C is −1.99 pp (95% CI −5.16 to +0.47) and full-path C/B ratio is 1.062 (95% CI 1.057–1.066), so `FAIL_NARROW_PUBLIC_VALIDATION`; the speed criterion decisively fails. This public split is not blind, and the hidden test remains unopened. H2 and historical causation are not tested. The frozen runner omitted class-score vectors, so exact tie counts cannot be reconstructed; this is disclosed as a reporting deviation and does not alter accuracy/timing decisions. Full report, raw output, independent audit, and supplementary analysis are in [R30 result archive](../results/fewrel_validation_hdc_20261205_r1/README.md). Overall goal remains ACTIVE; next task must use fresh data and target attention-free transfer, without retuning R30's validation classes.
