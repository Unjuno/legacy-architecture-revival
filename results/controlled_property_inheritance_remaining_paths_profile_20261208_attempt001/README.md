# Remaining-path profile — attempt001: preserved preflight failure

**Outcome: `FAIL_PROFILE_MECHANICS`.** This attempt failed before producing any timing measurement. It is retained unchanged; see `profile.json` for the raw exception record.

- Exact attempted runner SHA-256: `8f4e0555a19a3aaef1b4d5dd60b64d2e93474f7211b9f522cf63d3afaf907f4d` (reconstructed byte-for-byte from the version frozen by `CODE_SHA256SUMS` at execution time and preserved as `runner_at_attempt.py`).
- Error: `NameError: name 'audit' is not defined`.
- No model weights, registered seeds, or registered task data were used. Temporary synthetic files, if created, were removed by the temporary-directory context manager. No accuracy or H1/H2/H3 result exists.
- This is a profile harness implementation error, not evidence against the candidate or architectures. The next attempt preserves this failure and uses a new attempt number.
