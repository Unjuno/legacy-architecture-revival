# R83 dependency-locked guard smoke attempt 003

Date: 2026-12-07. **PASS_GUARD_ONLY; no data/model/output created.** Rechecked the latest CLIs after adding the 29-package runtime version guard and dependency/model asset hash bindings. The installed package versions match the lock. A temporary registration with `{"status":"PRE-DATA"}` and nonexistent data/model paths was supplied.

| Route | Exit | Result |
|---|---:|---|
| generator | 1 | `refusing to generate before a REGISTERED protocol record exists` |
| trainer | 1 | `refusing head training before the H1 protocol is REGISTERED` |
| evaluator | 1 | `refusing evaluation before protocol registration` |

All requested output directories remained absent. The runtime guard checked the local lock, then each entrypoint refused the non-registered record before reading the dummy inputs or model paths. No benchmark records or model weights were loaded.

## H / T / D / C / U

- **H:** all current data/model entrypoints block before action under PRE-DATA status, with runtime package versions matching the pinned lock.
- **T:** validate the 29-package lock, call the generator/trainer/evaluator with a PRE-DATA record and nonexistent model/data paths, and inspect output-path absence.
- **D:** PASS_GUARD_ONLY; lock check passes; each CLI exits 1 with its frozen refusal; no output directory appears.
- **C:** does not exercise valid registration verification, data/oracle generation, training, or scored evaluation.
- **U:** no corpus, model-quality result, H1/H2/H3 result, or speed measurement.

Code SHA-256 values:

| File | SHA-256 |
|---|---|
| `generator.py` | `84aa2c5e2ab209aef9dd0c1e753172ca41d4952f09399160f005439d1bdb2c63` |
| `train_head.py` | `362e571d08dc25f9e64ac6a6355695bb4b5150a0addefe680ea3c135490462f2` |
| `evaluate.py` | `ac1113fcdd560fb33d6580dc5d4b06bd818b93a9246136551f8b8fc0419ae152` |
| `environment.py` | `2d7d9b2dc6009a3d1023289a6bcfa0b2bf9011d4578ca492900c6aa2ad10d7de` |

Attempt 001 and 002 remain unchanged. Overall objective remains ACTIVE.
