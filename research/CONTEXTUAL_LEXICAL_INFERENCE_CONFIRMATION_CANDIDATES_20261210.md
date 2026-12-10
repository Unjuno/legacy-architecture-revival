# Candidate screen: independently annotated contextual lexical inference

Date: 2026-12-10. Status: **SOURCE SCREEN ONLY; NO CANDIDATE DATA PAYLOAD ACCESSED.**

## WHiC label meaning and the current metric boundary

Vyas & Carpuat (2017), DOI [10.18653/v1/S17-1004](https://doi.org/10.18653/v1/S17-1004), §2.1 defines the task label as left contextual word meaning entails right contextual word meaning. Section 2.3 generates positives from WordNet hypernym-synset links and usage examples, then produces negatives by (1) permuting examples/contexts and (2) flipping each positive's order and paired contexts. They report 5,239 positives, 12,303 permutation negatives and 5,239 flipped negatives. The author repository exposes only binary TSV labels and no negative-origin column; the original generation code was not found in the pinned repository.

An aggregate-only exact-counterpart check on filtered train/dev found all 3,517 train positives and all 273 dev positives had an exact swapped positive counterpart among the binary negatives, consistent with the flip rule. Among 1,358 noun-gated dev negatives, 273 matched this proxy and 1,085 did not. This supports a known construction pattern but does not validate every remaining negative; the latter group can include context permutations, absent flips, and cases where the intended synset relation may accidentally hold under another reading. The paper's automatic labels use a selected WordNet synset/context example. The project's WordNet A route instead collapses all noun senses to a single category and therefore is not a gold-equivalent oracle for those labels.

The first A/B/C run is exploratory only. Its runner/preregistration were not commit/hash-frozen before execution, and A vs B/C changes the execution mechanism. The frozen code replay is exact, but only shows local reproducibility. Thus the WHiC experiment is **not an H1 test**. The project's separate WiC H1 result is `FAIL`; this new WHiC screening did not change it.

## Candidate comparison

| Candidate | Direct task fit | Annotation provenance | Data/split status | Rights/access disposition |
|---|---|---|---|---|
| Context-PPDB / Shwartz–Dagan (2016), also called S&D-binary in Cocos & Callison-Burch (2019) | Strongest contextual match: two target-in-context sentences and fine-grained lexical relation; a binary variant maps forward entailment and flipped reverse entailment to positive | Five MTurk workers per item; majority vote, ties randomized; ≥3 agreement for 91%; Fleiss κ=0.51. Underlying phrase-pair candidates are PPDB-fine-human; contexts were extracted from Wikinews | 3,750 instances; paper reports train/dev/test 2,630/190/930 in the binary S&D version, with term-pair-disjoint sets. Very small dev/test and only 375 base term pairs; one pair generates ten context pairs | Original paper links an old Bar-Ilan URL which currently times out/does not resolve in available web fetch. Kaggle mirror surfaced but access was rate-limited; no explicit dataset license or authoritative file hash found. **Do not access rows until author/institutional terms and exact release are verified.** |
| HyperLex (Vulić et al., 2017), DOI [10.1162/COLI_a_00301](https://doi.org/10.1162/COLI_a_00301) | Human graded directional “to what degree is X a type of Y?” relation, but no context sentences; useful lexical-only auxiliary, not a contextual NatLog/FAUSTUS confirmation | ≥10 accepted human ratings for each of 2,616 noun/verb pairs, crowdsourced; score represents graded type-of judgment | Random and lexical splits; lexical split has zero lexical overlap and 269 test pairs, but dev is only 85. WordNet-relation categories and world knowledge contribute to difficulty | Author repository provides release link; paper/repository source declares CC BY-NC-ND 4.0. No payload accessed. Noncommercial/NoDerivatives terms require careful handling of transformed feature/model artifacts and publication. Auxiliary candidate only; preserve source notice and do not redistribute derived data. |
| FraCaS 346-item suite | Expert-designed sentence-level inference across nine semantic phenomena, not specifically contextual lexical relation; useful for broad system challenge if scope is frozen | Consortium-authored examples with YES/NO/UNKNOWN plus some conditional/other answers and a handful of illustrative examples; no conventional train/dev/test | Fixed public challenge set, not an independent random confirmation corpus; contamination/publication history substantial | MultiFraCaS extraction carries visible CC BY 4.0; Bill MacCartney's XML endpoint is described as public domain by the converter but provenance/authority concerns remain. Existing project audit keeps suite payload gated pending a rights/protocol choice. |

### Primary references

- Vyas, Yogarshi & Marine Carpuat (2017), “Detecting Asymmetric Semantic Relations in Context: A Case-Study on Hypernymy Detection,” *SEM 2017, pp. 33–43, DOI 10.18653/v1/S17-1004. Sections 2.1, 2.3 and 5.
- Shwartz, Vered & Ido Dagan (2016), “Adding Context to Semantic Data-Driven Paraphrasing,” *SEM 2016, pp. 108–113, DOI 10.18653/v1/S16-2013. Sections 3.1–3.3.
- Cocos, Anne & Chris Callison-Burch (2019), “Paraphrase-Sense-Tagged Sentences,” *TACL* 7, pp. 714–728, DOI 10.1162/tacl_a_00295. Section 5.4 documents the S&D-binary construction and split counts.
- Vulić et al. (2017), “HyperLex: A Large-Scale Evaluation of Graded Lexical Entailment,” *Computational Linguistics* 43(4), DOI 10.1162/COLI_a_00301.

## Research decision and next step

Context-PPDB/S&D is the best construct match for a future human-labeled contextual lexical relation screen, but remains **PARKED_PENDING_AUTHORITATIVE_RELEASE_AND_LICENSE**. HyperLex is not a substitute for contextual inference; it may support a distinct lexical-only auxiliary study. FraCaS remains a broader sentence inference candidate with a stronger but bounded CC-BY route. Do not convert this source survey into an H1/H2/H3 result.

Before a confirmatory run, choose and preregister an actual classical executor (e.g., fixed natural-logic relation composition or fixed HDC readout), and vary only its registered representation for H1. Make H2 separately include all online feature-extraction cost. For H3, compare to a trained lightweight neural route on the identical inputs. If Context-PPDB remains inaccessible under verifiable terms, advance only through the already audited FraCaS route or another rights-cleared independent human-annotated task; do not use a Kaggle mirror as a substitute source.

Overall objective ACTIVE / NOT COMPLETE.
