# Controlled property-inheritance implementation audit 007: provenance manifest

Date: 2026-12-08. Scope: code and temporary synthetic fixtures only. No registered partition was opened or scored.

## Findings

Amendment 012 introduces `scripts/verify_controlled_property_run_manifest.py`, which checks a run bundle's byte lengths and SHA-256 inventory, repository-relative paths and symlinks, required code-role inventory, pinned model metadata, environment fields, and cross-references among input, replay, timing, and statistics artifacts. When enabled, source binding compares the listed code files with blobs at the declared Git commit. Confirmation manifests must include the full development manifest, its hash and run ID in the authorization report, and a PASS authorization for every scored route lane. The verifier recursively verifies that referenced development bundle.

The temporary synthetic mechanics archive exercises valid development and authorized confirmation bundles plus byte mutation, replay mismatch, model revision mismatch, missing authorization, authorization-manifest mismatch, and committed-blob lookup. The machine result is `PASS_MECHANICS_ONLY`; it validates verifier mechanics, not a study outcome.

## Limits and unresolved implementation work

The integrated runner, timing replay verifier, and production gate finalizer named in the required code-role inventory do not yet exist. Thus no real run manifest can pass the complete source inventory. This is intentional fail-closed behavior and leaves the registered data gate closed. The mechanics fixture uses `verify_git_tree=False` for temporary stubs; only the separate Git blob lookup is exercised against the actual repository. It does not validate scientific correctness, recompute report contents, establish reviewer independence, or measure runtime. Hash consistency cannot substitute for independent replay.

The verifier should receive an independent source review, especially for recursive confirmation binding, symlink/path handling, pinned weight inventory, and the semantics of model preflight. A future end-to-end bundle test must use a real, nonregistered run only after the runner and independent replay tools exist. No performance claim, H1/H2/H3 status, or historical-cause inference follows from this audit.

## H / T / D / C / U

- **H:** Full artifact and source hash binding can prevent detached or silently altered reports from entering a run bundle.
- **T:** Temporary bundle mutations and unauthorized confirmation should fail closed; a consistent synthetic bundle should pass.
- **D:** Eight fixture checks pass, including mutation rejection and eligible confirmation acceptance.
- **C:** The verifier can faithfully bind internally consistent but scientifically wrong reports; independent computation and source review remain necessary.
- **U:** Production source-role completeness is absent, all task results remain `NOT_RUN`, and the real confirmation gate has not been exercised.
