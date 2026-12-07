# R75 trigger freeze-gate verification plan 007

Status: **PLAN FROZEN / NOT RUN**. This is a data-free synthetic branch-coverage check. It does not review or approve r7.

## H / T / D / C / U

- **H:** The strengthened verifier's trigger/reviewer fail-closed branches reject malformed or incomplete records, while a structurally complete synthetic fixture reaches `PASS_FREEZE_GATE`.
- **T:** Build a temporary synthetic baseline from r7 metadata with fabricated review strings, per-form trigger linkage, current bound-source hashes, and complete exact overlap dispositions. Then create separate temporary copies with one mutation each: mismatched reviewed phrase; invalid ISO date; missing overlap adjudication; duplicate overlap adjudication; unexpected overlap adjudication; `REVISE_CANDIDATE`; malformed split pair; non-independent trigger reviewer; non-independent semantic reviewer. Call only `validate`; remove every temporary directory; preserve concise JSON outcomes.
- **D:** `PASS_NEGATIVE_BRANCH_SWEEP` if the synthetic baseline returns `PASS_FREEZE_GATE` with no errors and each of the nine mutations returns `FAIL_DO_NOT_GENERATE` with its registered target error. Any crash, missing target error, or mutation that passes is `FAIL_VERIFICATION`.
- **C:** These inputs are invented metadata, not human review. The sweep does not establish semantic correctness, reviewer identity, positive caller behavior, or complete protection against all malformed JSON.
- **U:** One process/host; nine targeted mutations only. No corpus rows, labels, models, predictions, or evaluations are read/generated. The existing r7 candidate and review workbooks remain untouched.
