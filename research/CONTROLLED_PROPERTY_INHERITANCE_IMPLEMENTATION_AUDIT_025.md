# Controlled property-inheritance implementation audit 025

Date: 2026-12-08. Scope: ownership of the registered runner's output directory and failure records. This is an author-side mechanics check, not an independent source review.

## Finding and change

Static review found that the CLI refused an existing output directory during preflight, but its exception handler then wrote `failure.json` into any existing in-repository directory. A rejected rerun could therefore modify a prior result bundle. Amendment 028 froze a correction before code changes.

The runner now accepts only a nonexistent resolved path inside the repository, marks the path as owned only after this invocation successfully creates it, and persists `failure.json` only for an owned run directory. It preserves an existing failure file and catches write errors without replacing the original run error.

## Validation

The data-free mechanics script passed all five frozen cases. Both preexisting empty and populated directories retained their exact file inventories/hashes; an unowned directory received no failure artifact; a new owned directory received one; and a second write did not change it. The result and reproduction command are archived in [`results/controlled_property_output_ownership_mechanics_20261208_r1/`](../results/controlled_property_output_ownership_mechanics_20261208_r1/README.md).

## Limits and next step

This validates helper mechanics only. It does not invoke the integrated runner or touch registered task data or models. The exact-commit second-person source audit and full temporary resource gate remain pending before any registered development generation. No H1/H2/H3 outcome is established.
