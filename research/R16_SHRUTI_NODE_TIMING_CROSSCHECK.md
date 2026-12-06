# R16 SHRUTI node timing source cross-check

Review date: 2026-12-04. Status: **PRIMARY-SOURCE CROSS-CHECK COMPLETE.** This literature follow-up resolves the τ-and output-width concern recorded in R15. It does not alter R15's frozen manifest or its pre-run decision not to score that waveform detail.

## Sources and provenance

1. Mani & Shastri (1992), *A Connectionist Solution to the Multiple Instantiation Problem Using Temporal Synchrony*, *Proceedings of the 14th Annual Conference of the Cognitive Science Society*, pp. 974–980. Author/institution-hosted PDF: https://escholarship.org/content/qt05p5532d/qt05p5532d.pdf. Retrieved PDF SHA-256: `ad582b97c6b80b1e81daf969ad920c9b670aae577a37bdd50e976dfeda1d3b5f`. The definition is on printed p. 975 (PDF p. 3); node behavior is summarized in Fig. 2.
2. Mani & Shastri (1992), *Multiple Instantiation of Predicates in a Connectionist Rule-Based Reasoner*, UPenn MS-CIS-92-05 / LINC Lab 212. Record: https://repository.upenn.edu/cis_reports/376. Stable file content endpoint: https://repository.upenn.edu/server/api/core/bitstreams/0b768910-4a92-43de-91f6-9ce9a88a7a2c/content. Retrieved 28-page PDF SHA-256: `4dcd57e057a198cd3833c99f0e4f8e1f45664a75bd3cbf3caaed9a5b0fa29613`. Section 2 is printed pp. 2–3; the detailed rule-system definitions are on printed p. 3.
3. Shastri & Ajjanagadde (1990), *From Simple Associations to Systematic Reasoning: A Connectionist Representation of Rules, Variables and Dynamic Bindings*, UPenn MS-CIS-90-05 / LINC Lab 162. Institutional record: https://repository.upenn.edu/cis_reports/819. The official scanned file download route is https://repository.upenn.edu/bitstreams/eb9950ba-52c0-4eed-923d-79da817942b2/download (10.89 MB; it returned HTTP 500 during this audit). The record exposes the same file via https://repository.upenn.edu/server/api/core/bitstreams/eb9950ba-52c0-4eed-923d-79da817942b2/content; the retrieved 73-page PDF SHA-256 is `79453e46b7018a59c16c25207e6941ccf2528e474461b1c217de795483348840`. Section 5.1 is on printed pp. 15–16 (PDF pp. 17–18).

## What each source states

| Source | Direct statement | Location |
|---|---|---|
| MS-CIS-90-05 (1990) | ρ-btu nodes use period `π` and narrow pulse width `ω` (a fraction of π). τ-or pulse width is comparable to π and is set to π in the idealization. τ-and pulse width is also comparable to π and requires uninterrupted input over one period π. | §5.1, printed pp. 15–16 (PDF pp. 17–18) |
| CogSci short paper (1992) | A ρ-btu has period π, pulse width ω, and input-dependent phase. A τ-and acts as temporal AND: its input is a pulse train with pulse width comparable to the oscillation period; its output period and pulse width match that input. A τ-or fires on any activation and outputs a pulse of width and period `Wmax`. | Printed p. 975 (PDF p. 3), Fig. 2 |
| MS-CIS-92-05 (1992) | ρ-btu period is π and width ω. τ-and oscillates at the same frequency and requires uninterrupted activation over a whole period. The text says τ-and output pulse width is π, followed by footnote 2 introducing τ-or. | §2, printed pp. 2–3 |

## Reconciliation

The technical report's `π` is not a square exponent: the superscript is footnote marker 2. Its statement that τ-and pulses have width π is consistent with MS-CIS-90-05's “comparable to π” and with the CogSci paper's rule that τ-and output pulse width matches the input width, because the input to the temporal conjunction node is itself specified as pulses whose width is comparable to π. The sources do not support reducing τ-and output pulses to the narrow ρ-btu width ω.

The most defensible source-derived operational summary is therefore:

- ρ-btu: period π, narrow pulse width ω, output phase depends on input phase.
- τ-and: requires uninterrupted input across a complete period π; when active, emits at period π with pulse width comparable to π, and the 1992 report idealizes this width as π.
- τ-or: responds to any activation and has the report's broad output pulse (MS-CIS-92-05 footnote 2; CogSci Fig. 2 gives width/period `Wmax`).

This reconciliation specifies node behavior at an idealized level. It does not supply a digital scheduler, calibrated real-time oscillator parameters, a universal tie rule, or exact node-level labels for the Appendix B screenshots.

## Effect on R15

R15's assertion register and manifest v2 were frozen before implementation. At that time, the τ-and width wording had not yet been cross-checked, so R15 excluded exact output-width scoring and tested only the full-period conjunction condition. That R15 result remains valid under its preregistered scope; this addendum does not upgrade it to a waveform-level PASS. A later R17 protocol can include output width `π` as a source assertion and test the corresponding node trace with explicit digital assumptions. Appendix B's exact node-state limitation and the source-phase transformation remain separate issues.

## Next work

Register an R17 source-mechanics extension only if it adds new coverage: τ-and broad-pulse output, τ-or `Wmax` behavior, and direct checks of the Appendix B states only where node labels become uniquely recoverable. Do not repeat R15's existing 19 cases. Then continue to an independently registered representation-learning/H1 study; H2/H3 remain separate. Overall research goal stays active.
