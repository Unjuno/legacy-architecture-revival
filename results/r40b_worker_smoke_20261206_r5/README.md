# R40b isolated-worker synthetic smoke

**PASS_SYNTHETIC_ONLY.** A project-authored event chain was run in fresh worker processes after checking the original frozen source, train data and environment. Both frozen teacher D and student C returned `kitchen`; the future fact was excluded. C loaded no spaCy, Torch or Transformers module; D loaded spaCy. This validates worker runtime separation only, not test performance.

Reproduce with Python 3.12 using the R40 pinned dependency lock and spaCy model wheel: `python scripts/smoke_r40b_h2_worker.py`. Verify the archive with `sha256sum -c SHA256SUMS` from this directory. The official test remained unopened.
