# FAUSTUS executor audit and next test (2026-12-08)

Status: **source/implementation scope clarified; no new H1/H2/H3 result**. This record follows the R75 review-bundle recheck and the deterministic path-recognizer replay. The overall goal remains ACTIVE / NOT COMPLETE.

## Current review gate and runnable evidence

The exact R75 v8 r8 candidate still has SHA-256 `d6725c732762b77d78f6947af44bc0aae6928c069b74d922d2ec2f9f8b3e0bdc`. Its current worksheets have 140 blank semantic decisions, 140 blank trigger/tag decisions, and 66 blank overlap decisions. The bundle verifier returns `NOT_READY_REVIEW_BUNDLE_INCOMPLETE_OR_MISALIGNED`; the registry validator returns `FAIL_DO_NOT_GENERATE`. No R75 data or model was run. Synthetic complete-shaped responses cannot satisfy this human semantic review.

The read-only command `python scripts/verify_faustus_minimal.py` passes. It checks the nine-state transition map, five Table 2 path-half languages, Table 3 pair fixtures in both marker orders, and exhaustive agreement with a separately written Table 2 matcher for all sequences of length 0–7 over eight directed link forms. This is a bounded implementation regression check. It neither verifies the original paper transcription independently nor proves equivalence for unbounded paths.

The repository already contains an R1 secondary search comparison, which the preceding draft of this audit overlooked. `python scripts/verify_bfs_baseline_v2.py` independently recomputed its checksums, pinned raw input, all 1,620 graph records, each method's endpoints/work, target and shared-candidate parity, eight fixed exhaustive-search caps, and summary. Pattern-pruned BFS and marker passing agree on all 1,620 endpoint/candidate sets for the narrow Elaboration/Double-Elaboration task. Independent unrestricted path enumeration agrees on the 1,612 records it completed; eight records hit the preregistered cap. This corrects the prior statement that no generic-search comparison exists. The archived BFS is not a generic all-path five-property comparator: BFS is specialized to the Elaboration regex, while marker passing recognizes five path properties. No timings were measured, and work counts are not scope-normalized.

The separate R1 combined-vs-disjoint DFA experiment covers 24 synthetic directed graphs; combined and five disjoint recognizers returned identical accepted marker/property records and Table 3 candidate sets, with no more combined state expansions in those instances. Dense cases emitted hundreds of thousands of candidates, so output materialization dominates useful work. Its uncontrolled Python wall times omit collision serialization, agenda decisions, input representation acquisition, and real knowledge structures. Norvig §12 explicitly allows equivalent breadth-first search in place of marker passing, so these historical experiments do not establish a unique marker-passing advantage.

## Source-to-code boundary

Primary source: Norvig (1989), *Cognitive Science* 13(4), 569–620, DOI [10.1207/s15516709cog1304_4](https://doi.org/10.1207/s15516709cog1304_4); Table 1 (printed p. 595), Tables 2–3 (pp. 599–600), Figure 8 / §8.2 (p. 601), and §12 (pp. 617–619). The detailed existing source crosswalk is [R75_SOURCE_IMPLEMENTATION_CROSSWALK.md](R75_SOURCE_IMPLEMENTATION_CROSSWALK.md), and the source limits are in [NORVIG_1989_BIBLIOGRAPHY_AND_LIMITS_AUDIT.md](NORVIG_1989_BIBLIOGRAPHY_AND_LIMITS_AUDIT.md).

The present `marker_states.py` implements a partial nine-state recognizer and Table 3 proposal filter. It does not establish the full parser, KODIAK world model, relation ontology, class-specific agenda acceptance, adopted-fact identity/consistency, complete anti-promiscuity policy, text segmentation, or global coherence. R75 further tests only a selected relation-structure fragment. “FAUSTUS revived” or “full FAUSTUS reproduced” would overstate the implementation.

The historical-cause claim also remains open. Norvig explicitly discusses representation quality and module integration as problems and acknowledges that marker passing can be replaced by equivalent search; this makes representation bottlenecks plausible but does not isolate them experimentally. The synthetic R1 representation intervention establishes sensitivity to oracle versus deliberately degraded graph quality only, not improved learned feature construction or historical causation.

## H/T/D/C/U for the next useful FAUSTUS test

- **H:** A generic, output-equivalent search for all five Table 2 path halves and Table 3 pairings can match the combined Figure 8 recognizer on typed graphs; a marker-specific efficiency claim, if any, must survive complete, scope-matched cost comparison.
- **T:** Preserve R1 BFS as prior exploratory evidence, not a new confirmation. Design a distinct all-five-property search comparator and preregister it before new measurements. Compare identical immutable graph/origin inputs, exact accepted `(marker, concept, path-property)` records, and Table 3 candidate multisets. Pre-register sparse/dense strata, marker counts, path depth, cycles/reconvergence, and output cardinality. Measure common graph parsing/loading, adjacency construction, recognition, collision formation and canonical output; use paired repetitions and report seed-clustered uncertainty, peak RSS, edge visits, state expansions, pair checks, and candidate count. Include Figure 8 DFA, independent generic search, and per-pattern automata. Do not use generated semantic judgments as a substitute for R75 review.
- **D:** First require exact output parity on every frozen fixture and synthetic graph. H3 only passes for a declared workload family if the full-path speed ratio's preregistered confidence bound meets the target and quality is noninferior; otherwise record FAIL/UNCERTAIN. Component operation-count improvements without full-path gain are not a pass. This executor study alone cannot meet the project's raw-language end-to-end goal.
- **C:** The finite path grammar may favor the specialized DFA; a general BFS may revisit states unless deduplicated; output materialization may dominate both; Python/container scheduling can obscure architecture differences; synthetic topology may not resemble KODIAK structures.
- **U:** Existing synthetic evidence is deterministic but narrow, has no real semantic network, and lacks matched hardware controls/energy. R75 remains blocked on independent human review. The next experiment is not yet preregistered or run.

## Current decision and next action

Preserve the existing R75 gate. Do not regenerate data or reopen exposed splits. Continue the project through two non-substitutable tracks: (1) validate an exact-hash independent human R75 review before that experiment can proceed; (2) treat R1 BFS as a completed narrow comparison and design only the uncovered all-five-property, scope-matched search test, if useful. Keep the integrated property-inheritance runner marked `IMPLEMENTED_NOT_RUN` until its exact-commit independent source review exists. No H1/H2/H3 gate is crossed by this audit.

Reproduction checks performed in this audit:

```bash
python scripts/verify_faustus_minimal.py
python - <<'PY'
import csv, hashlib, importlib.util
from pathlib import Path
reg=Path('experiments/faustus_r75/template_registry_candidate_v8_r8.json')
sha=hashlib.sha256(reg.read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('bundle','scripts/verify_faustus_r75_review_bundle.py')
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
r=m.audit(Path('research/R75_CANDIDATE_V8_R8_REVIEW_WORKBOOK.csv'),Path('research/R75_CANDIDATE_V8_R8_TRIGGER_TAG_WORKSHEET.csv'),Path('research/R75_CANDIDATE_V8_R8_TRIGGER_OVERLAP_WORKSHEET.csv'),reg,sha)
print(r['status'],r['semantic_rows'],r['metadata_rows'],r['overlap_rows'],len(r['errors']))
PY
```

The R75 result above is a status check, not an experimental outcome. No model, dataset payload, external API, or paid compute was used.
