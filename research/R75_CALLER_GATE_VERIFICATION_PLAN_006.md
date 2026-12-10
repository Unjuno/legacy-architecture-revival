# R75 caller-level gate verification plan 006

Status: **PLAN FROZEN / NOT RUN**. This is a new attempt after caller verification 005 was partial because the base environment lacked pinned ONNX Runtime.

## H / T / D / C / U

- **H:** In a disposable environment synchronized to the repository's R75 locked dependencies, both the development generator and H1 runner reject the actual unreviewed r7 registry before data/model reads or output creation.
- **T:** Create a temporary Python 3.12 virtual environment with system-site-package access and synchronize it from `experiments/faustus_r75/requirements-lock.txt` using pinned hashes. Run only the development generator and H1 runner with r7, unique nonexistent output paths, and nonexistent runner development/model placeholders. Preserve exact environment package listing, commands, stdout/stderr, exit codes, and output-path existence. Do not load model assets or call self-check/generation functions beyond CLI gate order.
- **D:** `PASS_CALLER_REFUSAL` if both commands reach the registry verifier, exit nonzero with `FAIL_DO_NOT_GENERATE`/registry refusal, and leave both outputs absent. Any import/dependency error, progress beyond the registry gate, output creation, or ambiguous failure is `FAIL_VERIFICATION`.
- **C:** This tests only refusal for r7 on one host. It does not validate the positive path, confirmation workflow, full runtime compatibility, or all failure side effects.
- **U:** Temporary package install is network-dependent but uses only pinned public open-source packages from the project lock. No paid APIs, model assets, task data, rows, labels, predictions, or evaluations are accessed or generated. Attempt 005's missing-dependency outcome remains preserved.
