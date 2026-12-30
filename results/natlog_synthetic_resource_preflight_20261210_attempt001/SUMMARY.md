# Synthetic resource preflight attempt001

Status: **PARTIAL_PASS_TIMING_ONLY_RSS_NOT_ISOLATED**. The fixed pre-run synthetic workload completed all five seeds for dense and sparse heads and the lookup/parser microprofiles. No corpus, WordNet database, MiniLM model, or paid API was used. No real model training occurred.

## Measurements

- Dense 12,000 × 384 float32 logistic fits: 0.0409 s median (range 0.0350–0.0513); all converged in 3 LBFGS iterations.
- Sparse synthetic TF-IDF/logistic fits: 2.171 s median (range 2.120–2.454); all 50,000-feature vocabularies, 5–7 solver iterations.
- Combined dense+sparse five-seed child wall: 15.87 s; maximum process RSS observed across children 371016 KiB. RSS is an aggregate high-water mark across sequential children, not per-arm attribution.
- Parser cold model load: 0.371 s. Forty warm two-sentence routes: median 5.33 ms, maximum 8.76 ms. Parser child usage is cumulative across prior benchmark children and cannot isolate parser RSS.
- Integer-set positive membership path (all 2,000 queries hit): 10k left entries 0.207 ms; 100k 0.525 ms; 1M 3.880 ms. These are Python sets, not WordNet query timings.

## Interpretation and limitations

These are only synthetic CPU costs. Sparse features were randomly generated, not WHiC; the dense vectors were random Gaussian values. The fit excludes MiniLM loading/tokenization/feature extraction, WordNet installation/indexing and lexical traversal, real dataset parsing, feature caching, duplicate filtering, five-fold or development selection, predictions, bootstrap analysis, and full NatLog coverage/fallback paths. Thus this does **not** close the five-seed total-budget gate or authorize data access. H1/H2/H3 remain `NOT_RUN`.

The child peak RSS values come from `resource.getrusage(RUSAGE_CHILDREN)` and are cumulative maximum high-water marks, not per-process fresh measurements. Do not compare them as arm-specific memory.
