# R82 order-invariant typed-record low-compute H1 screen — preregistration

Registered 2026-12-26 before follow-up implementation and new task-data generation. Status: **ALTERNATIVE DESIGN FROZEN; CODE, EXACT RESOURCE PREFLIGHT, DATA, MODEL RUNS `NOT_RUN`.** This is a distinct two-epoch study after the separate five-epoch R82 follow-up stopped at its pre-data resource gate. That stop remains unchanged. No completed R82 development output is reused or reopened.

## H / T / D / C / U

- **H:** On fresh generated Bayesian-network descriptions, B (typed record whose distinct parent/evidence pairs are canonicalized by schema order, then compiled to ProbLog) achieves at least 5 percentage points higher mean numeric-answer accuracy than A (direct ProbLog generation), while every B seed is at least 95% solver-valid and B mean accuracy is at least 50%. Routes use the same pinned FLAN-T5-small, fit rows, query inputs, ProbLog 2.3.0, and backend.
- **T:** First implement and freeze a separate two-epoch follow-up runner/builder/auditor/verifier and run an exact-implementation data-free profile. If its 15%-margin projection is within 32,000 process CPU-s, generate only fresh fit/development worlds and require the independent audit to pass. Run paired model seeds `{101,113,127}` in order; after seed101's independent replay, stop if B validity is below 95%. Continue the other seeds only if this necessary gate passes. Never generate confirmation in this screen.
- **D:** Keep the original R82 adequacy thresholds: O is exact on all 1,024 development QEs; each B seed has ≥95% solver-valid; B mean numeric accuracy is ≥50%; and the mean paired B−A accuracy gain is ≥5 pp. Observed violation is `FAIL_ADEQUACY`; interruption or unrun seeds remain explicit. A development PASS would only permit a separately preregistered confirmation study, not establish H1 confirmation. Thresholds are unchanged.
- **C:** Two epochs may underfit the output grammar; order canonicalization may fix syntax while semantic errors remain; the synthetic task may favor typed output; a stronger symbolic grammar may solve the task without learned representations; generator and oracle errors may be correlated. The independent data audit and paired routes reduce but do not remove these alternatives.
- **U:** This remains a narrow synthetic development screen with 16 development network clusters, three model seeds, and generated four-node Bayesian networks. It does not establish natural-language understanding, attention-free deployment, H2, H3, architecture-wide efficiency, or historical cause.

## Frozen design

- Use the exact new alias bank and fit/development language templates listed in [`R82_ORDER_INVARIANT_H1_FOLLOWUP_PREREGISTRATION_20261226.md`](R82_ORDER_INVARIANT_H1_FOLLOWUP_PREREGISTRATION_20261226.md). Those templates were never instantiated: the five-epoch design stopped before generation. They remain fresh relative to completed R82 attempt002.
- Fit network seeds: `6200–6211`. Development network seeds: `7300–7315`, 64 QEs per network, balanced across four alias-novelty × template-novelty cells (1,024 QEs total; 256 per cell). Query and target schema remain exactly as in the cited design. Do not generate confirmation.
- Model seeds: `{101,113,127}`. Model revision `google/flan-t5-small@0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab`; same CPU FP32 and optimizer settings as R82, with **two epochs** and 10% linear warmup. Both A and B use identical fit rows, data order by paired model seed, source inputs, batch size, optimizer, and deterministic settings.
- A produces direct ProbLog source; B produces the frozen brace-free typed-record target and uses the order-invariant parser; O uses exact gold ProbLog as a diagnostic. Full-path serving cost includes tokenizer, generation, parsing/compilation, ProbLog inference and answer extraction. Model load/fit, serialized sizes, peak RSS and throughput are recorded separately. A/B timings are not architecture-comparison evidence because both depend on the same attention model.
- Total process CPU cap remains **32,000 seconds**, with 15% projection margin. Based on the prior data-free eight-step profile, two-epoch projection is approximately 22,046.8 CPU-s raw / 25,353.9 CPU-s with margin. This arithmetic is not the exact implementation preflight; remeasure after code freeze. If it exceeds the cap, stop before data and record `NOT_RUN_RESOURCE_LIMIT`.
- No paid API, external compute, or online inference. Public pinned model artifacts are permitted only with verified revision and hashes.

## Statistical and stage rules

The development set remains grouped by its 16 network-seed clusters. Report each seed and each novelty cell. Estimate the overall paired B−A accuracy interval using 10,000 deterministic hierarchical bootstrap resamples: resample model seeds `{101,113,127}` with replacement, then resample network clusters with replacement within each selected seed, retaining all queries from each sampled network. Use bootstrap seed `20261226`. This development interval is descriptive; no confirmation claim follows. No candidate/hyperparameter selection on old or new development outputs.

## Stop and interpretation rules

1. Freeze all implementation and profile source hashes before task-data generation.
2. Run only the data-free dependency/model-hash/resource preflight. Any dependency/hash failure or cap exceedance stops the H1 screen as `NOT_RUN` before data generation.
3. Build only the fresh fit/development data and require independent generator/schema/tokenizer/oracle audit PASS before model fitting.
4. Run and independently replay seed101 A/B first. If B solver validity is <95%, archive the failure and stop; do not run seeds113/127. Otherwise run the remaining paired seeds, independently verify outputs and apply D unchanged.
5. Confirmation requires a new preregistration. H2/H3 and historical-cause claims remain separate.

This protocol is a resource-bounded H1 candidate, not evidence that the overall objective is met. Overall goal remains **ACTIVE / NOT COMPLETE**.
