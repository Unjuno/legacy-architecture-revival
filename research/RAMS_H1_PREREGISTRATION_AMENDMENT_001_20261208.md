# RAMS H1 preregistration Amendment 001 — test-label isolation

Date: 2026-12-08. Registered before any RAMS JSONL access. This amendment resolves an internal conflict in the frozen protocol; no outcomes were viewed.

## Reason

The original preregistration required candidate recall against train/dev/test gold argument spans before fitting, while also keeping test annotations unopened until development gates passed. Both cannot be satisfied. The test labels must remain isolated.

## Change

- Before fit, verify candidate generation and gold-link representability using **train only**. Development candidate representability may be checked during the development gate after all frozen predictions are generated; it cannot be used to modify candidate generation.
- Do not inspect test gold links, spans, role labels, or scorer output before the frozen final-evaluation phase. At that phase, report candidate representability/coverage alongside the registered test scores from the same single evaluation. This is a test diagnostic and cannot change the input condition or prompt a rerun.
- The pre-data metadata audit remains restricted to `doc_key`, `split`, `source_url`, token count, and event-type count. Test source text may be tokenized only to compute length; raw tokens are not printed or archived.
- Remove “checkpoint selection” from the pre-test development phrase: B uses the last optimizer state after its fixed five epochs. Dev is used only for the registered global threshold selection and adequacy gate.

All other hypotheses, data split rules, routes, seeds, thresholds, costs and decision criteria remain unchanged. This is a leakage-control correction made before data access, not an outcome-driven change.
