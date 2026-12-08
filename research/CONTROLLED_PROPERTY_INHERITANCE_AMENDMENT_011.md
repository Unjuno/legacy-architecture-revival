# Controlled property-inheritance Amendment 011: lane-specific confirmation gates

Registered 2026-12-08 before registered confirmation generation or evaluation. It resolves a conflict between the preregistration's general phrase “all development adequacy checks” and the explicitly independent H1/H2/H3 hypotheses. It does not change any task, quality, speed, resource, or statistical threshold.

## Frozen access policy

Global prerequisites gate every lane: registered development input audit passes; saved prediction replay passes; timing-record replay passes; and the exact integrated runner/scorer source has passed the required pre-data audit. If any global prerequisite is missing or fails, confirmation generation/scoring is blocked for all lanes.

After global checks pass, development eligibility is lane-specific:

- **H1:** Eligible for confirmation only if B meets its preregistered development adequacy threshold (mean answer accuracy ≥0.95 and every seed ≥0.90). Otherwise report H1 confirmation `NOT_RUN_INADEQUATE_DEVELOPMENT`.
- **H2:** Eligible only if direct teacher D meets its preregistered development adequacy threshold (mean ≥0.95 and every seed ≥0.90). Otherwise report H2 confirmation `NOT_RUN_INADEQUATE_TEACHER`. This gate is prerequisite to interpreting C-vs-D transfer; it does not gate H1 or H3.
- **H3:** No outcome-based development stopping threshold is registered. H3 is eligible when E/G paired prediction coverage and full timing coverage replay successfully on identical oracle graph/query inputs. Poor dev accuracy or speed is not used to select whether H3 confirmation runs; it is retained as the validation evidence and the confirmation independently tests the frozen H3 claim.

Shared confirmation data may be generated once if at least one lane is eligible. Score and unseal confirmation labels only for eligible lanes. Keep blocked lanes explicitly `NOT_RUN`; their presence in the shared file must not trigger metric or label access. If no lane is eligible, do not generate confirmation data. This policy prevents an H1 or H2 adequacy failure from suppressing an independent H3 falsification opportunity, while global integrity failures still block all lanes.

## H / T / D / C / U

- **H:** Lane-specific gates preserve independent H1/H2/H3 confirmation decisions while retaining global data/runner integrity prerequisites.
- **T:** Use synthetic gate inputs to test all-pass, H1-only adequacy failure, H2 teacher failure, global replay failure, and H3 timing coverage failure. Deliberately poor H3 development accuracy must not block H3 confirmation when integrity coverage passes.
- **D:** Each case yields the exact lane eligibility and dataset-generation decision specified above; no global integrity failure allows any lane.
- **C:** A confirmation dataset may be generated for one eligible lane while another lane remains blocked; strict output separation and manifests are required to prevent the blocked lane from being scored.
- **U:** No task result follows. This is a control-policy mechanics check; no registered confirmation data were generated or read.

## Status

Pure gate policy and data-free mechanics are archived at `results/controlled_property_confirmation_gate_mechanics_20261208_r1/`. The final result adjudicator must apply this eligibility policy to independently replayed development artifacts and record the lane-specific confirmation authorization before any confirmation data are generated.
