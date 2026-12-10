# R75 trigger freeze-gate remediation plan 001

Status: **PLAN FROZEN / IMPLEMENTATION NOT RUN**. Registered in Git before code changes. This is a data-free gate-hardening cycle, not a template review or H1/H2/H3 experiment.

## H / T / D / C / U

- **H:** Updating the R75 freeze verifier to bind each form's independently reviewed primary trigger phrase(s) and explicit cross-split trigger-overlap dispositions will prevent a registry with only replicated label-level trigger inventories from reaching `PASS_FREEZE_GATE`.
- **T:** Add an additive R75 protocol amendment defining the per-form trigger review record and exact cross-split overlap disposition schema. Add the amendment to the verifier's bound-document set. Extend the verifier to require normalized phrase equality between `primary_triggers` and per-form human-reviewed trigger annotations; enumerate each exact trigger phrase shared by a label across a split pair; require one human disposition and rationale for every enumerated overlap; reject missing, duplicate, extra, or non-accepted dispositions. Keep the existing 140-form candidate and every data gate unchanged. Perform static source review only; do not generate rows, labels, fit models, load model assets, or run benchmarks.
- **D:** `STATIC_GATE_HARDENED` if the code has fail-closed branches for all listed missing/mismatched/duplicate/extra cases and only allows an overlap disposition of `ACCEPT_NECESSARY_CUE` with reviewer role, date, and rationale; source bindings require the new amendment. Do not claim runtime-validated behavior because the required test suite is not run in this cycle.
- **C:** A dishonest or mistaken reviewer can still supply false annotations or accept an invalid cue. Hash linkage establishes identity, not reviewer independence or semantic truth. Exact phrase overlap does not capture all lexical or semantic similarity.
- **U:** No independent reviewer response is available. The existing r7 candidate is not upgraded; it remains frozen historical draft material and must fail the strengthened gate. A new candidate must incorporate the completed reviewed worksheets and be reaudited before any generation.

## Frozen remediation rules

- `primary_triggers` remains a nonempty list of exact phrase strings for that form. Each entry also appears in that form's `trigger_review.phrases` list, whose reviewer role must explicitly identify an independent human and whose date/rationale are required.
- For each label, compute exact normalized phrase intersections between train/validation, train/confirmation, and validation/confirmation. Every intersection gets exactly one registry `trigger_overlap_adjudications` record keyed by label, phrase, and split pair.
- An overlap may pass only with `decision: ACCEPT_NECESSARY_CUE`, an independent-human role, a date, and a rationale. `REVISE_CANDIDATE`, missing, duplicate, or unexpected records fail closed. No numeric overlap cutoff is introduced; this operationalizes the already registered requirement to report and review overlap.
- The verifier report includes the computed inventories, intersections, and adjudication status. The new amendment hash joins the existing frozen-source hashes. R7 source files and review workbooks remain unchanged.
