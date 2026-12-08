# R81 review packet 001 supersession record

Date: 2026-12-08. **Packet 001 is superseded; no independent review was received.** This addendum preserves why the source target changed and where the new result is recorded. Do not use packet 001 (`f2d91176efa79bb7a1fb67c19857106a3a82cb4b`) as the current review target.

## Finding during review preparation

While constructing independent-review edge cases, a local source audit found that `decode_target` accepted `CPT CHILD copper PARENTS TRUEPROB 0.70 END`. That output omits the required parent field value `NONE`, but the parser treated an empty token list as an even-length zero-pair list. This contradicted the written grammar and was not covered by packet 001's seven negative probes. The finding was made by the project author; it is not an external reviewer finding.

## Correction and preservation

- The parser now requires `NONE` or at least one complete parent pair.
- The missing-parent form is added as the eighth negative probe.
- The 824-case positive mechanics/tokenizer audit remains unchanged, and all eight negative probes fail closed in the append-only [r2 audit](../results/r81_line_grammar_prototype_20261208_r2/README.md).
- The prior seven-probe record remains at [`r1`](../results/r81_line_grammar_prototype_20261208_r1/README.md); no old result was rewritten to hide the gap.
- Packet 001's bound commit remains historically intact. A new packet must bind the corrected source commit after it is committed. No data generation or model run follows from this correction.

## H/T/D/C/U

- **H:** The discovered empty-parent omission is the only issue identified by this targeted audit; corrected parser and probes reject it.
- **T:** Derive edge cases directly from the written grammar; observe the accepted malformed string; tighten the parser; rerun all 824 positive cases and eight negative probes.
- **D:** Corrected finite mechanics `PASS`; packet 001 is stale and cannot clear review. No external review occurred.
- **C:** The audit found one defect but is not exhaustive over all possible malformed outputs or future alias/schema values.
- **U:** Human semantic agreement, learned output validity, task feasibility, H1/H2/H3, and complete-path efficiency remain untested.
