# R6b: RETE/TREAT update-locality and scale sweep

Status: preregistered before workload generation on 2026-12-04; completed as **MIXED, CONDITION-DEPENDENT H3 EVIDENCE**. Six of 16 method×scale×regime cells pass the registered joint criterion; ten fail. See [r1 result archive](../results/rete_treat_update_sweep_20261204_r1/README.md).

## Motivation

R6 r3 found 10–14× latency gains over indexed fixed-order recomputation, alongside greater retained state; RETE-style RSS was +128 KiB and TREAT-style RSS tied. The workload varied only one mixed random update profile and used an intentionally simple fixed-order recompute reference. R6b asks whether update locality and workload scale move that tradeoff, and whether a stronger join-order baseline removes the apparent latency gain.

## Independent hypotheses

- H1: NOT TESTED. No learned representation or knowledge extraction is used.
- H2: NOT TESTED. This is a symbolic mechanism diagnostic, not an input-to-output model deployment test.
- H3: For at least one preregistered update regime, a RETE-style or TREAT-style matcher may retain an end-to-end speed advantage over an adaptive indexed join-order recompute baseline while meeting the same exactness and memory conditions.
- Historical-cause hypothesis: NOT TESTED. No inference about why older production systems succeeded or failed is made.

## Hypothesis H, minimum test T, decision D, alternatives C, uncertainty U

- **H:** Relative update cost and retained-state growth depend on update locality, rule/fact scale, and whether updates create joins. The 1982/1987 algorithmic distinction predicts different costs; it does not guarantee superiority over adaptive joins.
- **T:** Use project-authored binary-fact workloads, 3-condition chain rules, two sizes (16 rules/120 initial facts and 64 rules/480 initial facts), four frozen update regimes (irrelevant predicate, isolated alpha match, join-completing insert/delete, mixed random), five seeds, and three timed repetitions per seed/cell. Compare retained-beta RETE-style, conflict-set TREAT-style, and adaptive indexed join-order recomputation. Exactly 60 insert/delete events per workload. Save inputs and every answer set/hash, counters, state bytes and memory metrics. Independently verify each distinct workload's predictions with a direct all-facts scan, and cross-check all repeated runs by hashes. Include input decoding, matcher setup, updates, retrieval and output serialization in end-to-end timing; oracle runs outside timers. One discarded warm-up per method; rotate method order. Measure process RSS in fresh subprocesses and serialized runtime state in addition to traced heap.
- **D:** Exact set equality is mandatory. Per regime and size, aggregate 3 repetitions within seed and use 20,000 paired seed-cluster bootstrap replicates (`random.Random(20261206)`, percentile indices 499/19,499). H3 screen passes only if a classical method has mean speedup >=2× and bootstrap 95% CI excludes 1, while both maximum serialized state bytes and peak RSS are <= adaptive recomputation. If latency CI excludes 2× or memory condition fails, label **FAIL_NARROW_SCREEN** for that cell; otherwise **UNCERTAIN**. Report each cell and do not pool regimes to manufacture a pass. These thresholds are fixed before generation.
- **C:** The updated baseline still shares an implementation language and is not a commercial DB or mature OPS5 engine. Fixed rule order in RETE/TREAT may disadvantage them; a greedy dynamic join order may also miss an optimal global plan. Synthetic distributions may not resemble expert-system workloads.
- **U:** Five seeds give limited coverage. Two sizes and 60 updates cannot establish scaling asymptotes, broad hardware efficiency, power, learned representation quality, or historical causal explanation.

## Workload construction

Use 8 binary predicates over 32 entities (small) or 96 entities (large). Rules use three adjacent predicates with shared chain variables; rule start predicate cycles through all 8. Initial random facts are seeded and target 120 or 480 total WME records. For join-completing conditions, reserve 30 two-premise supports with fresh entities and fill remaining initial facts randomly. Event regimes are fixed as follows:

1. **Irrelevant:** 30 insert/delete pairs on a predicate absent from all rule conditions.
2. **Isolated alpha:** 30 insert/delete pairs on in-scope predicates whose fresh endpoint values cannot join any other current WME.
3. **Join-completing:** 30 insert/delete pairs of the final condition for a preloaded two-premise witness; each insertion must add at least one activation, independently confirmed before benchmarking.
4. **Mixed random:** 30 seeded in-scope insertions and 30 deletions sampled from the initial live facts; generated input fixed per seed.

Every implementation receives byte-identical rule, initial-WME and event records. No external dataset, model API, network service or paid compute is used.

## Measurement and provenance

Record Python version, OS, CPU, visible cores, batch size, numeric representation, repeat order, event-level latency, work counters, complete answer hashes, maximum serialized state bytes, tracemalloc peak and per-process RSS. No energy measurement is planned. Keep each run in a fresh directory; preserve any failed attempt with error, exact command and checksums. Analysis code and the verifier must be committed before result scoring. Do not use r3 data to tune or filter seeds.

## Historical-source grounding

Forgy (1982), *Artificial Intelligence* 19:17–37, DOI 10.1016/0004-3702(82)90020-0, describes Rete's retained shared network and incremental match propagation. Miranker (1987), “TREAT: A Better Match Algorithm for AI Production Systems,” AAAI-87, pp. 42–47, [official proceedings PDF](https://cdn.aaai.org/AAAI/1987/AAAI87-008.pdf), reports TREAT/RETE comparisons across five OPS5 programs and describes conflict-set support. R6b does not reproduce those historical workloads or runtimes.


## Registered outcome

The independent audit passes 2,440 unique answer states, all 21,600 method/repeat update hashes and 300 join-completion insertions. Six small-scale method/regime cells pass the fixed latency+memory criterion. All eight large-scale cells fail the joint criterion despite 2.34–7.07× latency speedups, because retained state exceeds the adaptive baseline and/or RSS is higher. The small join-completing TREAT-style cell is slower than adaptive recomputation. This confirms only selected small synthetic H3 conditions; H1/H2 and historical causation remain NOT_RUN.
