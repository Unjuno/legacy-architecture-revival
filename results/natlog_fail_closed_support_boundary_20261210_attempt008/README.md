# NatLog fine-tag scope bridge — attempt 008

Date: 2026-12-10. Status: **PASS_DATA_FREE_SCOPE_BRIDGE_MECHANICS; NO H1/H2/H3**.

## H / T / D / C / U

- **H:** Forwarding spaCy fine-grained tags enables the existing `JJS` superlative branch to identify a nonmonotone target; ordinary `the` remains safely unsupported.
- **T:** Added an optional `tag` field to `DepToken`, passed `token.tag_` through the parser adapter, and used the tag for superlative checks. Ran eight route cases (two supported controls and six boundary cases) through spaCy 3.8.0 / `en_core_web_sm` 3.8.0 and independently replayed them. Re-ran the existing 11-case parser interface compatibility fixture.
- **D:** PASS. The independent eight-case verifier reports zero errors. U1/D1 remain `@`/YES and `A`/NO. N1 now records `ADJ/JJS`, yields `NONMONOTONE`, exits as `UNSUPPORTED_POLARITY`, and has no answer. D2 with ordinary `the` also returns unsupported and no answer. The existing parser interface fixture passes 11/11.
- **C:** Cases are authored synthetic strings. This validates interface reachability and a narrow operator branch, not linguistic correctness, general scope handling, or data coverage.
- **U:** No corpus, real lexical lookup, learned model, accuracy/coverage estimate, H1/H2/H3 or historical-cause evidence. Timings are one startup-inclusive process on one CPU and are not an efficiency comparison.

## Measurements and environment

AMD EPYC 9V74 (5 exposed CPUs; frequency not pinned), Linux x86_64, Python 3.12.14, spaCy 3.8.0, `en_core_web_sm` 3.8.0. Source revision before this run: `7771c5562b0f73ccd70d19bfdbacff9b6c0c1cbe`. Model startup plus eight route cases: 0.5317 s wall, peak process RSS 137,936 KiB. These are descriptive harness measurements only. The separate parser interface replay is `parser_interface_regression.json` (`PASS_SYNTHETIC_INTERFACE_ONLY`, 11/11).

The raw parser trees, fine tags, per-stage route records, independent verifier output, and interface regression output are archived here. Attempts001–007 remain preserved, including earlier launch, schema, expectation and fixture failures.

## Reproduction

From repository root:

```sh
/tmp/legacy-natlog-spacy38/bin/python -m experiments.natlog_h1.run_fail_closed_support_boundary_probe > results/natlog_fail_closed_support_boundary_20261210_attempt008/run.json
/tmp/legacy-natlog-spacy38/bin/python -m experiments.natlog_h1.verify_fail_closed_support_boundary_probe results/natlog_fail_closed_support_boundary_20261210_attempt008/run.json > results/natlog_fail_closed_support_boundary_20261210_attempt008/replay.json
/tmp/legacy-natlog-spacy38/bin/python -m experiments.natlog_h1.audit_pinned_parser_synthetic_attempt003 > results/natlog_fail_closed_support_boundary_20261210_attempt008/parser_interface_regression.json
(cd results/natlog_fail_closed_support_boundary_20261210_attempt008 && sha256sum -c SHA256SUMS)
```

Next gate is the separately reviewed sentence-suite support denominator and answer policy. Do not open WHiC test/FraCaS under the parked candidate. Overall objective remains **ACTIVE / NOT COMPLETE**.
