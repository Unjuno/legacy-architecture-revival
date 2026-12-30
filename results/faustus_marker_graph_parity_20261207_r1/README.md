# FAUSTUS marker graph-level parity audit

Status: **PASS_R1_GRAPH_LEVEL_PARITY** (2026-12-07). This is a synthetic mechanics result. It does not test semantic quality, H1/H2/H3, speed, scaling, source fidelity, historical failure causes, or complete FAUSTUS/KODIAK behavior.

## Hypothesis and result

The preregistered hypothesis was that the partial nine-state marker DFA and its Table 3 collision proposer match independent graph-language search and pair enumeration on the registered finite graph sample. The generator produced 1,200 graphs (400 each for seeds 17, 29, 43), 12,007 nodes, 31,620 directed labeled edges including parallel duplicates, and 3,572 marker origins. A post hoc topology audit finds branching and convergence in all 1,200 graphs, an injected directed cycle in 174, self-loops in 1,056, and duplicate parallel edges in 798. All 18 forward/inverse label variants were represented, each with at least 1,683 occurrences. The graph edge count ranges from 6 to 61 after adding optional cycle edges and duplicates.

The independent verifier reports **zero accepted-property mismatches** across 693 expected/actual accepted marker-property records and **zero Table 3 candidate mismatches**. All frozen design, source hash, input hash and row-count checks pass. The registered decision is **PASS** for finite mechanics parity. This is not a proof over arbitrary graphs, and it does not establish that the Table 2/3 transcription matches Norvig's paper beyond the existing source audit.

## Reproduction

The preregistration, graph generator and independent verifier were committed before generation at `21ee46e7e52e2bed2f18876036ac3d0c2036ee7e`. The exact protocol text used for that run is preserved in [`preregistration_frozen.md`](preregistration_frozen.md); its SHA-256 matches the plan hash in `generation.json`.

```bash
python experiments/faustus_minimal/generate_graph_parity_fixtures.py \
  --registered-commit 21ee46e7e52e2bed2f18876036ac3d0c2036ee7e \
  --output results/faustus_marker_graph_parity_20261207_reproduction

python scripts/verify_faustus_marker_graph_parity.py \
  --archive results/faustus_marker_graph_parity_20261207_reproduction \
  --output results/faustus_marker_graph_parity_20261207_reproduction/verification.json \
  --rows-output results/faustus_marker_graph_parity_20261207_reproduction/per_graph_verification.jsonl
```

These commands require a clean checkout of the preregistration commit above and a new, unused output path; the frozen runner intentionally refuses to reuse an existing result directory.

The independent search evaluates the Table 2 regular path expressions using epsilon-aware BFS over the graph, rather than the implementation's DFA transition table. It separately enumerates compatible marker pairs under the Table 3 mapping. Raw graph inputs, generation metadata, aggregate verification, per-graph verification, and the separately labeled descriptive coverage analysis are retained here. The verifier finds 13 compatible Table 3 suggestions in total. See [`generation.json`](generation.json), [`verification.json`](verification.json), [`per_graph_verification.jsonl`](per_graph_verification.jsonl), and [`topology_coverage.json`](topology_coverage.json). Recompute the descriptive coverage with `python scripts/analyze_faustus_marker_graph_parity.py --archive results/faustus_marker_graph_parity_20261207_r1 --output <new-output-path>`.

## Environment and limits

Python 3.12.14; Linux x86_64; 5 logical CPUs visible; AMD EPYC 9V74 host; CPU governor unavailable. The check used only local Python graph generation/search; no neural model, dataset, external compute or hosted API. Runtime/energy benchmarking was not performed. The independent matcher still uses a separate transcription of the same paper-defined languages and collision classes, so a shared source-interpretation error remains possible.

`SHA256SUMS` verifies the archived graph inputs, metadata, verification, analysis and report. The overall Legacy Architecture Revival objective remains **ACTIVE**. This mechanics PASS does not complete it.
