# R104 Amendment 003: fit-only cost profile and pre-development resource gate

**Registered:** 2026-12-08 UTC, after fit-only inputs and fit-only heads were created, before development data generation or scoring.
**Scope:** records resource measurements and a conservative forecast for the unchanged R104 H1 design. It does not alter hypotheses, metrics, thresholds, model settings, seeds, or data splits.

## H / T / D / C / U

- **H:** The registered three-seed fit and full 4,800-cluster development screen fit within the existing 21,600 process CPU-second and 12 GiB peak-RSS caps on this host using the pinned model/backend and no more than three compute threads.
- **T:** Measure the fit-only generator, full independent fit audit, and all registered F/B-mean/B-pair training on the 12,000-cluster fit split. Estimate B-mean/B-pair development execution from R63's measured 200-cluster full-path timings, which used the same 4,800-cluster size, pinned ONNX asset, CPUExecutionProvider and three-thread ceiling. Include recorded preprocessing/training and other-system components. Do not inspect any dev labels or score dev systems during this resource screen.
- **D:** Preliminary resource gate `PASS_FOR_RUNNER_FREEZE` if the fit-only head process completes without warnings at <=6 GiB RSS and <=60 seconds wall, and the uncertainty-margined whole-study forecast is <=17,280 process CPU-seconds (80% of the registered cap) and <=6 GiB RSS. This result only permits completing/freezing the scorer and generating development; it does not mean the full study budget has passed. Any actual full run still stops at the original 21,600 CPU-second or 12 GiB limit.
- **C:** Linear scaling of a 200-cluster descriptive timing sample may fail at 4,800 clusters; R104 pair pooling has not been timed end-to-end; per-stage wall time is not process CPU time; cached-template reuse and software scheduling may affect throughput. Apply a 1.5× timing margin and a 2× observed-memory margin.
- **U:** Forecast uses R63 as a matched-backend proxy and fit-only R104 training measurements. It is not a measured R104 development cost, and it establishes no quality, H1, H2, H3, energy, or historical-cause result.

## Observed fit-only measurements

- Fit writer: 12,000 clusters; 1.123 s wall, 0.885 s user, 0.236 s system.
- Full fit oracle audit: zero errors; 1.191 s wall, 1.025 s child user, 0.166 s child system, 49,272 KiB peak RSS.
- The F/B-mean/B-pair fit-only training process consumed 96,000 facts, extracted features for 32 unique marked strings and trained three registered seeds per learned system. Replicate attempt 003 completed in 34.981 s wall, 103.036 process CPU-seconds and peak RSS 2,702,664 KiB (2.58 GiB), with no warnings. No predictions or performance metrics were produced.
- Pinned R63 B-mean complete batch-one path took 23.207–23.421 seconds for 200 clusters per seed. Extrapolating 4,800/200 × three seeds gives 1,669–1,686 wall-seconds per contextual representation; R104 B-pair is not yet separately timed.

## Forecast and decision

A base estimate of 3,370 wall-seconds covers both B-mean and B-pair dev paths. Applying the registered 1.5× extrapolation margin yields approximately 5,055 seconds. Conservatively convert this to at most threefold process CPU (15,165 seconds), then add 35 seconds measured fit wall ×3 threads, plus 200 seconds reserve for generation, parsers, sparse/A/O routes, audits, bootstrap analysis, and orchestration: approximately 15,468 process CPU-seconds. Apply a 2× margin to observed peak RSS (2.58 GiB), yielding 5.16 GiB. The forecasts are below the preregistered preliminary limits (17,280 seconds / 6 GiB) and the original hard limits (21,600 seconds / 12 GiB), so status is `PASS_FOR_RUNNER_FREEZE` only.

Next required steps: implement and source-freeze the full A/F/B-mean/B-pair/O development scorer and independent prediction/metric audit; bind hashes and exact commands in a fresh commit; only then may the fit-only generator's separate development path be added under an additive amendment and used. This amendment authorizes neither dev generation nor confirmation generation. Confirmation remains sealed until the registered development adequacy gates pass and a second freeze is committed.
