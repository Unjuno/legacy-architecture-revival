# FAUSTUS executor audit and next test (2026-12-08)

Status: **source/implementation scope clarified; no new H1/H2/H3 result**. This record follows the R75 review-bundle recheck and the deterministic path-recognizer replay. The overall goal remains ACTIVE / NOT COMPLETE.

## Current review gate and runnable evidence

The exact R75 v8 r8 candidate still has SHA-256 `d6725c732762b77d78f6947af44bc0aae6928c069b74d922d2ec2f9f8b3e0bdc`. Its current worksheets have 140 blank semantic decisions, 140 blank trigger/tag decisions, and 66 blank overlap decisions. The bundle verifier returns `NOT_READY_REVIEW_BUNDLE_INCOMPLETE_OR_MISALIGNED`; the registry validator returns `FAIL_DO_NOT_GENERATE`. No R75 data or model was run. Synthetic complete-shaped responses cannot satisfy this human semantic review.

The read-only command `python scripts/verify_faustus_minimal.py` passes. It checks the nine-state transition map, five Table 2 path-half languages, Table 3 pair fixtures in both marker orders, and exhaustive agreement with a separately written Table 2 matcher for all sequences of length 0–7 over eight directed link forms. This is a bounded implementation regression check. It neither verifies the original paper transcription independently nor proves equivalence for unbounded paths.

The repository already contains R1 and R21 search comparisons, which the preceding draft of this audit did not fully identify. R1's `python scripts/verify_bfs_baseline_v2.py` recomputes checksums, pinned input, 1,620 graph records, all endpoints/work, candidate parity, eight fixed exhaustive-search caps, and summary. Pattern-pruned BFS and marker passing agree on all 1,620 sets for the narrow Elaboration/Double-Elaboration task; bounded unrestricted enumeration completes on 1,612 and caps on eight. No timings were measured.

More decisively, R21b already compared marker passing with a separate regex-position BFS across all five Table-2 patterns and factored Table-3 outputs on 60 fresh graphs; the exact-output verifier passes 60/60. A read-only archive replay confirms the output audit but detects a stale checksum for the archive README: commit `5c00277` changed the documentation without refreshing `sha256sums.txt`. The old replay archive incorrectly reported full archive integrity; the correction and current outputs are in [R21 evidence recheck](../results/faustus_r21_evidence_recheck_20261208_r1/README.md). R21b's registered equal-condition timing narrowly favors marker passing (Q/M 1.0306; CI 1.0238–1.0376), but degree strata and total-work sensitivity reverse the direction. R21c independently verified 60 more graphs: path-free M0/Q0 outputs match, Q0/M0 is 1.1383 (CI 1.1278–1.1477), while retaining path provenance adds measured cost in this implementation (Mpath/M0 1.1022; CI 1.0938–1.1106). These are completed, host-specific synthetic executor comparisons, not H1/H2/H3 or semantic acquisition evidence.

## Source-to-code boundary

Primary source: Norvig (1989), *Cognitive Science* 13(4), 569–620, DOI [10.1207/s15516709cog1304_4](https://doi.org/10.1207/s15516709cog1304_4); Table 1 (printed p. 595), Tables 2–3 (pp. 599–600), Figure 8 / §8.2 (p. 601), and §12 (pp. 617–619). The detailed existing source crosswalk is [R75_SOURCE_IMPLEMENTATION_CROSSWALK.md](R75_SOURCE_IMPLEMENTATION_CROSSWALK.md), and the source limits are in [NORVIG_1989_BIBLIOGRAPHY_AND_LIMITS_AUDIT.md](NORVIG_1989_BIBLIOGRAPHY_AND_LIMITS_AUDIT.md).

The present `marker_states.py` implements a partial nine-state recognizer and Table 3 proposal filter. It does not establish the full parser, KODIAK world model, relation ontology, class-specific agenda acceptance, adopted-fact identity/consistency, complete anti-promiscuity policy, text segmentation, or global coherence. R75 further tests only a selected relation-structure fragment. “FAUSTUS revived” or “full FAUSTUS reproduced” would overstate the implementation.

The historical-cause claim also remains open. Norvig explicitly discusses representation quality and module integration as problems and acknowledges that marker passing can be replaced by equivalent search; this makes representation bottlenecks plausible but does not isolate them experimentally. The synthetic R1 representation intervention establishes sensitivity to oracle versus deliberately degraded graph quality only, not improved learned feature construction or historical causation.

## H/T/D/C/U for the next useful FAUSTUS test

- **H:** The current program needs additional executor-only synthetic search experiments to make progress toward its full objective.
- **T:** Do not repeat R1/R21's all-five-pattern synthetic executor comparisons. Prioritize a rights-clear raw-language-to-structure study with independently grounded labels and full-path cost. If exact-hash R75 or R101 review arrives, validate it and execute only its frozen next gate; otherwise continue source/rights review and audit completed HDC/H1/H2 evidence for a feasible nonduplicative full-path follow-up. No generated judgment may substitute for required independent human review.
- **D:** First require exact output parity on every frozen fixture and synthetic graph. H3 only passes for a declared workload family if the full-path speed ratio's preregistered confidence bound meets the target and quality is noninferior; otherwise record FAIL/UNCERTAIN. Component operation-count improvements without full-path gain are not a pass. This executor study alone cannot meet the project's raw-language end-to-end goal.
- **C:** The finite path grammar may favor the specialized DFA; a general BFS may revisit states unless deduplicated; output materialization may dominate both; Python/container scheduling can obscure architecture differences; synthetic topology may not resemble KODIAK structures.
- **U:** Existing synthetic evidence has no real semantic network or raw-language acquisition and is host-specific; R75 remains blocked on independent human review and R101 on exact source review. The next qualifying full-path experiment is not yet selected/preregistered.

## Current decision and next action

Do not repeat completed R1/R21 executor comparisons. Preserve the exact-hash R75 human-review gate and R101 source-review gate. Continue toward a full-path raw-language-to-structure experiment with separate H1/H2/H3 claims, independent data/oracles, lightweight neural controls, and end-to-end cost. Keep the integrated property-inheritance runner `IMPLEMENTED_NOT_RUN` until its exact-commit independent source review exists. This audit crosses no H1/H2/H3 gate.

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
