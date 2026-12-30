# Controlled property-inheritance mechanics preflight — attempt 001

**Result: `PASS_MECHANICS_ONLY`.** The generator and independently implemented auditor were frozen at commit `e130f44` before this check. The run used temporary fixtures only: two seeds × train/development × two graph scales (8 worlds total). The independent audit accepted all 480 fact rows and 320 query-answer rows. Same-key generation reproduced byte-identically. Seven independent mutations (relation, answer, proof/support ID, partition, template family, world ID, composition cell) were each rejected for the expected audit category.

This is implementation mechanics, not H1/H2/H3 or evidence about model quality or architectural efficiency. Fixture files lived in a temporary directory and were deleted at exit. No registered train/development corpus was generated, no confirmation data or bAbI content was accessed, and no model weights were downloaded or loaded. See [`smoke_report.json`](smoke_report.json), its [reporting addendum](REPORTING_ADDENDUM.md), and [frozen code hashes](../../experiments/controlled_property_inheritance/CODE_SHA256SUMS).

## Environment and resources

Python 3.12.14, NumPy 2.3.5, Linux x86_64, no Torch/model use. Runner wall time was 1.509 s; parent CPU time 0.200 s; subprocess CPU time 5.320 s; subprocess peak RSS 25,552 KiB. These are tiny-fixture software costs only and do not project model or full-study cost.

## Next gate

Download the two pinned model revisions, verify local file hashes against the recorded Hub LFS SHA-256 values, and measure data-free CPU load/inference on the frozen synthetic fixture. Then revise world counts only from that budget profile before any registered train/development generation. Confirmation generation remains disabled.
