# R80 thread probe, exact runner environment

Both JSON files preserve separate three-update, batch-size-4 probes with OMP/MKL/BLAS variables set to 1 before PyTorch import, matching the runner's thread environment. The first round is `summary_initial_exact_env.json`; the repeat is `summary.json`. Small-run ordering varied: in both rounds two threads were at least competitive, but three updates are too few to select a thread count with confidence.

These are non-confirmatory mechanics only. No model result or efficiency claim follows. A longer, explicitly shared-host probe is archived separately in [r3](../r80_training_thread_probe_20261206_r3/README.md).
