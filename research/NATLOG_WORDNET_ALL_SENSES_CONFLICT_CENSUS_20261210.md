# WordNet all-senses relation conflict census

Date: 2026-12-10. Status: **PREREGISTERED_EXHAUSTIVE_NOUN_GRAPH_CENSUS; NO_BENCHMARK_DATA**.

## H / T / D / C / U

- **H:** Existentially aggregating noun hypernymy over every sense of a lemma can return contradictory directionality for some ordered lemma pairs: a pair can have both `LEFT_ENTAILS_RIGHT` and `RIGHT_ENTAILS_LEFT`, or be equivalent in one synset and directional in another.
- **T:** On the already hash-verified WordNet 3.0 `index.noun` and `data.noun`, enumerate all noun lemma pairs with (a) at least one shared synset, or (b) a transitive `@`/`@i` path between any senses. Record unique directed lexical pairs and the two preregistered contradiction types. Exclude self-pairs. Use each source synset's exact ancestor closure, with semantic pointers only. No WordNet examples, corpus rows, classifier, parser, or new downloads.
- **D:** PASS if either contradiction count is greater than zero; FAIL if both are zero. Report the exact counts and up to 25 lexical examples, with their noun-sense counts and synset-level witnesses. This is an exhaustive census of this noun graph, not a sample estimate. Do not change the criterion after seeing output.
- **C:** A contradiction is evidence about the chosen all-senses existential aggregation, not an intrinsic inconsistency in WordNet: the paths may involve different senses. It does not establish that a context-aware model can disambiguate them or that the conservative abstention policy is best.
- **U:** No contextual sense selection, lexical entailment gold labels, benchmark coverage, sentence inference, H1/H2/H3, performance comparison, or historical-cause claim. Exact result depends on WordNet 3.0 noun graph and project aggregation rule.

## Frozen aggregation definitions

For distinct noun lemmas `L,R`, `LEFT_ENTAILS_RIGHT` exists when any noun synset for `L` reaches any noun synset for `R` along zero or more parent steps of `@` or `@i` (at least one edge); `RIGHT_ENTAILS_LEFT` is the reverse. `EQUIVALENT` exists when any noun synset contains both lemmas. Contradiction classes are:

1. **Bidirectional:** both directional flags exist for the same ordered lexical pair.
2. **Equivalence-plus-direction:** an equivalent pair also has either directional flag.

Count each unordered lemma pair once per contradiction class. A pair may occur in both classes. Keep OOV out of the census. Pair sense counts are those in `index.noun`.

## Source and reproduction

Use only WordNet 3.0 noun index/data from the official, hash-verified DB-only archive already recorded in [attempt002](../results/natlog_wordnet_lookup_resource_preflight_20261210_attempt002/archive_metadata.json). The pointer and offset interpretation follows Princeton's `wndb(5WN)`, “Index File Format” and “Data File Format”: <https://wordnet.princeton.edu/documentation/wndb5wn>. Hypernym transitivity and type/instance distinctions follow Princeton's “What is WordNet?”, “Relations”: <https://wordnet.princeton.edu/>.

The census script is `experiments/natlog_h1/audit_wordnet_all_senses_conflict_census.py`. Freeze this plan and implementation in Git before executing it. Preserve output and environment. Overall objective remains **ACTIVE / NOT COMPLETE**.
