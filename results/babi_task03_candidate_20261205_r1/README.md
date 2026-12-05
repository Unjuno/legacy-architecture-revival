# R39 bAbI Task 3 train-only candidate audit

## Decision

**ADVANCE_CANDIDATE for a separately preregistered experiment**, based on an adaptive train-only feasibility rerun. This decision means only that the source/task appears mechanically viable. It is not a confirmatory pass or an H1, H2 or H3 result.

The exact official English train member contains 900 questions in 180 stories. All 900 questions have exactly three support IDs; every support ID resolves to a distinct preceding fact in the same story. After field whitespace normalization, all 900 match the documented `Where was [object] before [location]?` form. Answers are nonempty single tokens. The file has 14,142 nonblank source lines, six unique answers, 658 unique question/answer/support tuples, and 242 repeated tuples. The parser found no source-format errors.

No model was trained. No validation or test member was opened. The result does not establish H1/H2/H3, natural-language generalization, model efficiency, or historical failure causes. The 95% criterion is the original paper's general pass convention, not the candidate's train gate.

## H/T/D/C/U

- **H:** The Task 3 train member has enough clean three-support chains and targets to support later independent mechanism comparisons.
- **T:** Verify archived source checksum, extract only the exact train member, parse facts/questions/story boundaries/support references, and profile the registered fields.
- **D:** Frozen gate passed: 900≥200 questions, 180≥50 stories, 100% have exactly three support IDs, 100% support references resolve, 100% documented question form, all answers one nonempty token, zero source-format errors.
- **C:** The generator may make surface cues sufficient; the small answer vocabulary and repeated tuples can inflate apparent accuracy; gold support IDs are diagnostic supervision and must never be counted as runtime input; the later test must evaluate full parsing and answer decoding, not only graph inference.
- **U:** Train-only feasibility does not prove learned representation value, runtime efficiency or generalization. Validation/test remain unopened and all model hypotheses are NOT_RUN.

## Source and environment

- Archived source archive SHA-256: `0364ebde659f14d11bc21744516c5ec49d3d06cb692733f66680771244998898`.
- Train member: `tasks_1-20_v1-2/en-valid/qa3_train.txt`.
- Train member SHA-256: `3177a5aa6de0b6a0f83a341f0929c5a0db85239cffa615dcf6fd36bd28e10258`.
- License: CC BY 3.0; attribution and citation in [source attribution](source/ATTRIBUTION.md).
- Exact extracted train file is preserved under `source/`; no other split is included.

## Reproduction

From repository root:

```bash
python3 scripts/audit_r39_babi_task03_train.py
(cd results/babi_task03_candidate_20261205_r1 && sha256sum -c SHA256SUMS)
```

The first runner attempt used a guessed long-form filename that was absent; the failure occurred before payload access. The tar filename-only listing identified the official `en-valid/qa3_train.txt` name. The corrected member-path commit preceded payload extraction. Attempt 002's initial whitespace-sensitive profile is preserved; after inspecting one train question, the runner was amended to trim whitespace in tab-separated fields, covered by the fixture. The gate threshold and template were unchanged, but the final count is adaptive and should be treated as feasibility evidence only. See [attempt 001](attempt_001/README.md) and [attempt 002](attempt_002/README.md).

## Primary paper context

Weston et al. (2015), §3 p. 4, describes Task 3 as requiring three supporting statements and gives the “before a location” question form. Table 3 p. 7 reports 7% for the n-gram baseline and 20% for the LSTM, with later adaptive/nonlinear MemNN variants at 98–100%. The authors also note the synthetic simulation and limited vocabulary (§4 p. 6; §6 p. 9). These published results motivate the candidate but do not replace a fresh controlled comparison.
