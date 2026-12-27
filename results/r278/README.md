# R278 · Wider selection sacrifices observation fit

**H06 FAIL for both registered variants.** Relative to a single table
compiled from R250 weighted voting, unrestricted ridge selection lost
18.590 pp [−19.402, −17.775]. Subtracting one score unit per mismatch
reduced the loss to 0.215 pp [−0.361, −0.095]. Both fell short of
the required +0.1 pp gain on new five-state synthetic tasks. H1–3
NOT_RUN. The comparator is the compiled approximation to the vote.

|Output|Uniform length-70 accuracy %|Exact /1536|Mean build ms|
|---|---:|---:|---:|
|First minimum|99.717|1474|7.786|
|R250 compiled|99.711|1472|7.942|
|Ridge on ties|99.670|1473|7.784|
|Ridge unrestricted|81.121|41|7.888|
|Ridge with penalty|99.496|1449|7.881|
|Ridge direct generation|57.683|0|7.856|

Without the penalty the selector chose above-minimum loss 1487 times.
With it, only 35 decisions departed from tie-only selection. On those
35 tasks accuracy improved twice, worsened 31 times and stayed equal
twice ([post hoc changes](switch.jsonl)). The exact best-of-16
diagnostic allows +0.174 pp over compilation on this sample, with
improvement possible on 45 tasks. Wider selection offers room, but
structural coordinate scores poorly predict functional agreement.
Keep first minimum for general use. Its small point advantage over
compilation varies in sign across seeds. Next test a selector trained
on candidate disagreement and functional accuracy instead of individual
transition coordinates, using independent training targets only.

## Costs and checks

All arms share R277 adaptive acquisition, including classical search
for the direct generator. The common 7.773 ms includes index and
library setup divided over 1536 tasks. Add 344.25 ms once to each
standalone learned pipeline for fitting on archived R273 and R276 data
(0.224 ms/task here). Original acquisition costs are separate in those
reports. No learned route beats first minimum in mean construction
after that charge. All deploy the same 11-byte format. Timing includes
validation, excludes logging, source compilation and audit, and has
a shared outlier above 337 ms retained. Compilation runs first,
remaining arms rotate. Batch one, pinned CPU, uncontrolled clock,
NumPy FP64 and GCC -O3 AVX2 POPCNT integer acquisition. No serving,
energy or peak comparison.

[Protocol 4d949bd](../../research/R278.md) · [host](meta.json) ·
[raw](runs.jsonl) · [weights](weights.npy) · [summary](summary.json).
Runner dec9995 stopped before training on an undefined exclusion
variable. Fix 8755d39 limits exclusions to evaluation. Weights matched
R277 byte for byte. Scalar replay checked all evidence, final losses,
compiled tables and learned choices on 1536 tasks. The R277 audit
also passed again. Product counts cover every binary length-70 input.
Intervals use 20000 paired task resamples within three seeds, 97.5%
central coverage per contrast, conditional on one frozen fit. Summary
reproduced byte for byte.

```bash
bash scripts/replay_r278.sh /tmp/new-r278
cmp results/r277/weights.npy /tmp/new-r278/weights.npy
python scripts/r278_switch.py /tmp/new-r278 > /tmp/new-r278/switch.jsonl
```

Use a fresh path, assertions enabled. Append --classical to the shell
command alone to omit fitting and all learned readouts.
