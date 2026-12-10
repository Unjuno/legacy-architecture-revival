# NatLog provider adapter amendment 002

Date: 2026-12-10. Filed after attempt001 failed in the synthetic TF-IDF fit before any WHiC/FraCaS payload access or WordNet pair query.

## Registered narrow correction

The attempt001 runner exposed a sample-count mismatch in `DirectionalHead.fit_tfidf`: an unused intermediate document list had 2N entries while the actual pair-feature matrix and labels had N. Remove that unused list only. Keep the registered WordNet pair inventory, expected output categories, synthetic TF-IDF/MiniLM head fixtures, feature definitions, seeds, and pass criteria unchanged. Preserve attempt001 and its exact exception as `FAIL_RUNNER_SAMPLE_COUNT_MISMATCH`.

## H / T / D / C / U

- **H:** After removing the unused N-to-2N intermediate list, all registered provider adapter checks complete with correct input/output sizes.
- **T:** Run the same `audit_whic_provider_adapters_attempt001.py`; save the failed attempt001 separately and the amended output as attempt002. The run may read only the existing frozen WordNet noun pair set from the prior pointer semantics preregistration, authored in-memory synthetic rows/features, and code. Do not load MiniLM weights or access WHiC/FraCaS files.
- **D:** Require all nine WordNet cases, finite synthetic head coefficients, valid binary outputs/evidence states, and all nine schema probes to pass. No new pair is added and no quality claim is made.
- **C:** Successful mechanics still do not establish quality, calibration, convergence on actual WHiC labels, broad WordNet adequacy, coverage, or efficiency.
- **U:** No benchmark payload, real WHiC training, H1/H2/H3 or historical-cause claim.

This amendment changes only dead intermediate feature construction responsible for the observed row-count exception. Overall goal remains **ACTIVE / NOT COMPLETE**.
