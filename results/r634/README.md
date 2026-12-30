# R634–636 | Moving from authored phrases to external sentences

[R634 plan](../../research/R634.md) · [R635 ablation](../../research/R635.md) · [R636 benchmark](../../research/R636.md) · [Deployment records](../r636/report.json)

**Keep the directly supervised sparse baseline.** With 144 labels it had the best point estimate and needed no teacher during construction or deployment. No method cleared the accuracy uncertainty gate. The small MiniLM teacher itself lost on some metrics. This reused pilot cannot establish general replacement of a strong teacher.

## Data boundary

[Han et al., FewRel, EMNLP 2018](https://aclanthology.org/D18-1514/), [train file at the R24 revision](https://raw.githubusercontent.com/thunlp/FewRel/278a2315d2138810a379cd8d5718914dc56e2582/data/train_wiki.json), CC BY-SA 4.0 per the R24 manifest. Preserve the original dataset terms. Only source IDs, numeric predictions, timing and derived metrics are archived. No text, model weights or embedding dump included. R22–25 collectively used all available training IDs for these predicates. This is exploratory reuse of R25 train and evaluation IDs, excluding overlapping entities, identical normalized sentences and repeated replaced strings within this study. No near-duplicate or pretraining exclusion guarantee. The public validation and hidden test remain closed.

We drew 48 training and 24 evaluation sentences per predicate. Source head and tail become Alice and Bob irrespective of label. P22 is father and P527 is has part, inverse to R61 parent and part respectively. P131 is location in an administrative entity. We compare coarse relation categories without learning role reversal. P108 employment is unavailable. No entity detection credit is claimed.

External text and labels are real. Downstream paths are artificial. Each of 12 six-sentence blocks supplies all three two-relation subsets of four sentences, plus the full block. We use R632's exact expected balanced answer score over depths two through four, replacing six with four keys for subsets. Repeated keys count toward only one block for uncertainty. These are not linked Wikipedia paths or raw sentence accuracy.

## Results

| Method | Correct sentences / 72 | Two-relation path % | Three-relation path % |
|---|---:|---:|---:|
| R61 raw | 48 | 69.50 | 67.13 |
| R631 synthetic calibration | 50 | 69.72 | 67.80 |
| Force all four | 42 | 53.38 | 60.16 |
| Supply correct active set | 51 | 80.87 | 68.13 |
| FewRel fit on four log scores | 52 | 72.47 | 70.72 |
| Sparse student of R61 | 44 | 65.76 | 60.82 |
| Sparse MLP | 57 | 78.74 | 77.56 |
| Supervised TF-IDF logistic | 62 | 84.74 | 83.19 |
| R635 MiniLM embedding logistic | 58 | 83.19 | 82.61 |
| Sparse student of R635 | 61 | 83.03 | 81.30 |

**R634 FAIL.** Synthetic calibration lost 15.02 points against supervised TF-IDF (95% paired interval −25.83 to −4.21). This comparison includes a difference in label access. With two relations absent, four mandatory labels in four slots force at least two mistakes. Even perfect predictions on both other slots yield at most 54.86% under this metric (substitute p = 1/2 into the R632 formula). Providing the true active set is diagnostic only.

**R635 UNCERTAIN.** Training the same linear classifier on 384 frozen coordinates rather than four log scores gained 10.72 points (0.10 to 21.34). The lower limit missed the prespecified two-point threshold. All 216 embeddings replayed the original head probabilities within tolerance. Regularization and feature scaling also change. The new sparse student used hard predictions on the same 144 training examples. There is no unlabeled-data expansion. R634 and R635 summary pairs give path accuracy then sentence successes, with each sentence counted twice in the two-class subsets. More correct sentences can coexist with worse paths because errors cluster differently across blocks.

## R636 | Warm CPU deployment

| Model | Median ms per six inputs (range) | Paired speed ratio (95% interval) | Payload bytes | Max RSS KiB |
|---|---:|---:|---:|---:|
| R635 embedding teacher | 279.02 (231.93–471.97) | 1 | 23,534,855 | 233,060 |
| Distilled sparse | 2.96 (2.31–42.05) | 91.89 (84.94–98.84) | 953,514 | 126,964 |
| Direct sparse | 3.14 (2.32–8.85) | 85.55 (73.82–97.28) | 953,514 | 126,960 |

**Both UNCERTAIN.** The student lost 1.30 points (−12.86 to +10.26) and direct sparse gained 0.59 (−11.79 to +12.96) on the three-class path score. Intervals use 12 paired blocks. Speeds average block ratios of three-run median times. Timing uses supplied token spans through replacement, encoding, classification, edge creation and 24 positive synthetic cyclic-chain questions. Quality separately weights mutations and depths 2–4. Timing excludes file reads, loading, warmup, query creation and checks. Median initialization was 2.31 s teacher, 1.69 s student and 1.39 s direct after common imports. RSS includes interpreter and libraries. Serialized sizes include the model directory for the teacher and fitted vocabulary for sparse models. Sparse processes asserted ONNX was absent. Backend overhead, batching and training access preclude claims of intrinsic advantage. The first report check ran before the last workers finished and found an empty in-progress JSON. After completion all nine records passed without replacing any run.

R634 vectorization and supervised logistic fit took 72.1 and 70.3 ms. R635 training input encoding took 7.50 s, teacher fit 9.08 ms and sparse student fit 123 ms plus vectorization and label prediction. Single measurements exclude upstream pretraining, data authoring and annotation. Full stage ns are in report files. Given a labeled pool, no demonstrated reason to pay for this distillation. Next test the sparse advantage on a fresh source with a stronger teacher and more independent blocks, retaining hard negatives and separating endpoint detection.

## Reproduction

Intel Xeon Platinum 8573C CPU 2, uncontrolled clock, one thread, CPython 3.12.14, SciPy 1.17.0 and [R18 dependencies](../../experiments/r18_minilm_h1/requirements.txt). Quantized ONNX CPU, truncation 128, float32 pooled vectors, float64 TF-IDF. Teacher train batches 16, evaluation batches six. Use full Git history for the R25 split at 276ca291. See [R621](../r621/README.md) for the pinned model. The first check requires only repository records. Use fresh local paths for derived data. Directories under /tmp are private working data, not publication artifacts.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1
python scripts/check_r636.py results/r636
curl -fsSL https://raw.githubusercontent.com/thunlp/FewRel/278a2315d2138810a379cd8d5718914dc56e2582/data/train_wiki.json -o /tmp/fewrel634.json
taskset -c 2 python scripts/r634.py /tmp/fewrel634.json /tmp/r621model results/new634
taskset -c 2 python scripts/evaluate_r634.py /tmp/fewrel634.json results/new634
python scripts/evaluate_r634.py /tmp/fewrel634.json results/r634
taskset -c 2 python scripts/r635.py /tmp/fewrel634.json /tmp/r621model /tmp/fresh635.npz
python scripts/evaluate_r635.py /tmp/fewrel634.json /tmp/fresh635.npz results/r635/report.json
python scripts/r636.py prepare /tmp/fewrel634.json /tmp/fresh635.npz /tmp/fresh636
bash scripts/run_r636.sh /tmp/fresh636 /tmp/r621model results/new636
python scripts/check_r636.py results/new636
```

R635 uses archived R634 scores as a verification target and R636 uses archived R635 predictions. New timings need not match. The original machine-readable records keep all per-block predictions and timings.
