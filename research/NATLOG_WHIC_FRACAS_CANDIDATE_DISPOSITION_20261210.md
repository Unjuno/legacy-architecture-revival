# WHiC-to-FraCaS Natural Logic candidate disposition (2026-12-10)

Status: **PARKED BEFORE TEST/FraCaS ACCESS; NO H1/H2/H3 RESULT.** This decision concerns the current WHiC-trained lexical providers and current project-built NatLog-inspired runner. It does not reject Natural Logic, FAUSTUS, or representation learning as a research direction.

## H / T / D / C / U

- **H:** The current fitted contextual providers, when routed through the shared directional evidence and static fallback policy, can improve lexical-query decisions over the matched static route and are ready to transfer to the proposed 75-item FraCaS screen.
- **T:** Assess only evidence already available before test/FraCaS access: the exploratory WHiC train/dev fit report; attempt004's artifact-bound directional development replay on the same 1,631 noun/noun rows; the source/code boundary audit for binary labels; and the static full-path support matrix. No test bytes or FraCaS items are read, listed, fetched, or scored.
- **D:** Advance this exact model/route to WHiC test or FraCaS only if (i) the previously unregistered WHiC fit is prospectively re-bound and the independent dev diagnosis supports a useful directional representation contribution under a criterion frozen without test access; (ii) a complete route audit names the allowed construction scope and returns typed unsupported results for every out-of-scope branch; (iii) train/dev/test pair-leakage and rights gates pass; and (iv) the five-seed resource budget includes training, feature extraction, full inference, verification and uncertainty. **Current disposition: `PARK_BEFORE_TEST_AND_FRACAS_ACCESS`.** The current evidence does not meet these preconditions.
- **C:** The dev is small, labels are automatically derived from WordNet, the first WHiC fit was not commit-frozen before execution, and the posthoc routed evaluation could be sensitive to its all-senses static fallback. A fresh test result under a properly frozen protocol could differ. The 75 FraCaS items might contain a usable restricted fragment, but exact item coverage is unknown because no items were inspected.
- **U:** No independent semantic labels, test result, item-level FraCaS coverage, full sentence-level NatLog result, H1/H2/H3, full-path efficiency, or historical-cause evidence. The available dev integration is a lexical UP-query diagnostic, not sentence inference.

## Evidence considered

1. The WHiC fit is explicitly exploratory: the procedure and runner were not committed/hash-frozen before the first fit, A/B/C differ in provider/classifier mechanism, no H1 quality gate was registered, and labels are WordNet-generated. The direct development accuracies (A 33.54%, B mean 80.13%, C mean 83.32%) conceal low positive recall and majority-class prediction: C predicts positive once; B's positive recall is 12.09%.
2. In attempt004, every saved B/C forward prediction vector matched the existing file; all 14 saved fit artifacts and both WordNet noun files were hash-checked. Under the current directional rule and the same strict parsed-noun static fallback, B obtains 33.78% all-row UP-query accuracy at 99.20% coverage versus A 32.99% at 99.14%; C obtains 32.99% at 99.14%. All five seeds within each learned arm make identical dev decisions. B contributes directional evidence for 166 rows; C for two. This is a posthoc point estimate without a confidence interval, not an H1 result.
3. The full-path static audit identifies currently unsupported insert/delete edits, multiple substitutions, non-hypernym fallback, nonmonotone scope, and multiple-premise inference; only `@`/`A` were exercised end-to-end, and no item-level coverage is known. Its 5.58 s route estimate excludes most of the proposed study and cannot authorize an experiment.

These findings justify parking the **current candidate experiment** rather than spending more compute on test/FraCaS without a resolved protocol and useful dev signal. They do not establish an essential limit of NatLog or of the historical architectures.

## Re-entry conditions

Do not fetch WHiC test or FraCaS under the current draft. Reconsider only after an additive, hash-frozen plan names the exact testable claim, distinguishes lexical-task adequacy from sentence inference, states all-row/abstention and unsupported-scope handling, binds the rights/leakage policy, locks all model/code/assets, and includes a full-path budget. A substantially changed representation or task requires a fresh development cycle; do not tune this candidate on its already-open dev split. The separate FAUSTUS R75 candidate remains the primary language-level H1 direction, subject to its independent-human review gate. The overall program remains **ACTIVE / NOT COMPLETE**.

## References

- [WHiC exploratory fit](../results/natlog_whic_h1_development_20261210_attempt001/README.md)
- [Directional dev replay](../results/natlog_whic_directional_dev_20261210_attempt004/README.md)
- [Binary-label/direction audit](NATLOG_WHIC_BINARY_LABEL_DIRECTION_AUDIT_20261210.md)
- [Full-path support/resource audit](NATLOG_FULL_PATH_COVERAGE_RESOURCE_AUDIT_20261210.md)
- Vyas & Carpuat (2017), DOI [10.18653/v1/S17-1004](https://doi.org/10.18653/v1/S17-1004); MacCartney & Manning (2007), DOI [10.3115/1220835.1220855](https://doi.org/10.3115/1220835.1220855).
