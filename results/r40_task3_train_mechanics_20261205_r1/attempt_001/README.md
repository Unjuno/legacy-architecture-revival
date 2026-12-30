# Attempt 001 — runner import-path failure

`python3 scripts/run_r40_babi_task03_train_mechanics.py` stopped during module import with `ModuleNotFoundError: No module named 'experiments'`. The failure happened before the script read the archived train member. No predictions, measurements or data records were produced. The runner will add the repository root to `sys.path`, commit that fix, then retry the train-only mechanics screen.
