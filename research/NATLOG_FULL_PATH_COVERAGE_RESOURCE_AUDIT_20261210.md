# NatLog full-path support coverage and CPU budget audit

Date: 2026-12-10. Status: **STATIC_AUDIT_PASS_WITH_BLOCKERS; RESOURCE_PROJECTION_ONLY; NO_DATA_ACCESSED; NO_MODEL_TRAINED.** This audit follows synthetic route-wiring attempt002 and does not authorize payload access.

## H / T / D / C / U

- **H:** The current full-path runner's supported denominator is materially narrower than the 75-item FraCaS H1 draft; unimplemented route branches prevent a defensible five-seed experiment budget until feature/data-independent coverage and learning-cost inputs are measured.
- **T:** Inspect the frozen attempt002 runner, dependency adapter, alignment, lexical mapping and answer table; calculate one clearly scoped projection by multiplying observed per-case route time by 75 items × 5 seeds and add one parser/model startup per seed.
- **D:** Static support findings below are `CONFIRMED_BY_CODE`. The 5-seed estimate is `PROJECTED_NOT_MEASURED`; it excludes fitting, lexical retrieval, I/O, verifier, and unsupported item handling. Thus no full H1 budget pass.
- **C:** The 75-item challenge set may contain substantially fewer than 75 lexical substitutions; one shared parser process or cached parse could reduce startup costs. Conversely, richer edits, feature extraction, lookup, statistics and unsupported-route diagnostics could increase work substantially.
- **U:** No dataset payload or item-level inventory was inspected. No actual fit or feature-extraction timing exists. Two synthetic examples are not representative. The projection is only a lower-bound-shaped route-work estimate under the measured runner's narrow input contract, not a wall-clock guarantee.

## Static capability matrix

| Capability | Current implementation | Status / consequence |
|---|---|---|
| Single content-word substitution plus identity edits | Runner requires exactly one `SUB`, all other edits `KEEP`; target indexes must match that substitution | Supported narrowly; synthetic-only evidence |
| Insertion/deletion | Alignment emits `INSERT`/`DELETE`, but route rejects unless there is exactly one `SUB` | Unsupported; no edit polarity/lexical evidence policy |
| Multiple content edits | Any second non-KEEP edit violates `len(substitutions) == 1` | Unsupported; no sequential edit semantics exercised |
| Non-hypernym relation | Lexical mapper returns `STATIC_FALLBACK_REQUIRED`; runner supplies no fallback provider and does not catch this sentinel as a route | Unsupported; route may fail rather than return a scored answer |
| Nonmonotone polarity | Mapper returns `UNSUPPORTED_NONMONOTONE_REQUIRES_STATIC_ROUTE`; same missing route handling | Unsupported |
| Five answer labels | Table is `@, = → YES`; `A, | → NO`; `# → UNKNOWN` | All five have a mapping, but only `@` and `A` were exercised end-to-end. This is a project convention, not a recovered NatLog answer policy; conditional/explanatory labels are unresolved. |
| Multiple premises | API accepts one premise string and one hypothesis string; no aggregation/entailment policy | Unsupported; denominator policy draft excludes multi-premise cases, but exact inventory has not been checked |
| Parser coverage | spaCy en_core_web_sm 3.8.0; synthetic interface only 11 examples, and two complete routes | Real-suite coverage unknown; parser failures/out-of-scope structures count incorrect under draft |
| Token edits | Case-folded lemma Levenshtein, equal cost, KEEP/SUB/DELETE/INSERT tie priority | Does not implement NatLog constituent-span edit costs; ambiguous alignments unmeasured |
| Lexical representation | Handed-in finite extensions in two cases | No WordNet lookup, WHiC representation or learned features |

Static scan points: `run_synthetic_full_path_attempt002.py` `aligned_one_target` branch and `execute_case`; `hypernym_mapping.py` sentinels; `ANSWER_BY_RELATION`; runner signature `execute_case(nlp, table, case)` with singular premise/hypothesis.

## CPU and memory projection

Attempt002 observed 1.2864 s process wall and 141,340 KiB peak RSS for two cases, including 0.4553 s model load. Measured post-load full-case times were 8.8093 ms and 5.1959 ms. Using the conservative maximum of those two observed cases (8.8093 ms):

- **75 requests, one parser startup:** 0.4553 + 75 × 0.0088093 = **1.1160 s** route-only projected wall.
- **75 requests × 5 independent parser starts:** 5 × (0.4553 + 75 × 0.0088093) = **5.580 s** projected wall.
- **Peak RSS:** no additive growth inferred; if sequential independent processes, observed per-process peak is **141,340 KiB** each. Concurrent workers could multiply memory; not measured.
- If each of the 75 items contains two sentences, this estimate assumes the observed route cost already covers the pair (it does in attempt002).

These numbers are a mechanical lower-bound-shaped extrapolation from two authored examples. They omit MiniLM feature extraction, WHiC head fitting, five-seed artifacts, WordNet install/index/query, parser and route coverage checks, dataset reading, duplicate/reversal audit, repeated prediction, bootstrap statistics and review. The current draft proposes frozen MiniLM features but has no feature cache or head-fit benchmark; therefore **the total five-seed CPU budget remains unestimated**. Do not treat 5.58 s as an experiment budget or use it to authorize data access.

## Decision and next gate

- Static audit: `PASS_STATIC_SCOPE_ACCOUNTING`; significant gaps are explicit.
- Full route / 75-item support: `NOT_RUN`; coverage unknown and known unsupported construction families exist.
- Five-seed route-only arithmetic: `PROJECTED_NOT_MEASURED`, 5.58 s under five independent startups.
- Five-seed training/full pipeline: `NOT_RUN_BUDGET_INCOMPLETE`.
- H1/H2/H3: `NOT_RUN`.
- Data access: **remain gated**.

Before any payload access, complete a data-free feature/training budget: the synthetic 384-dimensional and TF-IDF head fits, parser cold/warm calls and Python set lookup are now measured in amended [attempt002](../results/natlog_synthetic_resource_preflight_20261210_attempt002/SUMMARY.md); initial attempt001 remains partial, but they do not include MiniLM extraction, actual WordNet lookup/indexing or a real-data feature cache. Measure those components or revise the plan to avoid them, and implement explicit fail-closed output for unsupported branches. Then review dataset rights and item policy and decide whether the 75-item screen has sufficient in-scope coverage. Overall project remains **ACTIVE / NOT COMPLETE**.
