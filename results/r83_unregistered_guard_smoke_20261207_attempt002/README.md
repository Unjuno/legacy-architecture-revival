# R83 unregistered runtime guard smoke attempt 002

Date: 2026-12-07. **PASS_GUARD_ONLY; no data/model/output created.** This rerun checks the updated generator, trainer, and evaluator CLIs after data-manifest, audit, model-manifest and runtime-lock guards were added. Temporary registration status was `PRE-DATA`; required dummy input paths were nonexistent.

| Route | Exit | Result |
|---|---:|---|
| generator | 1 | `refusing to generate before a REGISTERED protocol record exists` |
| trainer | 1 | `refusing head training before the H1 protocol is REGISTERED` |
| evaluator | 1 | `refusing evaluation before protocol registration` |

The temporary generation, fit-head and score output paths were all absent after the calls. Trainer/evaluator imported the runtime packages but did not load model weights or read supplied data paths. No generated corpus was written; temporary files and captured command outputs were deleted after recording the outcomes.

## H / T / D / C / U

- **H:** updated data/model/runtime entrypoints refuse action unless a matching registration has status `REGISTERED`.
- **T:** invoke all three CLIs with `PRE-DATA` and nonexistent data/model paths; check exit codes and output-path absence.
- **D:** PASS_GUARD_ONLY: all three return exit 1 with the expected refusal, and all output directories stay absent.
- **C:** does not exercise valid registration hash checks, actual generation, training, or scored inference.
- **U:** no corpus, model-quality result, H1/H2/H3 result, or speed measurement.

Code SHA-256 values at this guard run:

| File | SHA-256 |
|---|---|
| `generator.py` | `84aa2c5e2ab209aef9dd0c1e753172ca41d4952f09399160f005439d1bdb2c63` |
| `train_head.py` | `9f5df8ad58bd9027f85e3894025faccc5e9f06b5f6ef2125991d0febc9e0eae1` |
| `evaluate.py` | `ac1113fcdd560fb33d6580dc5d4b06bd818b93a9246136551f8b8fc0419ae152` |
| `environment.py` | `2d7d9b2dc6009a3d1023289a6bcfa0b2bf9011d4578ca492900c6aa2ad10d7de` |

This guard rerun supersedes no prior record; attempt 001 remains unchanged for its original two-route check. Overall objective remains ACTIVE.
