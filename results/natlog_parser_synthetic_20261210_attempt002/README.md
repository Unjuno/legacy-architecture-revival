# Pinned parser synthetic adapter probe — attempt002

**Status: `FAIL`; no corpus evaluation or H1 result.** This was the eleven-case, predeclared synthetic compatibility probe under the frozen [plan](../../research/NATLOG_PARSER_SYNTHETIC_VALIDATION_PLAN_20261210.md) and [wording amendment](../../research/NATLOG_PARSER_SYNTHETIC_VALIDATION_AMENDMENT_001_20261210.md). Attempt001 remains unchanged.

## H / T / D / C / U

- **H:** With the exact spaCy `en_core_web_sm` 3.8.0 asset, the dependency-to-polarity adapter should match all 11 registered target POS, dependency labels and polarities, including scope boundaries when each of the `if` antecedent and root consequent contains one local negation.
- **T:** `PYTHONPATH=. /tmp/legacy-natlog-spacy38/bin/python -m experiments.natlog_h1.audit_pinned_parser_synthetic_attempt002`. It ran the 11 predeclared synthetic sentences and captured full trees and output labels.
- **D:** The preregistered all-fields rule returns **FAIL**: 10/11 rows match all registered fields. S1–S10 pass exactly, including the two-clause-negation targets (S8 UP inside the antecedent; S9 DOWN in the consequent) and the `every` restrictor case. S11's output polarity is correctly fail-closed as `UNSUPPORTED`, but spaCy emits target dependency `dobj`, not the plan's expected `obj`, so it fails the exact-label criterion.
- **C:** The mismatch reflects a dependency-label inventory mismatch rather than a failed polarity decision: spaCy's English parser uses legacy Stanford-style `dobj`, while the internal schema and plan use UD v2 `obj`. The plan's exact label expectation was therefore over-specific about parser output. This explanation is post-run and does not change the frozen FAIL decision.
- **U:** Eleven synthetic sentences do not estimate real-parser coverage. One parser, no human annotator, no phrase-structure comparison, no corpus data and no full inference path. Timing includes parser startup and only the listed 11-example route.

## Source-based diagnosis

The pinned parser emitted `dobj` for the direct object in S11 while the internal schema and plan used `obj`. The Universal Dependencies v2 source explains that `dobj` was renamed to `obj` ([Core Dependents in UD v2](https://universaldependencies.org/v2/core-dependents.html), “Rename direct objects”). The earlier English migration page also documents that older English UD treebanks retained `dobj` ([Migration Guidelines](https://universaldependencies.org/docs/en/overview/migration-guidelines.html)). This supports a narrowly scoped alias adapter for this parser's legacy label. It does not justify changing the outcome after the run; attempt002 remains FAIL.

## Mechanics and cost

The data-free hand-tree audit now passes 34 scope fixtures, four alignment fixtures and 127 polarity-composition chains. Two new fixtures test the same sentence with one `not` in each clause: embedded predicate polarity UP and consequent polarity DOWN. This validates the implementation against authored tree expectations, not spaCy output accuracy or full NatLog behavior.

The attempt002 parser process took 1.567 seconds wall and 142,272 KiB peak RSS for all 11 cases. It is a model-load-inclusive micro-run; it excludes lexical lookup, token edit alignment, relation composition, answer decoding and any comparison route. It does not support a speedup claim.

The MIT model wheel was verified against SHA-256 `1932429db727d4bff3deed6b34cfc05df17794f4a52eeb26cf8928f7c1a0fb85`; the isolated spaCy environment passed `pip check`. Exact lock, trees, timing and environment are archived. The copied `audit_dependency_alignment_at_attempt002.py` preserves the data-free verifier as it existed in the runner commit, so later label-map test additions do not invalidate this attempt’s checksum. No FraCaS, WHiC, WordNet database, external inference API or paid resource was accessed.

## Next step

Register a narrow parser-label normalization amendment mapping the observed `dobj` label to internal `obj`, citing UD documentation. Add a data-free adapter regression, freeze a new parser-probe runner, then run a distinct attempt003 with the same synthetic input set. Preserve all three attempts. Keep H1 `DRAFT_ONLY`; no benchmark scoring or training is authorized by this mechanics result. Overall research remains **ACTIVE / NOT COMPLETE**.
