# R22 FewRel lexical HDC train-only feasibility

Status: **AUDIT PASS; CANDIDATE ADEQUACY FAIL; public validation NOT_RUN; hidden test unavailable and not accessed.** This is a narrow train-only HDC screening result. It does not decide H1/H3, H2, general FewRel performance, or the overall research goal.

## Provenance and input

The only dataset payload used was the author-published `train_wiki.json` at FewRel commit `278a2315d2138810a379cd8d5718914dc56e2582`, retrieved from the raw GitHub URL recorded in the runner README. Before parsing, size (14,298,985 bytes) and Git blob SHA-1 (`4fee283724b455bab1fcbf76bfdef02283bb44f5`) matched the pinned manifest. SHA-256: `8e9e58a05d559be773cbe18a8d4a16ba17e6d397663f9f05a056f894a94b92c1`. Dataset license is CC BY-SA 4.0 per the author-maintained dataset page; attribution and share-alike terms apply. Dataset examples are not copied into this repository; raw inputs remain at `/tmp/fewrel_train_wiki.json` in the execution environment only. No public validation payload or hidden test was fetched.

## Design and outcome

This is the registered schema/mechanics-only train episode schedule: 5-way, 1-shot, 5 queries/class, 10 episodes for each of three fixed seeds. Episodes are reproducible from the downloaded author train split and listed fully in `train_only.json`. A is deterministic word/character n-gram SHA256-hashed bipolar HDC, with class prototypes bundled from one support item and cosine classification.

- Episodes: 30
- Query predictions: 750
- Unique source examples used: 885
- Mean episode accuracy: **40.53%** (5-way chance: 20%)
- Frozen adequacy gate: A ≥50% mean train-only episode accuracy and C ≥70% before public validation. A misses the lexical gate.
- Decision: **FAIL_CANDIDATE_ADEQUACY** for this exact lexical HDC candidate; C was not run. Public validation is **NOT_RUN** under the gate. This is not H1/H3 FAIL because the comparison was not run.
- Runtime: 1.67 s for the train-only screen on Python 3.12.14 / Linux x86_64; process peak RSS 211,248 KiB. This is not a comparative efficiency result.

The sample can overlap across episodes by design; no query overlaps support within an individual episode/class draw. The estimate is a small feasibility screen, not a stable population estimate. Do not retune on these viewed training episodes and then reuse them as confirmation. Candidate-specific next step: either park this fixed hash encoder or preregister a materially different lexical encoding, with fresh train-only episode seeds and the public validation gate still closed until adequacy. The R22 protocol amendment records this decision and preserves the frozen threshold.

## Audit and preserved runner failure

The independent verifier recomputed source blob integrity, deterministic episode manifests, source-text hashes and every lexical HDC prediction without calling the runner's prediction path; all 30 episodes and 885 instance references matched. Audit status: `PASS_TRAIN_INPUT_AND_LEXICAL_AUDIT`. The first runner attempt incorrectly unpacked entity positions as `(start,end)` pairs; official FewRel stores token-index lists. It produced no output and no score. That failed attempt is preserved under `attempt_001/`; the corrected runner/verifier sources and corrected run are retained separately.

## Reproduction

See [`experiments/r22_fewrel_hdc/README.md`](../../experiments/r22_fewrel_hdc/README.md), [`research/R22_FEWREL_HDC_PLAN.md`](../../research/R22_FEWREL_HDC_PLAN.md), and the verifier output `train_only_audit.json`. The machine-readable archive is `train_only.json`.
