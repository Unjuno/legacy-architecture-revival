# R17 SHRUTI broad-pulse transition extension

Registered: 2026-12-04. Status: **PREREGISTERED / NOT_RUN**. This is a source-bounded mechanics extension only. It adds temporal-AND output-width assertions resolved by the R16 cross-source audit. It does not alter R15, repeat its 19 cases, reconstruct Appendix B, benchmark efficiency, or test H1/H2/H3.

## H / T / D / C / U

- **H:** Under an explicitly project-defined discrete timing convention, a τ-and node that receives uninterrupted period-width input pulses emits output pulses whose period and width match the input pulse train; it does not emit after less than one full period of uninterrupted activation.
- **T:** Evaluate four frozen cases with `π=12` integer ticks and half-open intervals: (1) continuously active for 11 ticks, no emission; (2) active for 12 ticks, emission begins at the next registered period boundary; (3) a wide input train with period 12 and width 12 produces output intervals of width 12 separated by period 12; (4) a width-9 input train produces output intervals of width 9 and period 12. Each case is checked against a hand-specified expectation and a separately coded oracle. Only output width/period and the minimum activation threshold are scored. Phase, event ties, biological timing, and behavior for non-periodic or interrupted post-activation input are not scored.
- **D:** PASS only if all four frozen cases agree between simulator, oracle and manifest. Any mismatch is FAIL; malformed or missing observations are FAIL. No statistical inference applies to these deterministic mechanics cases.
- **C:** This tests a finite project operationalization of the source statements, not the original neural circuit. Output phase and scheduler conventions can explain differences outside the tested width/period properties. The source uses “comparable to the oscillation period” for temporal-AND input pulses; case 4 operationalizes comparability as a project choice, not a historical exact value.
- **U:** No accuracy, runtime, memory, parallelism, H1, H2, H3, or historical failure cause is measured. The result cannot establish whether better representations improve SHRUTI or whether a modern symbolic executor is efficient.

## Source basis and operational boundary

R16 cross-checks three primary sources: Mani & Shastri (1992), CogSci 14, pp. 974–980, printed p. 975 / PDF p. 3, Fig. 2; Mani & Shastri (1992), UPenn MS-CIS-92-05, §2 printed pp. 2–3; and Shastri & Ajjanagadde (1990), UPenn MS-CIS-90-05, §5.1 printed pp. 15–16 / PDF pp. 17–18. The sources support (a) τ-and requires uninterrupted activation across one period, (b) its pulse train period matches the ρ-btu oscillation period, (c) its output pulse width matches its input pulse width, and (d) idealized widths are broad/comparable to the period, with MS-CIS-92-05 specifying π. The apparent superscript 2 is a footnote marker, not an exponent.

R17 uses π=12 ticks solely for finite fixture execution. The width-9 fixture represents “comparable to π” only as an explicitly declared operational example; it is not a source-derived calibration. The width-12 fixture checks the detailed report's idealized value. The next-period-boundary emission convention is a project-defined observation convention because source prose does not pin down an exact digital phase scheduler.

## Frozen case manifest

The manifest `experiments/shruti_cm5/r17_broad_pulse_manifest_v1.json` contains the exact cases and expectations. It must be committed before implementation and execution. Do not modify it after observing simulator output; any correction requires preserving this version and issuing a superseding manifest.

## Reproducibility

Implement the event runner and independent verifier with separate control flow and no shared scheduling helpers. Preserve all outputs, environment details, exact command, source/code/input hashes and SHA-256 inventory in a new dated result directory. R15 output and archives remain immutable. No external model, dataset, API, or paid compute is used.

## Next work

After R17, return to the representation line with a fresh candidate audit. R7/R7b/R8/R9/R11/R12/R13 validation records are closed to further tuning, and their candidate failures do not establish broad representation limits. Select a new task/checkpoint only when rights, train-only adequacy, full deployment path, and local compute are defensible. Continue to test H1, H2 and H3 separately. Overall research goal remains active.
