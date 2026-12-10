# NatLog quantifier monotonicity finite audit — attempt001

**Status: `PASS_FIXED_COUNT_FEW_MECHANICS; FEW_RESTRICTOR_FORMALIZATION_IS_PROJECT_CHOICE`; parser, H1, H2, H3 and efficiency `NOT_RUN`.** The finite audit checks that the adapter's binary quantifier signatures agree with explicit set-theoretic formalizations. It does not establish full natural-language semantics or parser correctness.

## H / T / D / C / U

- **H:** Over a finite domain, the adapter signatures for `every/each/all`, `some/a/an`, `no`, `few`, and `most` match their declared formal denotations. For `few`, a fixed absolute count threshold yields downward monotonicity in both restrictor and nuclear-scope arguments.
- **T:** Run `python -m experiments.natlog_h1.quantifier_monotonicity_audit`. Enumerate every subset of a four-element universe, every ordered subset pair for the tested argument, and every value of the other argument. Check both upward and downward implication for each argument of nine lexical operator spellings.
- **D:** PASS only if each observed two-argument signature matches the adapter and project formalization. This passes for 9/9 entries. A separate proportional-threshold `few` formalization is a sensitivity analysis, not the frozen adapter definition; it gives a nonmonotone restrictor and downward scope.
- **C:** `few` is context-sensitive in ordinary English. A proportional notion is a plausible alternative model, and finite truth tables cannot select which denotation reflects NatLog's implementation. Parser attachment, syntax, lexical ambiguity and scope are outside this check.
- **U:** Primary NatLog (MacCartney & Manning 2007, DOI `10.3115/1654536.1654575`) p.194 explicitly calls `no`, `few`, and `at most n` downward-monotone and gives `few athletes ⊨ few sprinters`, supporting a downward direction for the restrictor example. The paper does not specify a complete executable binary denotation for context-sensitive English `few`; fixed-count `few` and its two-argument signature are therefore an explicit project formalization. No parser, model weight, FraCaS/WHiC row or external model output was accessed.

## Result

All nine adapter entries matched the exhaustive fixed-count/formal signatures on the four-element domain. For fixed-count `few`, the rule is `DOWN` in both arguments. Under the alternative definition “the restrictor is empty or fewer than half its members satisfy the scope,” exhaustive enumeration yields `NONMONOTONE` in the restrictor and `DOWN` in the scope. The first argument therefore depends on the chosen `few` denotation; this audit confirms the project rule's internal mechanics but does not prove that fixed-count is the historical NatLog implementation. The primary paper's `few athletes ⊨ few sprinters` example is evidence for restrictor-down behavior in that example, not proof of all natural-language uses.

The audit checks all 16 subsets of a four-element universe. For each direction/argument it considers all 81 subset-inclusion pairs crossed with 16 settings of the other argument (1,296 comparisons). It also encodes the source example as athletes `{0,1,2}` and sprinters `{0}` and checks all 16 possible predicate extensions: fixed-count `few` preserves the entailment for all 16, while the relative-fraction model gives counterexamples for predicates `{0}` and `{0,3}`. This validates the finite models against that stated example only; it does not establish the unique correct denotation. The JSON preserves violation counts and concrete counterexamples.

Two additional primary-source checks are encoded in the same audit. For `every fish swims ⊨ every shark swims`, the finite model makes `swims` exactly the fish set, so both source sentences are true; separately, because fish is a superset of sharks, the generalized-quantifier entailment holds for all 16 predicate extensions. For `every shark swims entails every shark moves`, the chosen `swims` extension is contained in `moves`, and both generalized-quantifier truth values are true. For the paper's `most boats # most vehicles`, boats are a subset of vehicles; the audit finds predicates `{0,1}` and `{0,2,3}` witnessing failure of entailment in opposite directions. These finite examples agree with the source's stated monotonicity examples; they do not reproduce the historical parser/operator implementation.

## Reproduction and environment

Python 3.12.14, Linux x86_64, 5 visible/affinity CPUs. `environment.json` records one data-free process wall time; isolated RSS was not measured. Re-run the command above and compare `audit.json`. No packages were installed. Verify artifact hashes from repository root with `sha256sum -c results/natlog_quantifier_monotonicity_20261210_attempt001/SHA256SUMS`.

This is a mathematical mechanics audit, not an empirical result. The dependency adapter fixture audit separately includes one `few` restrictor and one `few` scope case; those only validate application of the chosen signature.

