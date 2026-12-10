# R75 reviewer-role gate remediation plan 001

Status: **PLAN FROZEN BEFORE IMPLEMENTATION**. This data-free follow-up tightens the registry's reviewer-role consistency; no template, data, or H1 thresholds change.

## H / T / D / C / U

- **H:** The R75 freeze verifier can currently accept `reviewer_role: human author` because it checks only for the word `human`, despite the independent reviewer requirement in the candidate packet.
- **T:** Add an additive amendment and require each approved semantic review's role field to explicitly contain both `independent` and `human`. Keep the packet-level reviewer identity, affiliation, and conflict statement as a separate human audit requirement. Bind the amendment hash in the verifier. Perform static source review and syntax compilation only; do not run tests or access/generate data.
- **D:** Static decision `ROLE_LABEL_GATE_HARDENED` if missing either word adds a review error and blocks `PASS_FREEZE_GATE`; the amendment is bound. Do not claim that a self-reported role proves actual independence.
- **C:** An author could falsely self-label as independent; identity/conflict verification remains an external review responsibility.
- **U:** The independent reviewer has not responded. Existing r7 still lacks Amendment 007/008 and cannot pass the strengthened gate. No data generation is authorized.
