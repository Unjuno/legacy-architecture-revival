# R82 budgeted order-invariant typed-record H1 screen — preregistration

Registered 2026-12-26 before this variant's implementation, resource preflight, or task-data generation. Status: **DESIGN FROZEN; CODE, EXACT RESOURCE PREFLIGHT, DATA, MODEL RUNS `NOT_RUN`.** It is a separate low-data, two-epoch candidate after both higher-data R82 designs stopped at the frozen CPU cap. Those prior stops and their records remain unchanged. No task-level outcomes exist for either stopped design.

## H / T / D / C / U

- **H:** On fresh generated Bayesian-network descriptions, the order-invariant typed-record route B improves mean numeric-answer accuracy by at least 5 percentage points over the paired direct-ProbLog route A, while each B model seed is at least 95% solver-valid and B mean accuracy is at least 50%. A/B use identical task rows, FLAN-T5-small snapshot, optimizer recipe, two training epochs, and ProbLog executor.
- **T:** Freeze a separate 9-fit-network/16-development-network builder, independent auditor, A/B runner and route verifier; run a data-free exact resource preflight charging worst-case 1,899 fit rows, two epochs, six route/seed fits and 1,024 development QEs per route. Only if the 15%-margin estimate is ≤32,000 process CPU-s may new fit/development data be generated. Require independent schema, tokenizer, disjointness, and gold ProbLog audit before fitting. Run paired seeds `{101,113,127}` in order; after seed101 replay, stop if B validity is <95%.
- **D:** Keep the R82 adequacy thresholds unchanged: O exact on all 1,024 development QEs; each B seed ≥95% solver-valid; B mean numeric-answer accuracy ≥50%; and mean paired B−A numeric accuracy ≥5 pp. Any observed violation is `FAIL_ADEQUACY`; interrupted/unrun seeds stay explicit. A development pass authorizes only a later separate confirmation preregistration.
- **C:** Nine fit networks and two epochs may underfit; the small graph/task and fixed output grammar may favor the typed route; order normalization can fix syntax while leaving semantic errors; A may be too weak or fail its own output syntax; and generator/oracle defects may be shared. A/B pairing and independent data replay reduce but do not eliminate these alternatives.
- **U:** This is a narrow synthetic development screen with 16 evaluation clusters, 1,024 QEs, and three model seeds. Its results cannot establish natural-language transfer, attention-free deployment, H2, H3, broad architecture efficiency, or historical cause.

## Frozen workload

- Fit network seeds: `8200–8208` (9 networks), each with 200 QEs. Development seeds: `9300–9315` (16 networks), each with 64 QEs, balanced 16 per alias/template novelty cell (1,024 total, 256/cell). Generate no confirmation data.
- New alias bank and exact fit/development language templates are those frozen in the earlier [order-invariant follow-up plan](R82_ORDER_INVARIANT_H1_FOLLOWUP_PREREGISTRATION_20261226.md). That five-epoch study never generated data, so these strings remain uninstantiated and fresh relative to completed attempt002. Search repository/manifests for exact seed, alias, and template identity conflicts before generation; any conflict stops data generation pending a new preregistration.
- Model seeds `{101,113,127}`, revision `google/flan-t5-small@0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab`, CPU FP32. Preserve the registered optimizer settings and 10% linear warmup; only epochs (two) and fit-network count (nine) differ from the stopped full-data designs. Training row maximum is 9×(200 QE + 11 CPT)=1,899.
- A emits direct ProbLog source. B emits the brace-free typed record and canonicalizes distinct conjunction pairs. O uses exact gold programs diagnostically. Charge tokenizer, generation, parse/compile, ProbLog inference, and answer extraction to full-path serving. Record offline fit, load time, model bytes, target/source bytes, full-path latency/throughput, and peak RSS. A/B speed does not establish architecture superiority because both use the same attention model.
- Hard cap is **32,000 process CPU-seconds**, including a 15% estimate margin; no paid APIs, external compute, or online inference. If the exact profile or model/data audit fails, record `NOT_RUN` and stop at that stage without relaxing the cap or quality gates.

## Uncertainty and lifecycle accounting

Report each seed and each novelty cell. Estimate paired B−A with 10,000 deterministic hierarchical bootstrap resamples: resample the three model seeds with replacement, then the 16 development network clusters within selected seeds, retaining all rows for a sampled network. Bootstrap seed is `20261226`. Label intervals development-only/descriptive. Keep model load, offline training and conversion separate from serving, and also report lifecycle break-even only if the preregistered reuse workload can be defined without counting an attention model as lightweight serving.

## Stop sequence

1. Implement separately and freeze all sources/commands; do not alter historical R82 code paths or outputs.
2. Profile exact source/model/dependencies with the worst-case fit row count before data. Stop on any cap exceedance.
3. Generate only fit/development, verify against an independently implemented oracle, and require audit PASS before model invocation.
4. Run/replay seed101 A/B. Stop if the necessary B-validity gate fails. Otherwise run/replay 113/127 and apply D unchanged.
5. Never generate confirmation without its own preregistration. H2, H3, historical causes, and overall success remain independent.

This is a separate budgeted candidate; it does not reverse earlier `NOT_RUN_RESOURCE_LIMIT` dispositions. Overall project remains **ACTIVE / NOT COMPLETE**.
