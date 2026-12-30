# R27 parser screen attempt 001

Status: **INCOMPLETE_RESOURCE_BUDGET; no usable model result**.

The first runner version was started against the pinned official train CSV and registered code commit `72f571df22200d0dfe170ec1635ebecbb84805ca`. After more than two minutes at approximately one CPU core, it had produced no output. The run was terminated before a checkpoint or prediction artifact was written. It did not access any test member or graph dump. This is a runtime/observability failure, not a model or architecture result. The run directory is intentionally empty; the next attempt uses a separately frozen, reduced-cost runner and a new run root.
