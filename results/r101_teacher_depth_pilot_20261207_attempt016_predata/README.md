# R101 teacher depth-adequacy pilot 002 — pre-data attempt 016

Status: **CLEAN-HEAD DATA-FREE MECHANICS PASS; FOUR-HOUR PREFLIGHT PASS WITH MODEST MARGIN; SOURCE REVIEW REQUIRED.** No registered rows, labels, model fits, predictions, or scores were created.

## H / T / D / C / U

- **H:** on the exact clean source head, sequential PCG64 graph reconstruction and the registered probe mechanics pass; the production labeler matches the independent label-stream reconstruction; the full-path maximum-epoch training profile remains within 14,400 CPU seconds.
- **T:** run the data-free smoke on three consecutive graph draws under each registered program seed, all 192 registered probes, collator/gradient checks, and the production-labeler parity script on nine sequential fixtures.
- **D:** exact mechanics checks pass, the smoke and labeler parity checks pass, and projected CPU is at most 14,400 seconds.
- **C:** the profile is an in-process microbenchmark, not nine actual fits, and uses one backend/host. It does not establish teacher adequacy, H1/H2/H3, end-to-end language performance, or historical cause.
- **U:** CPU time varies substantially across archived smoke runs; this run used the available four-CPU cgroup and was measured before independent source review. Hardware load, clock state, or runtime noise may change actual fit time.

## Outcome

`PASS_DATA_FREE_SCHEMA_AND_BUDGET`. All 192 probe pairs passed; the production `label_graph` function and separate auditor matched request, target, and stratum records across nine in-memory fixtures. The exact clean source was commit `eb8f61753e28e43e7408829db357b9589dcb0512`; the runner recorded `working_tree_dirty: false`.

The full-path projected CPU time is **12,211.18 seconds** against the fixed 14,400-second cap, leaving 2,188.82 seconds (15.2%) projected headroom. The 175,505-parameter model's profiled train and development steps were 0.18822 and 0.03582 CPU seconds. Environment: Python 3.12.14, PyTorch 2.6.0+cpu, NumPy 2.3.5, Linux x86_64, five visible CPUs, four-CPU quota, peak RSS 352,724 KiB.

Other preserved profiles project 9,638.76 seconds (attempt 015 run 01), 10,399.84 seconds (attempt 014), and 11,213.92 seconds (attempt 015 run 02). The currently archived range spans 2,573 seconds, about 26.7% of the minimum. All are below the cap, but this variation makes the training-budget margin modest and prevents describing the projection as a robust timing guarantee.

## Reproduction

From the repository root, with no source changes:

```bash
PYTHONPATH=. python scripts/smoke_r101_teacher_pilot002.py \
  --report /tmp/r101_teacher_pilot002_attempt016.json
PYTHONPATH=. python scripts/test_r101_teacher_pilot002_label_rng.py
```

Raw outputs: [mechanics and profile JSON](mechanics_and_profile.json) and [label parity stdout](label_rng_smoke.log). The run is pre-data exploratory feasibility evidence only. The corrected source still requires a passing independent review on its exact frozen commit before any registered inputs or labels are generated.
