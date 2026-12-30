# Natural Logic provider integration readiness audit (2026-12-10)

Status: **STATIC A/B/C CONTRACT REVIEW + PARSED A/WORDNET SHARED-EXECUTOR SMOKE PASS; REAL B/C ARTIFACTS UNAVAILABLE; NO H1/H2/H3**. No WHiC test or FraCaS item content was accessed.

## H / T / D / C / U

- **H:** A real licensed lexical provider can be called by the common parser→scope→alignment→lexical evidence→composition→answer executor while preserving directional relations and conservative abstention. A future learned B/C provider may share this interface, but must include complete runtime feature costs and immutable fitted artifacts.
- **T:** Audit `Evidence`, `Query`, `execute_pair`, WordNet A, and WHiC B/C adapter code; replay the preregistered strict WordNet pointer audit; route five authored sentence cases through `execute_pair` using the actual local WordNet noun provider for supported cases and the actual WordNet provider as B's fallback; independently verify relation, answer, scope short-circuit and provider-call counts; rerun the stub-based shared-engine regression.
- **D:** PASS only for the narrow static A wiring if W1/W2/W3 reproduce the expected relation and answer, B-fallback routes through A, unsupported superlative/unknown-determiner cases make no lexical provider call, strict WordNet pointer audit passes, and the old A/B/C stub regression remains passing. This does not pass any learned-provider/H1 or efficiency criterion.
- **C:** The dog/animal lexical direction was already seen in the prior WordNet resource profile and therefore this smoke validates wiring, not independent semantic adequacy. Stub B/C results do not represent fitted classifiers. WordNet all-senses behavior can still overstate context-free entailment.
- **U:** No real B/C weights were loaded; no complete model accuracy, representative query throughput, unique-lemma lookup cost, coverage, H1/H2/H3, energy or historical cause. The WHiC model-fit artifacts are not tracked in the current repository and this audit does not refit them or reopen the parked development candidate.

## Findings

### Common contract

`provider_interface_mechanics.execute_pair` consumes a `primary_provider(Query)->Evidence` and optional fallback provider, preserving `LEFT_ENTAILS_RIGHT`, `RIGHT_ENTAILS_LEFT`, `EQUIVALENT`, `FALLBACK_REQUIRED`, `AMBIGUOUS`, `OOV`, and `NO_RELATION` as distinct types. It calls the static fallback only for `FALLBACK_REQUIRED`; ambiguity/OOV/no relation abstain. It applies polarity only after lexical direction, then composes and decodes the project five-label table. Unsupported scope and alignment return before provider invocation.

The real `WordNetNounProvider` loads WordNet 3.0 noun senses and `@/@i` graph relations. Its all-senses categories collapse only if all observed categories agree; opposing or equivalence-plus-direction evidence becomes AMBIGUOUS, and no direct path becomes NO_RELATION. `ParsedNounOnlyStaticProvider` requires both target tokens to parse as NOUN and otherwise returns NO_RELATION, which the shared executor treats as unsupported. Princeton's license permits use and modification subject to retaining its full notice/disclaimer; the notice is preserved in the pre-existing resource archive and under `/tmp/legacy-wn30/`.

The trained `DirectionalHead` maps two binary direction checks to a single directional evidence only when exactly one direction is positive. Two positives are ambiguous; two negatives request static fallback. This follows the fail-closed binary label boundary. However, current fitted B/C model and vectorizer artifacts are absent from the repository, so the class can be statically reviewed and stub-tested but cannot be reloaded as an immutable learned provider here.

### Code correction and WordNet audit

Before this cycle the shared executor's `_convert_doc` did not pass spaCy `token.tag_`, even though the scope adapter uses `JJS` to detect superlative adjectives. Commit `13b94d6` now forwards the fine tag. The independent strict WordNet noun pointer audit passes all structural checks and nine frozen lexical/OOV checks; it found zero lexical source-target `@/@i` pointers in this particular WordNet 3.0 noun release. Thus the static provider's present `@/@i` traversal does not accidentally add lexical hypernym edges for this audited version. Do not generalize to another WordNet version or POS.

### Executed authored shared-route smoke

The actual local WordNet A provider, wrapped in `ParsedNounOnlyStaticProvider`, passed through the common executor on three previously seen/authored direction cases in attempt002. The wrapper reparses both contexts and enforces NOUN targets; attempt001 used the lower-level provider directly and is retained as a wiring diagnostic only. This is not an independent semantic benchmark:

| Case | Provider evidence | Polarity | Relation / answer | Provider calls |
|---|---|---|---|---:|
| W1 `Some dog` → `Some animal` | LEFT_ENTAILS_RIGHT | UP | `@` / YES | 1; plus one B-stub fallback request |
| W2 `Every dog` → `Every animal` | LEFT_ENTAILS_RIGHT | DOWN | `A` / NO | 1 |
| W3 `Some animal` → `Some dog` | RIGHT_ENTAILS_LEFT | UP | `A` / NO | 1 |
| S1 `Tallest dogs` → `Tallest animals` | none | NONMONOTONE | `UNSUPPORTED_SCOPE`, no answer | 0 |
| S2 `The dog` → `The animal` | none | UNSUPPORTED | `UNSUPPORTED_SCOPE`, no answer | 0 |

The B fallback test uses a synthetic provider that returns `FALLBACK_REQUIRED`; WordNet then answers W1. This verifies control flow only. The existing six-case shared-engine stub suite plus two direction-contract checks still passes.

## Cost and rights boundary

Attempt002 used one CPU process on AMD EPYC 9V74 (5 exposed CPUs), Linux x86_64, Python 3.12.14, spaCy/model 3.8.0. It reported parser initialization 0.447 s, WordNet initialization 0.403 s, smoke-run wall time 0.900 s, peak RSS 174,516 KiB, and per-case end-to-end route times 4.86–15.37 ms. These are single-run descriptions, not a benchmark. They include common-route parsing and the wrapper's reparsing/POS check. Interpreter startup/import before `run()` is excluded. They do **not** include MiniLM, no real B/C was run, and there is no comparator, batch/throughput study, repeated interval or energy reading. Do not report a speedup.

The exact WHiC source repository is declared CC BY-SA 4.0 in the metadata audit, but that does not make the current exploratory fit a confirmatory representation. Its learned artifact files are not in Git; cached features/extraction and fitting must be costed if a fresh and authorized study is designed. FraCaS remains `NOT_READY_FOR_PAYLOAD`; no rights or item access gate is changed here.

## Re-entry criteria

The current A provider is mechanically connectable through the shared executor. The replay and hash-bound source/resource manifests for pointer audit and both smoke attempts are stored in [`attempt001`](../results/natlog_wordnet_shared_executor_20261210_attempt001/README.md), [`attempt002`](../results/natlog_wordnet_shared_executor_20261210_attempt002/README.md), and the [pointer audit](../results/natlog_wordnet_pointer_semantics_20261210_attempt001/README.md). Before a learned lexical provider can be evaluated, require a fresh eligible H1 protocol, exact train/dev provenance and license handling, frozen/persisted vectorizer/head/tokenizer/encoder hashes, independent artifact replay, and full-path cost including the repeated target parsing and any encoder inference. Do not reconstruct or retune the parked WHiC candidate on its already opened development labels. H2 and H3 remain separate registrations.

Overall research remains **ACTIVE / NOT COMPLETE**.
