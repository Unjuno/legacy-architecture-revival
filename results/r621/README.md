# R621–623 | When can a relation teacher be removed?

[R61 baseline](../r61_faustus_transfer_20261205_r1/README.md) · [R621](../../research/R621.md) · [R622](../../research/R622.md) · [R623](../../research/R623.md) · [FAUSTUS scope](../../research/FAUSTUS_IMPLEMENTATION_EVIDENCE_MATRIX.md)

**Exploratory synthetic transfer.** Use the frozen R61 all-MiniLM-L6-v2 quantized encoder and seed 17 logistic head. R61 supplies directed entity endpoints and typed queries. Only relation extraction is learned. No parsing or direction discovery is credited to the table. The original R61 H2 development failure stands. No confirmation rows or templates 8–11 are scored. These pilots use a known finite inventory and new entity instances. They cannot establish open-domain reasoning, historical causes or general teacher replacement.

## Reproduction finding

All seven pinned artifacts matched the R18 manifest. Encoding the 3,608 archived development facts separately disagreed with 20 saved labels per head. R61 encoded train and development in one sequence of batches of 32. Restoring the last 11 training facts as a prefix restored all labels for heads 17, 23 and 41. This is a batch-sensitivity observation. Padding and quantization effects were not individually identified. R621 intentionally benchmarks one story per call.

## R621 | Registration is the boundary

The teacher labeled 128 independent synthetic facts (16 per development wording). Replace supplied head and tail with role placeholders, then take the most frequent teacher label per key. Each new story has two to four hops, four to eight facts and two queries. The negative retains both endpoints and changes one required relation. An unseen key produces no edge, which gives false on both queries if all edges are missing. Identical graphs are rendered a second time with eight new phrases. The inventory and coverage control use the same number of phrases. Names are fresh. Each split has 240 stories and 480 queries.

| Extractor | Recurring answer % | New answer % | Recurring ms/story | New ms/story |
|---|---:|---:|---:|---:|
| MiniLM teacher | 98.33 | 98.96 | 279.140 | 278.486 |
| Teacher vote table | 100 | 50 | 0.020 | 0.008 |
| Table plus nearest trigrams | 100 | 59.79 | 0.014 | 0.207 |
| Author-label table | 100 | 50 | 0.010 | 0.007 |
| Archived direct sparse | 71.46 | 54.38 | 4.255 | 4.218 |
| Archived soft student | 70.83 | 55.83 | 2.478 | 2.605 |

The recurring pilot **PASS** is conditional on exact wording coverage. Teacher minus table accuracy was −1.67 pp [−3.33, −0.006]. At new wordings **FAIL**, loss 48.96 pp [47.71, 50.21]. Teacher fact accuracy was 98.85% and 99.19%. Table fact accuracy was 100% and zero. The apparent 50% on novel queries is entirely negative answers. The author table was byte-identical. The archived students lack the extra unlabeled inventory. R623 matches this information.

R621 charges encoding, classification, conversion to edge labels and the original path executor. Mean recurring conversion and execution after classification took about 0.034 ms for the teacher. Persisted inference payloads were 23,525,583 bytes (ONNX, tokenizer and head) versus 373 bytes (JSON). Median-like stability is not assumed for microsecond measurements. Table and author times differ despite identical content. Peak process RSS was 260,412 versus 153,928 KiB. All benchmark workers imported the same numerical stack and loaded generated cases. RSS includes that overhead. CPU 0, one thread, story batch one, variable facts, uint8 quantized ONNX CPU, float32 pooled embeddings. Reference replay on another CPU overlapped this run. Absolute speeds are backend-specific. The archived t intervals on fractional savings can extend slightly above one, an approximation artifact.

Offline preparation took 3.419 s for loading and warmup, 7.828 s for 128 labels and 0.913 ms to compile and write. At the observed recurring mean difference, charging this entire cost against a resident teacher takes about 41 stories to amortize. This excludes upstream training and authoring and assumes stable coverage. There is no quality-matched break-even for novel forms. The separate standard-library executor reproduced every archived table decision and answer without numerical packages or model weights. Its performance was not substituted for the measured executor.

## R622 | New frames supplied before use

[Records](../r622/report.json). Reuse the R621 novel graphs as a diagnostic after supplying the eight unlabeled wordings. One synthetic nonce pair per form recovered all eight labels on all 12 seeds. The fixed Alice/Bob probe also passed on this finite set. Four votes did not improve exactness. Every registered table gave 100% answer accuracy, the same as one correct author label per form. No registration gave 50%, rotating labels gave 49.58%. An eight-form nonce batch averaged 0.520 s versus 2.051 s for four batches with the model resident. R622 ran on CPU 2 concurrently with other workers. Neither the fixed probe nor repeated graphs constitute independent confirmation. This experiment grants additional information and does not rescue R621 novel performance.

## R623 | Matched lightweight neural control

[Records](../r623/report.json). A 16-hidden-unit ReLU MLP on 171 TF-IDF character trigrams trained on the same eight teacher labels. Direct inference averaged 815 µs per recurring story, the table 8.5 µs and precompiling the MLP's own decisions 9.2 µs, all with 100% answers. The table passed against uncompiled inference with paired savings 98.86% [98.69, 99.02]. **Compilation also works for the MLP.** With fallback, the compiled MLP preserved its direct labels and 53.75% novel answer accuracy at 714 µs versus 705 µs direct. The exact table gave 50%. These are per-story medians over three randomized rounds averaged across 12 seeds on CPU 2. Representation, vectorizer overhead and reuse matter. No intrinsic advantage over an equally compiled neural model follows.

## Integrity and replay

The original worker reused filenames for two generated banks and the corresponding result rows. R621 validation caught the collision and the first R623 fit failed before producing a row. Both banks were rebuilt from recorded votes or support labels as frames.json and author_frames.json. Their SHA-256 values exactly matched the pre-overwrite worker hashes. The code now separates these files. No timing or prediction row was replaced. Archived file keys in worker metadata retain the original names.

Use a clean environment with R18 requirements, Python and package versions in meta.json. Use fresh paths for collection. The model directory is external and replay checks every artifact. Existing records can be checked by substituting results/r621, results/r622 and results/r623 for the fresh paths. The R621 and R623 checks recompute answer logic and summary statistics. R622 replays votes. New timing requires fresh collection.

```sh
python -m pip install -r experiments/r18_minilm_h1/requirements.txt
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 RAYON_NUM_THREADS=1
python scripts/replay_r621.py /tmp/r621model standalone
python scripts/replay_r621.py /tmp/r621model
python scripts/r621.py results/new621 /tmp/r621model
python scripts/check_r621.py results/new621
python -S scripts/verify_r621_runtime.py results/new621
taskset -c 2 python scripts/r622.py results/new622 /tmp/r621model
python scripts/r622.py results/new622 /tmp/r621model check
taskset -c 2 python scripts/r623.py results/new623 results/new621
python scripts/r623.py results/new623 results/new621 check
```

R621 arm JSON records contain model hashes, peak RSS, load ns and story-level labels, answers, encoding and total ns. R622 stores labels and teacher/compile ns per round. R623 records labels, answers and three ns timings per arm. Reports include raw time minima, medians and maxima where timed online. Accuracy intervals condition on fixed wording inventories. Next use an independently authored inventory and vary coverage prospectively with a direct human-rule baseline and an equally cached teacher. Include endpoint extraction before making any unrestricted text claim.
