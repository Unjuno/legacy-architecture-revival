# NatLog synthetic complete-path preflight — attempt002

**Status: `PASS_ROUTE_WIRING_ONLY`; no data, H1, H2 or H3 result.** This exact rerun followed the [frozen preflight](../../research/NATLOG_FULL_PATH_SYNTHETIC_PREFLIGHT_20261210.md) and [amendment001](../../research/NATLOG_FULL_PATH_SYNTHETIC_PREFLIGHT_AMENDMENT_001_20261210.md). Attempt001's comparator bug remains preserved as a failure.

## H / T / D / C / U

- **H:** A fixed route processes an upward `some`-restrictor substitution to YES and a downward `every`-restrictor substitution to NO, using only provided artificial concept extensions.
- **T:** For both pairs, the runner performed spaCy tokenize/parse, target selection, premise polarity projection, lemma edit alignment, synthetic lexical subset mapping, five-label conservative composition, and answer decoding. It stores complete trees, per-stage timings and outputs.
- **D:** **PASS**, 2/2 full paths. U1: UP polarity; premise concept subset of hypothesis; edit/composed relation `@`; answer YES. D1: DOWN polarity; same lexical inclusion; edit/composed relation `A`; answer NO. Both have one registered target SUB and all other token edits KEEP.
- **C:** The lexical feature provider supplies correct artificial finite extensions directly, and both examples were deliberately selected inside the implementation's narrow grammar. The output tests the route wiring, not word-sense acquisition or real-language truth.
- **U:** Only two authored cases, no independent linguistic reviewer, no WordNet retrieval, no learned WHiC model, no natural corpus, no phrase-structure comparison, and no statistical uncertainty. The answer decoder is a project convention. This does not establish NatLog historical equivalence, linguistic accuracy, H1/H2/H3, or comparative efficiency.

## Cost record

The child-process measurement was **1.2864 s wall** and **141,340 KiB peak RSS**, including model startup and two requests. Model loading took 0.4553 s. The measured cases took 8.81 ms and 5.20 ms each end to end after startup; parse and label normalization accounted for 8.61 ms and 5.11 ms, respectively. Alignment, polarity, synthetic lexical mapping, composition and answer decoding each took microseconds in this tiny fixture. These are single-process descriptive numbers with no comparison baseline, no repeated-run interval, no energy reading, and no complete H1 pipeline costs (feature extraction/training, actual lexical lookup, broader edit search, or unsupported-case handling). Do not report them as a speedup.

The model wheel SHA-256 was verified before use; the exact Python/spaCy lock and raw trees are archived. A separate saved-output verifier passes for the two answers, relation labels, substitution shape, and required stage-timing fields; it does not rerun parsing. No benchmark or external model service was used.

## Next gate

This closes only synthetic route wiring. Before any payload, perform a static audit of what the complete route actually supports: insertion/deletion policy, non-hypernym fallback, multi-edit composition, answer mappings for all five labels, parser coverage and multi-premise items. Then project the full five-seed CPU and memory budget. If the route cannot provide a meaningful denominator on the 75-item suite, record `NOT_RUN_SCOPE_OR_BUDGET` before content access. Overall research remains **ACTIVE / NOT COMPLETE**.
