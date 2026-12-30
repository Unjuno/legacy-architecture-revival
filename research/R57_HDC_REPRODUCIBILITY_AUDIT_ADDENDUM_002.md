# R57 HDC audit addendum 002: FewRel train-only replay refresh

Date: 2026-12-08. The four existing R22–R25 train-only verifier paths were rerun from a freshly fetched upstream-pinned FewRel training file. No validation, official test, model fitting, or new benchmark split was accessed.

## H / T / D / C / U

- **H:** The previously archived R22–R25 HDC train records still reproduce under the pinned source, model, archive, and verifier contracts.
- **T:** Fetch only `train_wiki.json` from FewRel commit `278a2315d2138810a379cd8d5718914dc56e2582`, verify 14,298,985 bytes, SHA-256 `8e9e58a05d559be773cbe18a8d4a16ba17e6d397663f9f05a056f894a94b92c1`, and Git blob `4fee283724b455bab1fcbf76bfdef02283bb44f5`; replay R22/R23 with system Python and R24/R25 with the pinned CPU ONNX/tokenizer environment; compare all stable report fields and R57-fingerprinted archived file hashes.
- **D:** R22 source/episode/lexical audit PASS; R23 independent replay PASS; R24 independent replay PASS with stable metrics identical to R57; R25 online-path replay PASS with the same 214/5,590 batch-context divergence and stable decision/metrics. R57 archived hashes for all R22–R25 tracked files still match.
- **C:** These are replays of already inspected train records and archived predictions/model states, not new independent experiments. R24's full-path timing and R25's paired speed ratio are replayed from saved measurements, not freshly timed. R25 peak RSS remains invalid and excluded.
- **U:** The licensed source file was temporarily placed in `/tmp` and deleted after verification; no dataset payload is committed. Validation and hidden-test members were not fetched. This does not establish historical failure causes or an overall efficiency win.

Exact verifier reports, source receipt, environment, archived-file-hash checks and comparison results are at [`results/hdc_fewrel_train_reverification_20261208_r1/`](../results/hdc_fewrel_train_reverification_20261208_r1/README.md). Interpretations remain candidate-specific: R23 representation H1 FAIL, R24 H1 PASS/H3 FAIL_NARROW, R25 H2 FAIL. Overall goal ACTIVE / NOT COMPLETE.
