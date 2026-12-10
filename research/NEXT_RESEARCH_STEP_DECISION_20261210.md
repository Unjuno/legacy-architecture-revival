# Next research step decision (2026-12-10)

Status: **PROGRAM ACTIVE / NOT COMPLETE.** This decision selects the next executable research hypothesis while preserving the fact that its evaluation remains gated.

## Candidate comparison and selection

| Candidate | Research value | Executability now | Decision |
|---|---|---|---|
| FAUSTUS R75 v8 r9 relation-structure H1 | Nearest candidate for text-to-edge representation feeding a fixed marker path, but its task is project-authored synthetic sentences, a fixed question grammar, and a partial nine-state marker/collision mechanism—not free-form NLI or a full FAUSTUS reproduction | Not executable: all 140 form judgments, 140 trigger/tag decisions and 66 overlap decisions remain blank; no rows may be generated | Keep as the primary FAUSTUS-adjacent representation study, pending independent review; do not count it as natural-language breadth or efficiency evidence |
| Controlled property-inheritance representation study | Best current design for separating H1/H2/H3, with frozen A/B/C/D/E/G/O routes and no third-party data rights | Not yet executable: Packet013 exact-commit source review is absent and integrated temporary runner/resource gate remains open | Select as the next conditional hypothesis; run its pre-data gates in order, then the frozen H1 lane if they pass |
| SHRUTI event simulator | A bounded event-queue correction to R15's formula-dispatch limitation | R15b's six-case mechanics question is answered; no representation/performance hypothesis follows | Close this mechanics cycle; no further toy simulation without a new primary-source-grounded question |

R75 is the closest current project to the FAUSTUS text-to-structure idea, but its own preregistration limits the claim to synthetic template-to-edge construction with a fixed query grammar and a partial marker mechanism. Its immediate data gate is also closed. The selected controlled synthetic representation study remains conditional and provides H1/H2/H3 separation, but does not substitute for a later broader semantic evaluation. Neither route currently establishes the full goal. SHRUTI is not the next research lane because R15b has already answered only its narrowly frozen mechanics question.

## Selected hypothesis (conditional on gates)

- **H:** On generated property-inheritance worlds, the frozen MiniLM BIO representation in B improves held-out answer accuracy over the finite-grammar A representation when both feed the same fixed marker-passing executor and query workload; this is an H1 test only. It does not test teacher-to-structure transfer (H2), whether marker passing beats the MLP on matched structured inputs (H3), or why historical systems underperformed. The current runner's frozen routes are A/B/C/D/E/G/O; F is not included.
- **T:** First validate an independent report against the exact clean commit and all 16 Packet013 code-role hashes. Then run the frozen integrated temporary production/resource gate without retaining registered inputs or outcomes. If it passes, generate only the registered training/development material under the preregistered command, verify it independently, and execute the preregistered H1 lane with its five seeds and independent cluster bootstrap. Keep H2/H3 and the O diagnostic separate and unopened unless their own registered gates pass.
- **D:** Keep the already registered H1 criteria unchanged. Development may proceed to H1 confirmation only if B achieves mean answer accuracy ≥0.95 and every seed ≥0.90. H1 is supported only if, on the frozen held-out paraphrase/composition cells, the paired world-cluster bootstrap 95% CI for B−A lies wholly above zero and B still achieves mean ≥0.95 and every seed ≥0.90. Otherwise use `FAIL`, `UNCERTAIN`, or `NOT_RUN` according to the preregistered evidence and lane gates. Do not alter thresholds after inspecting outcomes. Registered data remain `NOT_RUN` until exact-commit independent review and the current temporary resource gate pass.
- **C:** The synthetic task may be too templatic or easier than natural language; the label/generator and finite-grammar A may favor particular lexical cues; MiniLM's pretrained knowledge may contribute independently of the new task representation; and gains may not transfer to human semantic inference. The matched executor and independent generator/replay reduce but do not eliminate these alternatives.
- **U:** No independent source review or production resource pass is currently recorded. Prior smoke forwards/profile checks do not establish integrated runtime, task accuracy or feasibility under the complete study budget. R75's human semantic review is separately absent.

## Claim boundary against the program goal

An H1 pass would show only that B's learned MiniLM BIO representation improves over A's frozen finite grammar for this synthetic property-inheritance task under the shared marker executor and frozen split. B invokes MiniLM at inference and this H1 gate has no registered teacher-retention or 2× efficiency criterion; therefore H1 cannot qualify the desired lightweight serving architecture, even if it passes. It also does not establish that historical systems failed because of representation quality.

H2 (C vs D) is the current lane that directly tests teacher-quality retention within 1 percentage point, ≥2× full-path serving throughput, capacity/RSS constraints and attention-free serving, but only for the registered static-KB reuse workload and synthetic task. H3 (E vs G) tests executor efficiency on supplied exact graphs and omits language acquisition. The overall objective remains unmet until evidence spans an appropriate language/knowledge acquisition path and complete end-to-end execution, or a systematic set of results establishes the limits that prevent such a path. R75 remains a separate FAUSTUS-adjacent text-to-edge study, not broad natural-language inference, and is not replaced by this H1 screen.

## Current-cycle gate audit update

On 2026-12-10, the PR review list still contained no independent review of Packet013 or R75 r9. Local audit found that the study-wide `experiments/controlled_property_inheritance/CODE_SHA256SUMS` had one stale entry for the integrated orchestrator; the current runner had changed in later commits. The current runner hash was restored to that manifest and both the complete 44-line code manifest and Packet013's 16-role manifest now verify. This correction changes the exact review target, so the prior commit is not a valid source-review target. See [manifest correction 001](CONTROLLED_PROPERTY_INHERITANCE_CODE_MANIFEST_CORRECTION_001.md).

The last full temporary resource projection is from 2026-12-08 and predates the final integrated runner streaming and output-ownership changes. Those changes have separate small mechanics reports but no complete five-seed integrated timing/RSS profile. The resource projection therefore remains `STALE_FOR_CURRENT_RUNNER` until a revised temporary full-run resource gate is preregistered and executed on a current exact code commit after its independent review. No registered generation is permitted. The older estimate of 17,525.7 CPU-s with 1.5× margin (<21,600) is historical profile evidence, not current go/no-go evidence.

## Order and stopping rules

1. Do not generate registered worlds until the exact-commit independent source review is valid and the full temporary production/resource gate passes.
2. If either gate fails, preserve the attempt, repair additively, obtain review of the changed source target and rerun the gate; do not substitute a mechanics fixture for the required review.
3. If gates pass, run H1 only as frozen. H2, H3 and ideal-oracle O are separate claims and cannot be inferred from H1.
4. In parallel, R75 stays the primary natural-language FAUSTUS route; do not generate until all independent r9 worksheets are complete and validated.
5. R15b closes as bounded mechanics evidence. Do not present its six-case pass as a research-goal result.

This decision chooses a conditional next hypothesis, not an overall stopping point. The program remains **ACTIVE / NOT COMPLETE**.
