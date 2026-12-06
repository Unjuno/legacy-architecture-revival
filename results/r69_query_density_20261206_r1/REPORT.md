# R69 confirmation report: marker-passing query-density scaling

## Result

**R69 is `MIXED` under the preregistered per-Q rule.** At Q=8 and Q=32 queries per graph, marker passing did not establish the required ≥2× paired-cluster-bootstrap lower speed bound across all seed cells. At Q=128 and Q=256, every one of the nine program × MLP-seed cells at each Q met all accuracy, speed, artifact-size, memory, and replay gates. The lowest registered passing workload is **128 queries per graph**.

This supports a conditional H3 result: sharing one graph-level closure across enough queries can make this fixed marker executor more efficient than the matched path-feature MLP for these programs. It is not a general claim for marker passing, new programs, natural-language extraction, or historical failure causes. The overall research goal remains **ACTIVE**.

## H/T/D/C/U

- **H:** at one or more higher registered Q levels, one shared marker closure retains MLP-level quality while achieving at least 2× complete-path throughput and no greater deployed artifact size or isolated peak RSS.
- **T:** froze R68 rule tables and MLP checkpoints by SHA256; generated and audited fresh development data; passed all development gates; committed all confirmation data and audits before scoring; scored all fixed routes once; independently replayed predictions and bootstrap summaries; measured route memory in separate processes.
- **D:** apply the frozen per-seed ≥95% accuracy floors, ≤1 pp marker accuracy margin and paired CI, ≥2× speed CI lower bound, artifact/RSS ceilings, and all-nine-cell per-Q family rule. Report each Q independently.
- **C:** the MLP computes only requested two-edge path features; this can be cheaper at low query counts. The marker route pays the closure cost once per graph. Results depend on the R68 Python implementations, 16-rule one-step task, and known program tables.
- **U:** three known generated programs, 62 entities, 132 directed base edges, one CPU backend, no energy meter, no new-program testing, no natural language or recursive inference. Clock frequency/governor were unavailable.

## Registered confirmation results

| Q | Marker / MLP point ratio across 9 cells | Paired 95% CI range across cells | Accuracy | Per-Q status |
|---:|---:|---:|---:|---|
| 8 | 1.123–1.304× (mean 1.182×) | lower endpoints 1.077–1.157; upper endpoints 1.149–1.528 | 100% both routes | **FAIL** speed |
| 32 | 1.887–1.953× (mean 1.937×) | lower endpoints 1.850–1.934; upper endpoints 1.910–2.079 | 100% both routes | **FAIL** family; six seed cells fail speed and three are uncertain |
| 128 | 3.647–3.793× (mean 3.701×) | lower endpoints 3.437–3.687; upper endpoints 3.692–4.157 | 100% both routes | **PASS 9/9** |
| 256 | 4.355–4.826× (mean 4.626×) | lower endpoints 3.581–4.744; upper endpoints 4.655–5.269 | 100% both routes | **PASS 9/9** |

Accuracy was exactly 100% for marker and MLP in every program × seed × Q cell. Paired cluster-bootstrap accuracy differences (MLP minus marker) were 0 pp with 95% CI [0, 0] pp in all cells. The nine speed cells at Q=8 all fail the 2× requirement. At Q=32 all nine point ratios are below 2×; three intervals cross 2×, while six remain below it, so the family fails the registered all-nine criterion.

The route artifacts were 498 bytes for each extracted marker table and 24,998 bytes for each frozen 5,569-parameter MLP checkpoint. Across all confirmation workers, marker peak RSS was 18,688–45,568 KiB, versus 232,996–233,824 KiB for MLP. Both resource criteria pass at every Q. Marker-only memory workers imported neither Torch nor NumPy. Energy was not measured.

## Cost accounting and conditions

Each graph had 62 entities and 132 unique directed base-relation edges. Q was balanced across relations 4–7 and TRUE/FALSE labels. Each program/Q split had 600 clusters. The timed request was batch size one and included JSON parsing, graph indexing, marker closure plus answer materialization, or MLP path-feature generation, model execution, and answers. Each graph received three alternating-order timing repeats; separate warmup calls were excluded. Artifact load time and file bytes were reported separately. The MLP training and teacher-to-table extraction were inherited R68 offline costs; R69 did no new fitting.

The host was AMD EPYC 9V74 with five visible CPUs, Python 3.12.14, NumPy 2.3.5, PyTorch 2.6.0+cpu, FP32, one Torch thread. CPU frequency/governor were unavailable. A single CPU backend cannot establish a hardware-independent speed advantage.

## Integrity and reproducibility

- All 12 development and 12 confirmation program × Q data audits PASS with zero errors; every confirmation split was committed before scoring.
- All 12 frozen development adequacy gates PASS. Development timing is descriptive and did not select Q values or alter thresholds.
- All 12 confirmation prediction replays and bootstrap replays PASS with zero mismatches.
- All 72 route × seed × program × Q isolated-memory workers processed their full 600-cluster split; all marker artifact/RSS/import checks pass.
- The family adjudicator reports `MIXED`, with Q=128 as the lowest passing level. Overall project status remains ACTIVE.
- Raw per-seed prediction JSONL, per-cluster timing samples, bootstrap summaries, memory worker outputs, audits, manifests, failed setup/replay attempts, environment records, and SHA256 inventories are preserved in this result tree.

Reproduction instructions: [R69 execution record](../../research/R69_EXECUTION.md); frozen source hashes: [manifest](../../research/R69_SOURCE_SHA256SUMS.txt); protocol: [preregistration](../../research/R69_QUERY_DENSITY_H3_PREREGISTRATION.md). Confirmation cell reports are under `confirmation/evaluation/program_{6713,6733,6761}_q{8,32,128,256}/`; family decision is `confirmation/family_adjudication.json`.

## Interpretation and next research

R69 isolates the query-density effect for fixed known programs: the eight-query negative result continues at Q=32, but closure amortization clears the 2× speed bar at Q=128 and Q=256 with large artifact and RSS advantages. The transition region is only bracketed between Q=32 and Q=128; no unregistered threshold between them is claimed. Q=256 improves mean speed further, though its broadest per-cell intervals still remain above the 2× lower-bound threshold.

The next H3 replication should use new program seeds, independently train/extract the corresponding artifacts, and preserve Q=128/256 as registered workloads. This will test whether the condition carries across program variation rather than only across graphs for the same R68 programs. In parallel, advance the FAUSTUS semantic-inference line only after a primary-source, rights, and task-provenance review. H1, H2, new-program transfer, and historical-cause claims remain separate.
