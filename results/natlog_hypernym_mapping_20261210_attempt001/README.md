# WHiC-to-NatLog lexical mapping audit — attempt001

**Status: `PASS_DATA_FREE_HYPERNYM_POLARITY_MAPPING`; H1 protocol `DRAFT_ONLY`; no dataset/model payload accessed.** This audit checks a semantic interface on finite synthetic predicate extensions. It does not fit WHiC, parse FraCaS, measure accuracy, or establish transfer.

## Hypothesis, test, decision, alternatives, uncertainty

- **H:** A directed lexical entailment from a premise word sense to a hypothesis word sense maps to NatLog forward (`@`) under upward polarity and reverse (`A`) under downward polarity; reversing the lexical direction reverses these labels. Equivalent word senses map to `=` independent of polarity.
- **T:** Enumerate every ordered pair of nonempty proper predicate extensions over a three-element universe (36 pairs), at both upward and downward polarity (72 cases). Compute the expected sentence relation through inclusion-preserving identity and inclusion-reversing complement interpretations, then compare with the candidate adapter.
- **D:** PASS only if all 72 cases agree and the explicit direction, equality, fallback, and unsupported-polarity sentinels match. This is a mechanics-only decision.
- **C:** In real data, classifier errors, target-word alignment, polysemy, parser errors, entailment direction convention, and domain shift may invalidate the mapping. WHiC contexts are independent WordNet example sentences, not premise/hypothesis sentence pairs.
- **U:** The positive WHiC label means `w_l ⇒ w_r` for context-specific word meanings (Vyas & Carpuat 2017 §2.1); it is a lexical relation, not sentence entailment. This audit assumes a positive prediction correctly signals extension inclusion. No trained classifier, WHiC row, FraCaS row, parser, or model weight was accessed.

## Mapping

For premise-target extension `P` and hypothesis-target extension `H`:

| Lexical relation | Upward site | Downward site |
|---|---:|---:|
| `P ⊂ H` (premise word entails hypothesis word) | `@` | `A` |
| `H ⊂ P` | `A` | `@` |
| `P = H` | `=` | `=` |
| no directed hypernym relation predicted | shared static fallback | shared static fallback |
| nonmonotone site | unsupported / reject or separately specified static route | unsupported / reject or separately specified static route |

This mapping does not translate WHiC's negative class to `#` or `|`: negative only means that the WHiC positive lexical relation was not found. A static fallback is needed to preserve other lexical relations. The candidate remains eligible only for content-word substitutions at sites whose polarity is known and monotone.

## Source grounding

MacCartney & Manning (2007), “Natural Logic for Textual Inference,” DOI `10.3115/1654536.1654575`, Table 1 p.195 and §3 pp.195–197, specify the five labels and features, including effective monotonicity. The authors give the concrete heuristic “substitution of a hypernym in a downward-monotone context yields A.” The source PDF SHA-256 recorded during this audit is `fa67e43b7559d5a98eace4ae2bed4f2264fda934eee73abfa30923c493783af3`.

Vyas & Carpuat (2017), “Detecting Asymmetric Semantic Relations in Context,” DOI `10.18653/v1/s17-1004`, §2.1 p.33 defines a four-tuple `(w_l,w_r,c_l,c_r)` positive when `w_l ⇒ w_r` given the context-specific word meanings. §2.3 pp.34–35 describes automatically generated positives from a WordNet hyponym and its hypernym and separate WordNet example contexts; negative examples are cross-paired positives and direction-flipped pairs. The paper emphasizes these are lexical relation judgments, distinct from sentence-pair textual entailment. The PDF SHA-256 is recorded in the source audit (no data payload was accessed).

## Reproduction and measurements

- Run: `python -m experiments.natlog_h1.hypernym_mapping`
- Fixture cases: 72; status `PASS_DATA_FREE_HYPERNYM_POLARITY_MAPPING`.
- Complete subprocess runtime: 0.017712 s on this run; wrapper peak RSS 9,600 KiB (does not capture an isolated child-process peak); 5 CPUs available in affinity.
- Raw output: [mapping.json](mapping.json); [environment](environment.json); checksums in [SHA256SUMS](SHA256SUMS).
- The corpus and model gates remain closed. No benchmark score or speed claim is produced.

## Next gate

Audit a data-free token-edit/alignment interface that correctly associates `(w_l,c_l)` with the premise edit and `(w_r,c_r)` with the hypothesis edit, recognizes only supported upward/downward contexts, and routes all other cases identically in A/B/C. Then estimate full-path CPU cost and eligible-case coverage without reading target-suite payload. Before fitting, WHiC data pair/split leakage and exact artifact hashes must be checked in a committed amendment.
