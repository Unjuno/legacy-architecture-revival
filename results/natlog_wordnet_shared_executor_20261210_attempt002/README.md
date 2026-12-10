# Parsed WordNet A provider through shared Natural Logic executor — attempt 002

Date: 2026-12-10. Status: **PASS_WORDNET_SHARED_EXECUTOR_MECHANICS_ONLY; NO H1/H2/H3**. This follows preregistered Amendment001, which requires the actual noun-only POS/reparse wrapper. Attempt001 remains preserved as a lower-level direct-provider smoke.

## H / T / D / C / U

- **H:** The common route can call the actual licensed WordNet noun provider through `ParsedNounOnlyStaticProvider`, preserve directional evidence, and return the expected result on the frozen authored route cases. Unsupported scope exits before lexical calls.
- **T:** Run five authored cases through the shared `execute_pair`: three direction/polarity pairs with the actual `WordNetNounProvider` inside the `ParsedNounOnlyStaticProvider`; W1 also routes a deterministic synthetic B `FALLBACK_REQUIRED` response through that same A wrapper. Run a superlative and ordinary-`the` unsupported control with call counters. Independently adjudicate result fields, then rerun the existing A/B/C stub regression.
- **D:** PASS. Independent replay reports five cases, zero errors. W1: LEFT_ENTAILS_RIGHT + UP→`@`/YES. W2: LEFT_ENTAILS_RIGHT + DOWN→`A`/NO. W3: RIGHT_ENTAILS_LEFT + UP→`A`/NO. W1 fallback uses A once and returns the same result. S1 has JJS/NONMONOTONE and S2 has unsupported determiner scope; both stop before primary/fallback provider calls, with no relation or answer. Existing six-case shared-engine regression and two direction contracts pass.
- **C:** The dog/animal relation had already been observed in the earlier WordNet resource preflight; these cases validate wiring, not new lexical semantics. Every sentence is authored and B is a deterministic stub, not a fitted model.
- **U:** No real B/C model, benchmark row, accuracy/coverage estimate, H1/H2/H3, comparative speed, energy, or historical-cause claim. WordNet is noun-only/all-senses, not contextual WSD.

## Cost and environment

AMD EPYC 9V74 (5 exposed CPUs), Linux x86_64, Python 3.12.14, spaCy and `en_core_web_sm` 3.8.0. Inside `run()`, parser load was 0.4473 s, WordNet index/edge initialization 0.4028 s, startup-plus-five-case wall was 0.8995 s, and peak RSS 174,516 KiB. Per-case route times were W1 15.37 ms, W2 11.04 ms, W3 9.99 ms, S1 6.18 ms, S2 4.86 ms. These are one-process descriptive measurements, exclude Python interpreter/import startup before `run()`, and have no repeated interval or comparator. They include parsing by the shared executor and additional context parsing/POS resolution by `ParsedNounOnlyStaticProvider`. They include no encoder because no learned B/C ran.

`resource_manifest.json` binds source hashes and the local WordNet 3.0 index/data sizes and hashes. The database remains outside Git; Princeton's full notice is in [the prior resource archive](../natlog_wordnet_lookup_resource_preflight_20261210_attempt002/LICENSE_NOTICE.txt). The strict pointer audit passed and found zero lexical `@/@i` noun pointers in this exact data release.

## Stub regression

The archived `stub_regression.json` reruns the existing six-case shared-engine suite and two direction contracts: `PASS_SHARED_ENGINE_MECHANICS_ONLY` (8/8 checks). It uses deterministic B/C stubs and makes zero WordNet queries.

## Reproduction

From repository root:

```sh
/tmp/legacy-natlog-spacy38/bin/python -m experiments.natlog_h1.run_wordnet_shared_executor_smoke > results/natlog_wordnet_shared_executor_20261210_attempt002/run.json
/tmp/legacy-natlog-spacy38/bin/python -m experiments.natlog_h1.verify_wordnet_shared_executor_smoke results/natlog_wordnet_shared_executor_20261210_attempt002/run.json > results/natlog_wordnet_shared_executor_20261210_attempt002/replay.json
/tmp/legacy-natlog-spacy38/bin/python -m experiments.natlog_h1.run_provider_interface_mechanics > results/natlog_wordnet_shared_executor_20261210_attempt002/stub_regression.json
(cd results/natlog_wordnet_shared_executor_20261210_attempt002 && sha256sum -c SHA256SUMS)
```

Attempts001/002 are lower-level/full-wrapper wiring checks only. The exploratory WHiC model artifacts are absent from Git and were not regenerated or tuned; its test and FraCaS remain closed. See [integration readiness audit](../../research/NATLOG_PROVIDER_INTEGRATION_READINESS_20261210.md) and [pre-access FraCaS gate](../../research/FRACAS_PREACCESS_SCOPE_AND_ANSWER_POLICY_20261210.md). Overall objective remains **ACTIVE / NOT COMPLETE**.
