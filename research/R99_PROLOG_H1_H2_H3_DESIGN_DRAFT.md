# R99 official Prolog GeoQuery: H1/H2/H3 design draft

Date: 2026-12-07. Status: **PRE-PAYLOAD DESIGN DRAFT; NOT PREREGISTERED; NO DATA/MODEL RUN.** This design applies only to UT Austin's GPL 2.0 Prolog-format `geoqueries880`, `geobase`, and `geoquery` files. It does not use the separate WASP FunQL XML or NQG split IDs. A future use must comply with GPL 2.0; the repository will not retain the corpus until data/artifact distribution terms are resolved. R75 remains the primary FAUSTUS-aligned H1 candidate.

## Research question and historical boundary

Can a modern text representation improve a source-grounded shift-reduce semantic parser while the parser transitions and query interpreter remain fixed; can an offline teacher's useful behavior then be compiled into a small attention-free execution path; and does that classical path outperform a competent lightweight neural parser on the same inputs?

This is a **CHILL-inspired** study unless the original CHILL source, Prolog dialect, and historical runtime are recovered and reproduced. The 880-example official release is later than the 250-example corpus reported in the 1996 CHILL experiment. No result from the 880 release will be described as a reproduction of the 1996 experiment. The source audit identifies separate candidate constraints (task/coverage, semantic lexicon, learning bias/data volume, and ILP/Prolog cost) but does not establish historical causation.

## H / T / D / C / U

- **H1:** With a CHILL-inspired shift-reduce state machine, transition/operator inventory, decoder, and executable query semantics held fixed, contextual pretrained text features improve held-out end-to-end answer quality over a competent lexical feature representation.
- **H2:** An offline contextual teacher can be distilled into a compact symbolic transition/lexicon artifact that preserves answer quality and reduces serving cost without any transformer or attention call at inference.
- **H3:** The compiled symbolic route is noninferior in answer quality and more efficient than a competent directly trained small neural semantic parser. This is separate from H2 and separate from any mechanism-specific comparison.
- **T:** Use only the official UT Prolog variant. Parse each supported gold logical form into a canonical AST/action trace; execute it against the same Geobase semantics for every route. Fit on grouped train data, select on development, and score one frozen grouped confirmation set. Use three fixed model seeds. Before registration, audit the payload's operator coverage, row provenance, exact/near-duplicate questions, equivalent ASTs, database entity overlap, cluster counts, and a separately implemented interpreter against the official interpreter on every supported gold query.
- **D:** No experiment advances unless (i) both interpreters return identical answer sets for every supported gold query, (ii) all model outputs parse and execute under the frozen grammar or are scored as failures, (iii) the split has at least 30 independent confirmation clusters after grouping, and (iv) the baselines pass their predeclared development adequacy gates. For confirmatory H1, denotation/answer-set accuracy is primary; B must be adequate and beat A by at least 3 percentage points with paired 95% cluster-bootstrap lower bound above zero; normalized logical-form exact match, invalid-query rate, parse failure, spurious parse, and operator-wise results are secondary. H2 and H3 each require ≤1 pp loss at the paired 95% cluster-CI boundary, ≥2× full-path throughput (CI lower bound ≥2), inference artifact size and peak memory no greater than the comparator, and zero serving-time attention for the compiled route. If a neural comparator is inadequate, H3 is `NOT_RUN_INADEQUATE_BASELINE`.
- **C:** A lexical baseline may be weak, while the neural model may exploit names/templates; denotation collisions can hide logical-form errors; query execution cost/backend may dominate parser cost; the public corpus has limited size and is not a blind test. Operator generation and lexicon access can confound a representation-only claim. Grouping by AST/template may leave too few independent confirmation clusters.
- **U:** No corpus content has been inspected. Exact target syntax coverage, sample/group counts, model choice, action-label derivation, compiler extraction algorithm, split seed, runtime/backend, power, and artifact-distribution treatment remain unverified. H1/H2/H3 are `NOT_RUN`; historical cause remains `UNESTABLISHED`.

## Candidate comparison groups

| Group | Representation/learning | Execution | Role |
|---|---|---|---|
| A | Sparse lexical/phrase features over the same canonical transition states and gold-derived action traces | Frozen shift-reduce parser plus fixed query interpreter | H1 symbolic-feature control |
| B | Pinned contextual encoder plus the same transition/action decoder and query interpreter | Same shift-reduce transitions | H1 modern representation; H2 teacher |
| C | Offline teacher-derived sparse semantic lexicon and finite transition/action rules | Attention-free symbolic shift-reduce executor plus same interpreter | H2 deployable candidate |
| F | Directly trained compact MLP semantic parser over frozen input features | Same query interpreter | H3 lightweight neural comparator |
| O | Gold logical form | Independent query interpreter and Geobase | Diagnostic ceiling only |

A and B must use the same train/dev rows, transition inventory, action normalization, decoding constraints, and downstream interpreter. If this cannot be achieved without changing the mechanism or giving B privileged query structure, the H1 contrast is invalid and must be redesigned before fitting. C's extraction may read only the frozen teacher and its training data; it may not query gold confirmation labels, repair rules from the oracle, or use the confirmation set. F must have an independent development adequacy result before H3 is adjudicated.

## Input, output, and split design

- **Input:** original English question text. A separately frozen shared database entity recognizer/alias inventory may be supplied to every route only if it is present in the official source package; report its errors and cost. Do not hand-inject gold entity spans into one route.
- **Gold output:** executable Prolog-style query in the official representation. Record a canonical AST for exact-form comparison, but judge semantic answer-set equality with order ignored, matching the 1996 paper's outcome.
- **Coverage gate:** after licensed payload access, enumerate predicates/meta-predicates, arity, term forms, free variables, unsupported constructs, exact/near duplicates, sentence templates, and AST shapes. Report source-level corpus coverage separately from model accuracy. Never silently drop unsupported rows; define eligibility before looking at held-out outcomes.
- **Split proposal:** group identical normalized question strings, normalized question templates, and canonical ASTs before assigning a target 60/20/20 train/dev/confirmation split. Allocate whole groups with a fixed seed; also report entity-disjoint performance as a separate diagnostic only if enough groups remain. If grouping produces fewer than 30 confirmation clusters or severe size imbalance, mark `NOT_READY` and redesign without opening confirmation scores. Do not reuse NQG split IDs because they refer to a separate FunQL variant whose row mapping and terms are not cleared.
- **Data handling:** fetch only the official GPL 2.0 Prolog files after the data-access protocol is frozen. Record source URLs and byte hashes. Keep corpus files and any row-level predictions out of public Git until the project decides how to comply with the license for all distributed artifacts; publish aggregate metrics, code, checksums, and a direct download/reproduction instruction instead.

## Full-path cost boundary

For B and F, time raw text tokenization/feature extraction, decoding, query construction, query execution, and answer serialization. For C, time tokenization, sparse lexical lookup, symbolic transitions, query execution, and answer serialization. Charge the same Geobase load/index policy to all routes and report startup separately from steady-state. Report batch size 1 latency distribution, throughput, model/artifact bytes, isolated peak RSS, and energy only if measured with a physical meter. Record teacher training, extraction, and artifact-build costs offline; report lifecycle break-even as a sensitivity analysis. Do not use per-component timing or JSON-only parsing as an end-to-end result.

## Next gate

The source/terms scope and a pre-fetch manifest are now recorded in [R99 data access manifest 001](R99_DATA_ACCESS_MANIFEST_001.md); the exact-host retrieval utility is [scripts/fetch_r99_official_geoquery.py](../scripts/fetch_r99_official_geoquery.py). The next authorized step is to fetch only the three named official files to an untracked local directory and perform a payload-level **metadata and coverage audit only**: no model training and no confirmation scoring. If the supported query language, group counts, independent interpreter, or baseline feasibility fail, preserve the audit and reconsider R99 before any model fitting. Only a passing feasibility audit permits a separate preregistration and fresh evaluation run.
