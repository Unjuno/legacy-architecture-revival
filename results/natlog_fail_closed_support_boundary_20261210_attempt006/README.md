# NatLog support-boundary probe — attempt 006

Date: 2026-12-10. Status: **PASS_FAIL_CLOSED_MECHANICS_ONLY; NO BENCHMARK DATA; NO H1/H2/H3**.

## H / T / D / C / U

- **H:** The current route gives the expected results on its two supported synthetic controls and returns no answer for the authored unsupported-boundary cases.
- **T:** Ran U1/D1 plus insertion I1, deletion X1, two-substitution M1, superlative N1, and disjoint-extension lexical fallback L1 through the pinned spaCy route; independently verified statuses, edit counts, relation outputs and absence of answers on unsupported cases.
- **D:** PASS under Amendments001–004. The independent verifier reports seven cases, zero errors. U1 returns `@`/YES; D1 returns `A`/NO; I1 and X1 return `UNSUPPORTED_ALIGNMENT_SHAPE`; M1 and N1 return `UNSUPPORTED_POLARITY`; L1 returns `UNSUPPORTED_LEXICAL_RELATION`. All five unsupported rows have no answer.
- **C:** These are authored mechanics cases with synthetic lexical extensions. The M1 parser output has an unsupported dependency structure; two SUB edits are visible but the route rejects before alignment adjudication. N1's parse assigns `the` an unregistered determiner state; it is rejected safely, but the result does not prove that the superlative was recognized as nonmonotone. The high-level POS adapter passes `token.pos_` rather than fine-grained tags; its `JJS` branch therefore merits a separate reachability audit.
- **U:** This is not a coverage or accuracy estimate. No real WordNet queries, WHiC test, FraCaS, H1/H2/H3, speed comparison, or historical-cause evidence. Startup-inclusive wall/RSS are descriptive one-run values only.

## Environment and cost

Command: `/tmp/legacy-natlog-spacy38/bin/python -m experiments.natlog_h1.run_fail_closed_support_boundary_probe`, followed by `python -m experiments.natlog_h1.verify_fail_closed_support_boundary_probe .../run.json`.

Python 3.12.14; spaCy 3.8.0; `en_core_web_sm` 3.8.0; model loaded from local pinned environment; CPU-only. The one child process reports 0.4711 s wall and 137,700 KiB peak RSS for model load plus seven requests. This is not an efficiency claim. Exact raw trees, cases, stages and independent replay are in `run.json` and `replay.json`.

## Reproduction

From repository root:

```sh
/tmp/legacy-natlog-spacy38/bin/python -m experiments.natlog_h1.run_fail_closed_support_boundary_probe > results/natlog_fail_closed_support_boundary_20261210_attempt006/run.json
/tmp/legacy-natlog-spacy38/bin/python -m experiments.natlog_h1.verify_fail_closed_support_boundary_probe results/natlog_fail_closed_support_boundary_20261210_attempt006/run.json > results/natlog_fail_closed_support_boundary_20261210_attempt006/replay.json
(cd results/natlog_fail_closed_support_boundary_20261210_attempt006 && sha256sum -c SHA256SUMS)
```

The frozen plan and additive amendments are in `research/NATLOG_FAIL_CLOSED_SUPPORT_BOUNDARY*20261210.md`. Attempts001–005 and all implementation/verifier failures remain unchanged. Next: separately audit fine-grained POS/tag flow and superlative recognition; then make a source-reviewed support-denominator and answer-policy decision. Keep WHiC test and FraCaS closed. Overall research remains **ACTIVE / NOT COMPLETE**.
