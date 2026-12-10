# R1 graph-level marker parity audit

Status: **PREREGISTERED SYNTHETIC MECHANICS CHECK; EXECUTION PASS_R1_GRAPH_LEVEL_PARITY** (2026-12-07). No external dataset is used. This audit tests implementation parity only. It does not evaluate semantic quality, H1/H2/H3, runtime efficiency, historical failure causes, or complete FAUSTUS/KODIAK behavior.

## Scope and source basis

Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” *Cognitive Science* 13(4), 569–620, DOI [10.1207/s15516709cog1304_4](https://doi.org/10.1207/s15516709cog1304_4), Table 2 (printed pp. 599–600), Table 3 (p. 600), Figure 8 and §8.2 (p. 601), describes recognized path halves and compatible marker collisions. The local implementation is expressly partial. The existing `verify_faustus_minimal.py` exhaustively checks directed link-shape **words** only through length seven and includes hand-built graph fixtures; the proposed audit adds random cyclic/branching graph topologies.

## H / T / D / C / U

- **H:** For the finite generated graphs under the registered seeds, `marker_states.propagate` returns exactly the same set of `(marker, concept, accepted path property)` records as an independently implemented per-pattern graph search, and `propose_collisions` returns exactly the same Table 3 candidate set as an independent pair enumerator.
- **T:** Generate 1,200 fresh directed labeled multigraphs: 400 each for Python RNG seeds `{17, 29, 43}`. Each graph has 6–14 nodes, 2–4 distinct marker origins, 6–56 sampled edges, optional duplicate parallel edges, and all forward/inverse variants of source and irrelevant labels so cycles, dead ends, branches, reconvergence and invalid transitions are represented. Freeze the generator and verifier commit before generation. The verifier recognizes Table 2 path expressions using epsilon-aware graph search, not the nine-state transition table, then independently constructs Table 3 proposals. Save every graph input, hashes, row-level parity counts and aggregate report.
- **D:** **PASS** only at zero accepted-property and zero candidate-set mismatches across all 1,200 graphs, with input hashes and generator constraints verified. Any mismatch is **FAIL** and must be preserved; do not patch or replace that run. A zero-mismatch result supports finite mechanics parity only, not proof for arbitrary graphs.
- **C:** Both implementations still use the same source transcription of Tables 2–3, so a shared transcription error is possible. The random graph distribution may miss rare graph shapes. Set-based accepted-property equality ignores path multiplicity and path-ranking/provenance choices.
- **U:** No natural-language input, KODIAK property semantics, semantic plausibility, agenda selection, antipromiscuity policy, statistical performance, scaling, or hardware timing is tested. No historical-cause claim follows.

## Execution and preservation

After this plan, generator, and independent verifier are committed, run the generator to a new immutable result directory and invoke the independent verifier once. Store raw JSONL inputs, generation summary, verification output, environment, source hashes, and checksums. Never overwrite a prior attempt. The expected cost is bounded Python graph generation/search; no model, external dataset, hosted API, or paid compute is used. The overall research goal remains active regardless of this mechanics result.

## Result addendum (2026-12-07)

The preregistered run completed from commit `21ee46e7e52e2bed2f18876036ac3d0c2036ee7e`. The independent verifier checked 1,200 graphs (400 per seed), 12,007 nodes, 31,620 edges including duplicates, and 3,572 marker origins. It found 693 accepted marker-property records in each implementation, zero symmetric-set mismatches, and zero Table 3 candidate mismatches. Every frozen design/hash/row-count check passed: **PASS_R1_GRAPH_LEVEL_PARITY**. Raw input and per-graph results are in [the immutable result archive](../results/faustus_marker_graph_parity_20261207_r1/README.md). The result is limited to finite synthetic mechanics; it does not validate semantic correctness, source transcription, full FAUSTUS, speed, H1/H2/H3, or historical causes. Overall goal remains active.
