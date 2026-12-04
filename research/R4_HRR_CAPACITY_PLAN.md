# R4b HRR codebook dimension and superposition capacity

Status: preregistered 2026-12-04, before generation of this study's records. This is a project-generated mechanism/capacity diagnostic, not H1, H2, or H3 and not a historical-causation test.

## Question and hypotheses

**H:** At fixed vocabulary (16 entities, 4 relations) and one-hop key/value retrieval, increasing HRR dimension improves exact retrieval under superposition, while increasing facts per memory reduces it. This directional capacity pattern should reproduce over independent codebook seeds.

**T:** Generate 300 independent episodes for each fact count in `{1,2,4,8,16,32}` from a fixed episode seed. Evaluate circular-convolution HRR at dimensions `{128,256,512,1024,2048}` under codebook seeds `{17,23,29}`. Each episode contributes up to four stored-key queries. There is no train/validation/test split because this is a fully synthetic mechanism characterization; no model selection or learned parameter fitting is performed.

**D:** Report episode-weighted exact query accuracy and episode-bootstrap 95% confidence intervals for each dimension × fact-count cell, plus per-seed values. Directional diagnostic is supported if, at each seed, mean accuracy over fact counts 16 and 32 is nondecreasing across the five dimensions and mean accuracy at dimension 1024 is nonincreasing across fact counts 1 through 32. These monotonicity checks are descriptive diagnostics, not a pass condition for architecture superiority. Any failure is reported as observed, not tuned away.

**C:** Finite codebook collisions, the random entity/relation codebooks, query sampling, and non-monotonic finite-sample variation may affect results. Fixed vocabularies make this closed-world; accuracy does not imply unseen-symbol generalization. The Python/NumPy FFT implementation and CPU affect latency.

**U:** One task generator, one vocabulary size, one HRR formulation, one query type, no contemporary model comparator, no energy measurement. No result in this study establishes the historical cause of HRR's performance or any deployment advantage.

## Measurements and execution

Record exact answer accuracy by dimension, fact count and seed; episode-bootstrap intervals; complete episode-build plus query latency; throughput; persistent codebook bytes; episodic memory vector bytes; Python/library/backend/hardware/thread details; source/data hashes. Timing uses single-threaded CPU, a discarded warmup, and repeated full passes over archived episodes. This measures a controlled software path, not architecture-independent hardware efficiency.

Freeze code and this plan in a Git commit before generation. Preserve generated episodes and predictions, per-cell outputs, environment, raw timing, summary and SHA-256 manifest under a new dated `results/hrr_capacity_*` directory. Never overwrite the earlier R4 NOT_RUN or validation-only tuning archives.

## Resource audit amendment (2026-12-04)

The first completed run measured per-query full memory-construction/retrieval latency and stored codebook/vector sizes, but did not capture process peak RSS. This omission was found during archive review, after seeing the accuracy curve. The unchanged deterministic protocol is rerun under a new output directory solely to add whole-run peak RSS. The run will also verify that generated episode and prediction hashes match the initial archive. The initial run remains immutable. Peak RSS includes the experiment process's retained episode/prediction objects, so it is a conservative whole-pipeline maximum rather than isolated HRR working-set memory.
