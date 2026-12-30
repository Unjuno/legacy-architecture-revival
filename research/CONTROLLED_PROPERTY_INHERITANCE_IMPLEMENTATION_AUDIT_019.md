# Controlled property-inheritance implementation audit 019

Date: 2026-12-08. Scope: Amendment 022 statistics implementation and mechanics only. This is a same-project code review and fixture run, not independent second-person source review.

## Changes

- Added `scripts/derive_controlled_property_statistics.py`. It refuses to calculate when replay status, route/partition, or exact prediction/extraction/timing/world hashes fail. It derives per-seed query-weighted accuracy, paired route differences, full-path per-seed throughput ratios, and 95% intervals from whole-world/KB clusters.
- The bootstrap reproduces the frozen chunked seed-first then cluster draw schedule and uses H1/H3 development seed 910007 and H2 development seed 910009. It retains all queries and methods within each resampled world.
- Added `scripts/mechanics_controlled_property_statistics_adjudication.py`, an independently structured scalar reference fixture with five seeds, three unequal-query clusters, and unpaired-cluster rejection.
- Ran the new builder on the existing one-seed integrated mechanics archive. It rejected the archive with `accuracy_coverage_missing:A:all:22`, as the registered estimator requires five seeds.

## Evidence and limits

The mechanics fixture passes: all 10,000 draws and interval bounds agree within 1e-14, and broken paired cluster inventory is rejected. The one-seed bundle correctly fails inference coverage. Neither is a model result. Statistical mechanics are not equivalent to validating the builder against the whole production bundle, and no independent human source audit has occurred. The finalizer should be updated to consume interval gates and the production integrated runner still needs to create all required artifacts.

See Amendment 022 and the append-only mechanics archive. Registered H1/H2/H3 remain NOT_RUN.
