# R809–810 | Switching is useful, categorical prediction lost time

On mixed starts, interpolate CPU costs from the three classical executors if timing data are available and demand is high. With no calibration budget, indexed reverse remains a useful default. Do not route mixed inputs by the first marker. These are synthetic Boolean Table 3 probes over supplied graphs. Only the routing table is generated. The recognizer, semantic knowledge and executors are supplied.

## Paired comparisons

Mean µs per cold workload, including feature extraction, dispatch, acquisition, temporary indexes and ordered Boolean reads.

Panel | Selected forward | Indexed reverse | Indexed forward | Count | Single | Sum | Average | Linear | Assisted | Direct
---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:
[R809 homogeneous](summary.json) |118.75|99.43|118.35|97.55|80.11|—|—|80.80|81.16|83.19
[R810 mixed](../r810/summary.json) |140.93|113.34|135.75|—|127.17|110.97|115.35|104.98|105.18|107.44

* [R809](../../research/R809.md) 0ce65bd3 **FAIL**. Direct / best competitor 1.038 (95% interval 1.016–1.071). Linear and assisted chose identical actions. A first-marker threshold was fastest here because all markers came from the same degree group.
* [R810](../../research/R810.md) 28acd6c7 **FAIL**. Ratio 1.023 (1.015–1.039). Both tests required at least 5% savings. All 6144 order comparisons matched expectations. Reversing insertion order changed every single-marker choice and none of the sum, average or generated decisions.

Switching opportunities existed. In hindsight selected, reverse and indexed forward minimized mean fixed time in 16/14/2 slots for R809 and 11/19/2 for R810. Taking these minima gives 78.73 and 102.24 µs before dispatch. They use test outcomes and are optimistically biased. On both panels direct agreed with interpolation in 28 of 32 slots and chose a slower fixed-arm mean in the other four. R810 projected means were 102.35 µs linear and 104.55 direct. This comparison substitutes measured fixed-arm times at the same slots. It does not measure dispatch overhead independently. Predicting only winners discards the margin between alternatives. The data do not establish that as the sole cause.

## Training and checks

Replayed R808's model audit exactly. R809 uses R804 fixed-arm medians at 2 and 8 origins. R810 adds R806 half-hub mixtures, weighting both insertion orders equally. Per task, pool target groups and seeds. Test at 3 and 6 origins using degree 14 or 18, low and high target groups and prefixes of 1, 3, 6 and 24 questions. R809 uses homogeneous origins. R810 has one hub or one low-degree origin with order alternated by seed. Different test distributions and training sets preclude a between-panel causal effect estimate.

Each output is four discrete actions. Linear interpolates mean costs, assisted predicts costs normalized by training grand mean, direct predicts one-hot winning actions. The last two share random tanh features with a ridge readout under the registered settings. Average predictions over feature seeds 11/22/33 before decoding. Maximum absolute normal-equation residual below 1e-13 in both panels. This checks numerical solution only. Changing the estimator prevents isolating the effect of R808 nonconvergence. Construction is offline. Execution reads discrete tables. All timed answers matched stock, independent path-language replay and table reconstruction passed. R809 summary replayed byte-identically after extracting the shared builder.

## Costs and limits

Median table construction µs over five runs for linear / assisted / direct were 128/698/358 and 133/483/320 respectively, excluding shared load and validation. [R810 exploratory accounting](../r810/cost.json) compares linear against fixed reverse. Saving 8.35 µs per workload (paired seed 95% interval 4.88–11.90, unadjusted after comparison). Break-even is setup time divided by positive mean savings rounded up to whole workloads. Charge median load plus linear build and joint schema check measured together (15.95 ms proxy). Reusing historical measurements gives about 1910 calls. Charging 4.863 s of historical candidate timing as well gives about 584038 calls. At 10000 calls the estimates are +0.068 s and −4.796 s respectively. These scenarios assume unchanged graph mix and clock conditions with one build. Recalibration repeats its charge. They omit fixture preparation, independent validation and human costs, so they are not guaranteed payback. No peak RAM, power, natural semantic data or teacher comparison. H1/H2/H3 remain NOT_RUN in these studies. Next test whether hardware or graph-size shift erases the small calibrated gain.

## Reproduce

CPython 3.12.14, requirements.txt scientific packages, CPU 2 AMD EPYC 9V74, uncontrolled frequency and host load, integer marker execution, float64 training, batch one graph. Raw ns and construction details alongside each summary. Five shuffled repeats with GC off during timed calls, mean of workload medians. Each panel covers 1024 workload prefixes clustered by 16 seeds (80901–80916 or 81001–81016). Resample whole paired seeds 10000 times, recomputing comparator minimum. Keep archived R804 and R806 timings fixed. Cost script reads published R810 data.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
for i in 809 810; do
  mkdir "$D/$i"
  taskset -c 2 python scripts/r$i.py "$D/$i"
  python scripts/check_r$i.py "$D/$i"
done
python scripts/cost_r810.py
```
