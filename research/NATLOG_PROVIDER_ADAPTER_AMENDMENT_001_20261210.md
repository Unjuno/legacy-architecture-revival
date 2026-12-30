# NatLog provider adapter amendment 001

Date: 2026-12-10. Status before run: **PREREGISTERED DATA-FREE ADAPTER VERIFICATION; NO WHiC/FraCaS PAYLOAD.**

## H / T / D / C / U

- **H:** The project A/B/C provider implementations can honor the frozen evidence contract: A maps WordNet 3.0 noun synonym/hypernym evidence without collapsing contradictory senses; B/C return directed contextual binary predictions and require both directions to agree on one direction; no positive relation requests shared A fallback; unsupported evidence abstains.
- **T:** (1) Re-run the already registered nine WordNet 3.0 noun relation cases from `NATLOG_WORDNET_POINTER_SEMANTICS_AUDIT_20261210.md` through the new provider implementation and compare exact category sets; (2) exercise synthetic in-memory TF-IDF and MiniLM-head fit/predict shapes with balanced authored labels and explicit directional controls; (3) run the schema mechanics fixtures. No WHiC/FraCaS files or example sentences, no new lexical query pairs, and no external API.
- **D:** PASS requires all nine existing WordNet pair outcomes to match the previously frozen categories; synthetic heads fit finite coefficients, emit only binary decisions, and swapped inputs query both directions without relabeling benchmark negatives; schema mechanics remain 9/9. Any mismatch is preserved, not repaired within this attempt.
- **C:** WordNet parity validates only the previously tested selected noun pairs and provider wiring, not contextual adequacy. Synthetic head mechanics do not estimate real-label convergence, calibration, quality, or cost. Existing corpus outputs and language-engine route semantics are outside this attempt.
- **U:** No H1/H2/H3 score, full candidate coverage, train/dev/test leakage result, complete inference budget, historical NatLog fidelity, efficiency advantage, or historical-cause evidence.

The existing nine expected categories and query strings are imported verbatim from the earlier committed registration; this amendment adds no lexical examples. Overall objective remains **ACTIVE / NOT COMPLETE**.
