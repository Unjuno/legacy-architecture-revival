# Controlled property-inheritance Amendment 028: failure-artifact ownership

Registered 2026-12-08 before implementation changes. This is a run-directory integrity correction only; task inputs, routes, models, metrics, thresholds and confirmation rules are unchanged.

## H / T / D / C / U

- **H:** A failed run must not modify an output directory that existed before the invocation; partial failure artifacts belong only in a directory created by that invocation.
- **T:** Make output creation fail closed if the resolved destination already exists, whether empty or nonempty. Track ownership only after successful `mkdir`. On exceptions, write `failure.json` only when this invocation created the output directory, the directory remains inside the repository, and the failure file does not already exist. Exercise empty existing, nonempty existing, new-owned, and already-has-failure cases using temporary directories.
- **D:** Pass only if both preexisting directories retain their exact entry inventory and byte hashes, no failure artifact is inserted, a newly created owned directory receives the failure record, and an existing failure record is preserved unchanged.
- **C:** This protects the path-entry checks; it does not protect against power loss, concurrent filesystem actors, or process termination before the exception handler can run. Partial artifacts inside an owned run directory remain intentionally preserved.
- **U:** This mechanics check uses temporary synthetic directories only. It does not invoke registered routes, access task data or weights, or establish any H1/H2/H3 result.

## Rationale

The current runner rejected an already-existing output path during preflight, but the CLI exception handler subsequently wrote `failure.json` to any existing directory inside the repository. This could mutate an archived run even though the invocation had correctly rejected that path. Failure provenance should be recorded only for the run directory owned by the current process.

Overall objective ACTIVE / NOT COMPLETE.
