# WordNet provider through shared Natural Logic executor — attempt 001

Date: 2026-12-10. Status: **PASS_LOW_LEVEL_WORDNET_SHARED_EXECUTOR_MECHANICS_ONLY; NO H1/H2/H3**.

## H / T / D / C / U

- **H:** The common route can call the real local WordNet noun provider and preserve direction; unsupported scope exits before any lexical-provider call.
- **T:** After code revision `13b94d6` forwarded spaCy fine-grained tags in the shared executor, run the five predeclared authored cases against the actual `WordNetNounProvider`. Verify outputs/call counts independently, then rerun the A/B/C stub route suite.
- **D:** PASS. Independent replay reports five cases, zero errors. W1: LEFT_ENTAILS_RIGHT + UP→`@`/YES. W2: LEFT_ENTAILS_RIGHT + DOWN→`A`/NO. W3: RIGHT_ENTAILS_LEFT + UP→`A`/NO. Synthetic B `FALLBACK_REQUIRED` reaches the same WordNet A provider and answers W1. The JJS and ordinary-`the` cases return `UNSUPPORTED_SCOPE` with zero provider calls and no answer. The old stub-based shared-engine suite and both direction contracts remain passing.
- **C:** The observed dog/animal direction already appeared in the earlier WordNet resource screen; this is plumbing validation, not independent semantic validation. All sentence cases are authored. The directional B in the fallback branch is a stub, not a learned model.
- **U:** No real learned B/C artifacts, no natural benchmark data, no coverage/accuracy estimate, H1/H2/H3, or comparative speed result. WordNet is an all-noun-senses provider and is not contextual WSD.

## Costs and conditions

Host: AMD EPYC 9V74 with five exposed CPUs; Linux x86_64; Python 3.12.14; spaCy and `en_core_web_sm` 3.8.0. Parser load: 0.551 s; WordNet index/edge initialization: 0.409 s; process wall: 0.994 s; process peak RSS: 174,464 KiB. The five authored route times are 5.1–9.3 ms. These one-run values use the low-level `WordNetNounProvider` directly; they **do not** include the production `ParsedNounOnlyStaticProvider` wrapper's target resolution/POS gate and context reparsing. They are not end-to-end static A route costs. No encoder ran and no comparator was timed. Amendment001 therefore preregistered attempt002 to exercise the wrapper; do not substitute attempt001 times for the wrapped provider path.

WordNet 3.0 source archive hash and local `index.noun`/`data.noun` sizes and hashes are in `resource_manifest.json`. The independent strict pointer audit passes and reports zero lexical `@/@i` links in these noun files. Full Princeton notice is preserved in `results/natlog_wordnet_lookup_resource_preflight_20261210_attempt002/LICENSE_NOTICE.txt`; the database itself remains outside Git.

## Reproduction

From repository root:

```sh
/tmp/legacy-natlog-spacy38/bin/python -m experiments.natlog_h1.run_wordnet_shared_executor_smoke > results/natlog_wordnet_shared_executor_20261210_attempt001/run.json
/tmp/legacy-natlog-spacy38/bin/python -m experiments.natlog_h1.verify_wordnet_shared_executor_smoke results/natlog_wordnet_shared_executor_20261210_attempt001/run.json > results/natlog_wordnet_shared_executor_20261210_attempt001/replay.json
/tmp/legacy-natlog-spacy38/bin/python -m experiments.natlog_h1.run_provider_interface_mechanics > results/natlog_wordnet_shared_executor_20261210_attempt001/stub_regression.json
(cd results/natlog_wordnet_shared_executor_20261210_attempt001 && sha256sum -c SHA256SUMS)
```

The strict pointer audit is separately archived at [attempt001](../natlog_wordnet_pointer_semantics_20261210_attempt001/README.md). B/C trained artifacts are absent from the repository; the parked WHiC dev candidate was not reconstructed or retuned. FraCaS remains `NOT_READY_FOR_PAYLOAD`. Overall objective remains **ACTIVE / NOT COMPLETE**.
