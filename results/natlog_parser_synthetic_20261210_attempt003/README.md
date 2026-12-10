# Pinned parser synthetic adapter probe — attempt003

**Status: `PASS_SYNTHETIC_INTERFACE_ONLY`; no benchmark, H1, H2 or H3 result.** The eleven cases and decision rule were frozen in the [plan](../../research/NATLOG_PARSER_SYNTHETIC_VALIDATION_PLAN_20261210.md), with exact sentence wording in [wording amendment001](../../research/NATLOG_PARSER_SYNTHETIC_VALIDATION_AMENDMENT_001_20261210.md). The parser-label bridge was predeclared in [normalization amendment001](../../research/NATLOG_PARSER_LABEL_NORMALIZATION_AMENDMENT_001_20261210.md) and implemented before this run.

## H / T / D / C / U

- **H:** On the pinned spaCy `en_core_web_sm` 3.8.0 outputs for the unchanged eleven synthetic cases, exact `dobj`→internal `obj` normalization plus the frozen adapter should match registered target POS, raw and normalized dependency labels, and polarity; raw labels remain visible.
- **T:** Run `PYTHONPATH=. /tmp/legacy-natlog-spacy38/bin/python -m experiments.natlog_h1.audit_pinned_parser_synthetic_attempt003`. The runner parses the exact cases, retains each token's raw `dep_`, maps only exact `dobj` through the predeclared alias, then applies the polarity adapter. A separate data-free audit checks the alias plus identity mappings.
- **D:** **PASS**, 11/11 cases match every registered field. S11 explicitly records raw `dobj`, internal `obj`, and `UNSUPPORTED` polarity for the object-quantified target. The other ten cases match exact POS/dependency/polarity. Attempt002 remains archived as a fixed FAIL under its original label expectation.
- **C:** This pass could reflect the tiny suite's narrow constructions. A label alias does not show that the parser found the correct analyses in real language. The UD v2 rename supports the vocabulary bridge, not equivalence of every parser's syntactic analysis.
- **U:** Eleven authored sentences, one parser, no independent annotator, no comparison to the Stanford constituency parser, no data estimate and no full inference path. This does not validate NatLog fidelity, linguistic accuracy, or H1/H2/H3.

## Results and cost

The data-free mechanics audit passes 34 dependency-scope fixtures, four token-alignment fixtures, 127 polarity-composition chains, and five dependency-label mapping checks. The parser process took **1.2269 seconds wall** and **140,852 KiB peak RSS** for model load and the eleven-example tokenize/parse/target/map/scope/serialize route. This is a descriptive process measurement, not a throughput claim or complete NatLog cost: lexical retrieval, edit alignment, relation composition, final answer generation, any baseline, and multi-run uncertainty remain absent.

The MIT model wheel SHA-256 is `1932429db727d4bff3deed6b34cfc05df17794f4a52eeb26cf8928f7c1a0fb85`; the isolated Python 3.12.14 / spaCy 3.8.0 environment and exact package lock are archived. Full dependency trees preserve `raw_dep` and `adapter_dep`. No FraCaS/WHiC rows, WordNet database, paid API, or external model endpoint was used. Replaying the frozen runner from the archived source produces byte-identical JSON.

## Next gate

Freeze and independently inspect the complete parse→scope→alignment→lexical relation→five-label composition→answer route, including fail-closed coverage, before opening any benchmark rows. Profile CPU time and memory for all components and a bounded five-seed feature-extraction/training projection. Only if the route and budget fit, amend the H1 protocol with exact asset hashes, license/provenance, pair-leakage rules, item/answer policy, seeds and thresholds. The 75 public FraCaS items remain exploratory only, and no historical-cause claim follows. Overall research remains **ACTIVE / NOT COMPLETE**.

## Primary label references

- Universal Dependencies v2, [Core Dependents](https://universaldependencies.org/v2/core-dependents.html), “Rename direct objects.”
- Universal Dependencies, [English migration guidelines](https://universaldependencies.org/docs/en/overview/migration-guidelines.html).
