# WHiC frozen-code replay attempt003

Date: 2026-12-10. Status: **PASS_FROZEN_CODE_LOCAL_REPLAY**. The runner was committed and pushed before execution at `6ae407c83dd85782a159518edcebb7d277342201`. It used only the pinned train/dev source bytes and local model/resource files. The test file was neither fetched nor opened.

## Reproduction checks

The run completed in 181.67 s at 758,044 KiB peak RSS. All ten heads converged. Exact comparison to attempt001 matched the row-level prediction file byte-for-byte, split/count aggregates after canonicalizing renamed metadata keys, full per-seed fit records (including iteration counts and coefficient hashes), all dev metrics, and paired bootstrap. Independent metric and output-hash replay passed 16/16 checks. Frozen replay comparison passed 7/7 checks after correcting its comparator to ignore a harmless prereg metadata key rename (`eligible_expected` vs `parser_locatable_expected`); the first comparator invocation is preserved as an audit-tool false failure, not a model result.

The successful local artifacts are stored outside Git at `/tmp/legacy-whic-train-dev/fit_attempt003/`. Reproduce the metric replay with `WHIC_FIT_RUN_TAG=fit_attempt003 PYTHONPATH=/tmp/legacy-natlog-spacy38/lib/python3.12/site-packages python experiments/natlog_h1/verify_whic_development_fit.py`, then compare with `WHIC_FIT_RUN_TAG=fit_attempt003 python experiments/natlog_h1/verify_whic_development_replay.py`. The local `aggregate.json` includes model/feature/prediction hashes and the full per-seed development metrics. No row text or row-level prediction was committed.

This is a local deterministic replay, not an independent semantic replication or cross-hardware reproducibility result. It does not retroactively fix attempt001's missing pre-fit commit/hash freeze. This is not a WHiC H1 test: A and B/C use different execution mechanisms, and no H1 quality criterion was registered. The broader project has a separate WiC H1 `FAIL` already recorded in the [WiC result](../wic_sense_context_20261210_attempt002/README.md). WHiC H1 remains **NOT_RUN**; H2/H3 remain untested here. Overall goal ACTIVE / NOT COMPLETE.
