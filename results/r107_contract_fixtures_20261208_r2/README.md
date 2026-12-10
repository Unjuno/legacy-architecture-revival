# R107 contract fixtures — follow-up attempt 002

Status: **PASS_MECHANICS_ONLY; exploratory and data-free.** This follow-up fixes an input-validation defect found while reviewing the helpers from attempt 001. No graph corpus, labels, model, predictions, score, or benchmark was created.

## Correction

Attempt 001 converted fit-label entries with Python `bool()` before classifying positives and all-zero negatives. That meant values such as `1`, `"false"`, or `None` could be silently accepted as bits, potentially changing the sampled training rows. Attempt 002 changes fit-row selection and positive-class-weight calculation to require six actual booleans per row. Invalid bit values now raise `ValueError` instead of being coerced. Attempt 001 is preserved unchanged; this follow-up supersedes its helper implementation for future R107 work.

## Reproduction and outcome

Run from the repository root:

```bash
python scripts/check_r107_contract_fixtures.py
```

The runner rechecks the original 27 hand-authored Table-2 path/DFA cases and five Table-3 pairings, along with deterministic RNG, iterator query order/duplicate rejection, and graph isomorphism/query transport. It adds positive/all-zero fit-row selection and class weights, then rejects integer, string, and null bit values in both paths. All assertions pass. NetworkX 3.7 emits the directed WL-hash version warning described in the prior record; WL is only a rejection prefilter before exact VF2.

Machine-readable output is `report.json`. File hashes are in `SHA256SUMS`.

## H / T / D / C / U

- **H:** R107's fit-row and class-weight helpers accept exactly six-bit boolean labels and reject malformed values.
- **T:** Run the hand-authored positive/all-zero sampling cases and malformed bit probes, plus the prior data-free path and serialization fixtures.
- **D:** `PASS_MECHANICS_ONLY`: correct positive/negative selection and weights; all tested non-boolean values rejected; all prior fixture checks still pass.
- **C:** These tests establish helper input behavior only. They do not establish label-oracle semantics, exhaustive correctness, false-positive rates, model quality, or runtime.
- **U:** The same Table-2 transcription limitation from attempt 001 remains. R107 is `NOT_PREREGISTERED`; H3 is `NOT_RUN`.
