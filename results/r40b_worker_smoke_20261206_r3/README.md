# R40b isolated-worker synthetic smoke

**PASS_SYNTHETIC_ONLY.** A project-authored event chain was run in fresh worker processes. Both frozen teacher D and student C returned `kitchen`; the future fact was excluded. C loaded no spaCy, Torch or Transformers module; D loaded spaCy. This validates worker runtime separation only, not test performance.

Reproduce with `/tmp/r40b-venv/bin/python scripts/smoke_r40b_h2_worker.py`; verify the archive with `sha256sum -c SHA256SUMS` from this directory. The official test remained unopened.
