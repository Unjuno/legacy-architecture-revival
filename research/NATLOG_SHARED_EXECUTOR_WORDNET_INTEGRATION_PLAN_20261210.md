# Shared executor / WordNet integration smoke plan (2026-12-10)

Status before execution: **DATA-FREE SYNTHETIC SENTENCE MECHANICS; LOCAL WORDNET 3.0 RESOURCE ONLY; NO WHiC/FraCaS ITEMS**. This follows the pre-access FraCaS gate and the already executed independent WordNet pointer audit.

## H / T / D / C / U

- **H:** After forwarding spaCy's fine-grained tag through the shared provider executor, the existing noun-only WordNet A provider can be called by that executor and return the expected mechanical direction on the pre-existing `dog/animal` lexical pair; unsupported scope must stop before any A/B/C provider call.
- **T:** Add `token.tag_` to the shared executor's `DepToken` conversion. Run the current shared-engine stub regression and a separate integration smoke that routes authored U1/D1/reverse-UP sentence pairs through `execute_pair` with a real `WordNetNounProvider` on the existing local WordNet 3.0 database. Also run a `JJS` superlative and unsupported `the` case with counting providers to ensure no lexical query occurs.
- **D:** PASS mechanics only if (1) shared A/B/C stub suite remains passing, (2) real WordNet provider returns the previously observed direction on dog→animal and animal→dog, with shared execution producing `@`/YES, `A`/NO, and reverse `A`/NO, (3) N1 exposes JJS/nonmonotone and returns `UNSUPPORTED_SCOPE` before provider calls, and (4) ordinary `the` remains unsupported before provider calls. Any discrepancy is preserved as FAIL. No score/coverage/speed threshold.
- **C:** The dog/animal direction was already observed post hoc in WordNet attempt002, so this is integration plumbing, not independent lexical validation. Authored sentence pairs and finite result outputs do not establish corpus competence. Provider startup/reparse work is included only descriptively; no baseline comparison is made.
- **U:** No trained B/C artifact is available in the repository, and the current WHiC candidate is parked. This smoke cannot demonstrate a real learned contextual provider, H1/H2/H3, benchmark accuracy, coverage, comparative cost, or historical cause. WordNet A is noun-only/all-senses and can be ambiguous or OOV.

## Frozen input pairs and expected outputs

| ID | Premise → hypothesis | Targets | Expected route result |
|---|---|---|---|
| W1 | Some dog barks. → Some animal barks. | dog→animal | `LEFT_ENTAILS_RIGHT`, UP, `@`, YES |
| W2 | Every dog barks. → Every animal barks. | dog→animal | `LEFT_ENTAILS_RIGHT`, DOWN, `A`, NO |
| W3 | Some animal barks. → Some dog barks. | animal→dog | `RIGHT_ENTAILS_LEFT`, UP, `A`, NO |
| S1 | Tallest dogs bark. → Tallest animals bark. | dogs→animals | `UNSUPPORTED_SCOPE`, NONMONOTONE, zero provider calls |
| S2 | The dog barks. → The animal barks. | dog→animal | `UNSUPPORTED_SCOPE`, zero provider calls |

For B-stub fallback, use a deterministic provider returning `FALLBACK_REQUIRED` on W1, then the same WordNet A provider; this checks only the registered routing branch. Do not infer that the unavailable or unpersisted learned B/C model is validated.

## Source, licensing and cost boundary

Use only the already downloaded, hash-verified Princeton WordNet 3.0 noun files at `/tmp/legacy-wn30/dict`; preserve the notice outside the repository. The independent strict pointer audit passed byte offsets, index/synset membership, target POS, semantic source/target fields, target resolution, acyclicity and nine frozen semantic/OOV probes. It found zero lexical `@/@i` hypernym pointers in this noun database, so the provider's current inclusion of `@/@i` without filtering source-target does not change this specific data version's graph. Do not generalize this assurance to another WordNet version or POS.

Record model-load, provider initialization, per-route time and process RSS as descriptive only. WordNet lookup uses all noun senses and cached ancestors; report this semantic policy and do not call warm timings unique-lemma throughput. The Sentence route and static fallback each invoke spaCy on contexts in addition to `execute_pair` parsing; if measured, make this repeated parser work visible rather than excluding it.

## Gate after the smoke

A PASS may establish only that one actual static WordNet provider is callable through the shared Natural Logic executor and that tag-aware unsupported cases short-circuit. Before any H1/benchmark item access, a new eligible contextual provider must have immutable fitted artifacts, a clean non-leaking train-only provenance, output calibration/abstention policy, and a preregistered quality/resource budget. The current exploratory WHiC B/C artifacts are not present in the repository and may not be reconstructed by tuning the opened dev split. FraCaS remains `NOT_READY_FOR_PAYLOAD`. Overall objective remains **ACTIVE / NOT COMPLETE**.
