# R147 multiple panels — FAIL on direct recovery

[Plan](../../research/R147.md), frozen runner 8f1b0f7. Synthetic development, 256 new canonical languages per seed. All six fits used 2560 Adam steps. A selects the first minimum mismatch. B and D emit a table directly using one and eight panels respectively. C and E use the corresponding output to resolve minimum-loss ties.

|Seed|A|B|C|D|E|Length-64 agreement B to D|
|---|---:|---:|---:|---:|---:|---|
|14701|79|0|80|0|84|53.99% to 59.16%|
|14702|81|0|81|0|82|52.77% to 62.48%|
|14703|64|0|63|0|62|56.22% to 61.69%|

Every D minus B paired interval is [−1.698, +1.698] pp, below the registered +2 pp target at its upper endpoint. Zero exact recoveries does not imply zero information. Valid tables rose from 469 to 477 of 768 and length-64 agreement improved in all blocks. E gained 53 and lost 49 versus C. It also gained 53 and lost 49 versus A, with intervals crossing zero in every block. Retain A for this task.

## What transferred

Post hoc transfer.json checks literal 12-slot matches. On the original training panels B matched 4060–4083 of 4096, D only 3–5. On fresh panels of the same languages (seed base 14790000) both matched zero. More varied inputs at fixed updates reduced repeated exposure to each panel. Underfitting remains plausible.

In prior.json a constant control chooses each slot's most common training value, resolving ties by smallest value. This diagnoses marginal prediction only. D predicted acceptance bits at 56.5–58.2% versus 49.0–52.7% for the constant. Transition destinations reached only 38.6–40.6% versus 44.1–45.5%. The slot averages include canonical numbering effects. Next separate transition and acceptance errors by swapping one component at a time with gold and with a matched unrelated component. Do not treat gold as deployable.

## Cost and replay

Generation took 0.385 s for the first panel and 2.436 s for all eight plus 0.018 s for labels. Shared catalog and table through R128 exclusions took 3.658 s. Fit times were 9.57–10.53 s for one panel and 9.41–11.19 s for eight. Per-block median acquisition, validated decoding and execution of 64 strings combined ranged from 449–460 µs for A, 409–413 B, 667–708 C, 385–398 D and 650–692 E. Peak process RSS 317344 KiB includes all panels and both models. No arm-specific memory or energy inference. Xeon Platinum 8573C, uncontrolled clock, single thread, float32 MLP, integer DFA, batch one evaluation, rotated single measurements. Python 3.12.14, NumPy 2.3.5, sklearn 1.8.0.

Dense audit checked splits, observations, six NPZ forward passes across their respective blocks, all 3840 routes, tie selection, equivalence and outputs. R144 file conventions, with contrasts ordered gains, losses, difference and bounds. Agreement uses all length-64 inputs via product counting. Prior results required.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python experiments/faustus_minimal/dfa_reconstruction/r147.py /tmp/new147
python scripts/check_r147.py /tmp/new147
python scripts/r147_transfer.py /tmp/new147
python scripts/r147_prior.py /tmp/new147
```
