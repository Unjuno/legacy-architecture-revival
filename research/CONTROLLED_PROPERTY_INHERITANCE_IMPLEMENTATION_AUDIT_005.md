# Controlled property-inheritance implementation audit 005

Date: 2026-12-08. Scope: first production numerical primitive for the independent paired bootstrap.

## Source review

`experiments/controlled_property_inheritance/statistics.py` implements ratio-of-sums within seed/world clusters, equal weighting across five seeds, and shared seed/world resampling across endpoint columns. It rejects nonfinite data and nonpositive denominators. It does not parse or validate saved predictions/timings and is not itself a result adjudicator.

During source review, the first draft's point-estimate helper averaged across both seeds and endpoint columns, which would mix accuracy differences and timing ratios. This was corrected before commit: point estimates now return one equal-seed mean per endpoint. A synthetic test reports each endpoint separately and compares all 10,000 vectorized bootstrap draws exactly against scalar reference loops. Zero denominators are rejected. The mechanics-only archive is [here](../results/controlled_property_statistics_core_mechanics_20261208_r1/README.md).

## Limits and remaining work

No registered records or task outputs were used. The core cannot establish pair coverage, cluster identities, query-weighted inputs, raw timing-component sums, environment provenance, gates, or confirmation access controls. Next implement an independent reader/adjudicator for saved worlds, prediction rows, timing records and run manifests, then audit the integrated model runner before registered train/development generation. H1/H2/H3 remain NOT_RUN.
