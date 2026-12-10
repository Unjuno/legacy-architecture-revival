# WordNet all-senses conflict census attempt001

Status: **PASS_ALL_SENSES_CONFLICT_EXISTS**. The exhaustive WordNet 3.0 noun-graph census found 461 unordered lemma pairs with both directional hypernym flags, and 1,266 with a shared synset plus a directional path through another sense. The classes may overlap; do not add them to estimate a union. It found 2,307,158 distinct ordered pairs with at least one hypernym direction and 104,962 equivalent lexical pairs.

An example bidirectional pair is `abnormality`/`subnormality` (4 and 2 noun senses): left-to-right witness offsets `05646535 → 05646218`, reverse witness `14505667 → 14501726`, with no shared synset. An equivalence-plus-direction example is `abasement`/`degradation` (2 senses each): shared synset `14440623` plus a direction witness `00273449 → 00271263`. These are sense-aggregated graph paths, not contextual judgments.

This directly establishes a limitation of the project’s existential all-senses aggregation: polysemy can yield mutually incompatible relation categories. It does not show WordNet is inconsistent or that contextual WSD would fix the task. The registered conservative response (retain ambiguity / abstain) is warranted as an interface safety behavior, but actual abstention prevalence in WHiC/FraCaS is still unknown. No benchmark data, examples, model, sentence answers, H1/H2/H3, or efficiency comparison were used.

A second full run reproduced all counts and example witnesses; elapsed time and RSS are descriptive only. Reproduce from repository root with `python experiments/natlog_h1/audit_wordnet_all_senses_conflict_census.py`. The plan and exact limits are in [preregistration](../../research/NATLOG_WORDNET_ALL_SENSES_CONFLICT_CENSUS_20261210.md). Overall objective ACTIVE / NOT COMPLETE.
