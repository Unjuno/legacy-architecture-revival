# R80 thread probe, 15 updates

This non-confirmatory mechanics probe used batch size 4 and the same OMP/MKL/BLAS environment settings as the R80 runner. Each thread setting completed 15 optimizer updates over the same 12 fit examples, cycling through three fixed batches five times.

Measured time/update was 1.172 s at one thread, 0.750 s at two, and 0.838 s at four. **The old one-thread R80 seed-23 training process was running concurrently**, so these are shared-host measurements; the one-thread cell was especially exposed to contention. The probe supports two threads as a practical setting under the observed four-core quota, but it does not isolate the single-run thread scaling curve and is not a speed claim. Exact environment, input and model hashes are in `summary.json`.

Reproduce with `scripts/probe_r80_training_thread_count.py`, using `--repeat-cycles 5`. No prediction quality, H1/H2/H3 result, or hardware-independent efficiency conclusion is inferred.
