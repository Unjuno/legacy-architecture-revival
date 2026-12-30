# How many feedback rounds are worth buying?

[R731–732 protocol](../../research/R731.md) · [policies](policies.json) · [exact expectations](report.json) · [local timing](../r732/report.json)

We held the label budget at eight. Each schedule starts with the same four R728 probes. Within a batch the R729 greedy builder sums next-answer utility over as-yet unobserved continuations. A new batch may depend only on completed rounds. The one- and five-round trees matched the frozen R729 trees exactly. Integer path counting and independent forward propagation agreed for all 36 schedule and error settings.

|Batch sizes|Symmetric recovery|Asymmetric recovery|Local µs per acquisition|Packed payload in bytes|
|---|---:|---:|---:|---:|
|8|43.12%|44.34%|13.27|520|
|4+4|44.34%|47.21%|12.98|580|
|4+2+2|43.14%|47.07%|13.06|676|
|4+1+1+1+1|42.89%|47.25%|13.18|756|

## R731 | Exact expectations, both gates PASS

At each of three arithmetic means (20%, 25%, 30%), compare equal miss and alarm rates to both orientations of a 30-point gap. Average cells equally. The five-round advantage over fixed rose from −0.23 to +2.91 points, a 3.14-point contrast. Two rounds lost 0.038 points on average versus five under asymmetry. This masks reversals. At 5% miss and 35% alarm two rounds gained 1.40 points, while at 35% miss and 5% alarm they lost 1.92 points. Neither average is a per-regime guarantee. Matching the arithmetic mean does not fix the number of actual corruptions. The greedy objective does not guarantee monotone improvement with additional feedback.

The exact report lists schedules in table order and cells by ascending mean, then ascending miss rate. Gain and loss are rational fractions of one. This finite analysis follows R730 and does not test new grammars.

## R732 | Warm local timing FAIL

Across 4500 new trials the two-round mean was 1.50% lower than five rounds. All five seed ratios (0.982–0.989) exceeded the 0.90 limit. The service generates each label with the original synthetic executor on a five-marker bag. A batch groups calls but still processes each bag serially. All leaves and decoded keys matched one-bit replay. All 256 histories per schedule were checked for unavailable-answer dependence.

For an assumed additional serial wait L in microseconds per round, predicted total is measured local time plus round count times L. Five rounds therefore cost about 0.20 + 3L microseconds more than two under this additive model. No network latency was measured. Packed payload counts one byte per probe ID and two per terminal tie mask, excluding the common bag catalog, decoder and Python overhead. Construction was timed separately once (shared 4.81 ms, then 18.00, 4.35, 4.87 and 4.21 ms in table order). The first schedule ran first and these single timings are descriptive. Batch conversion times are stored in each seed file.

For equal weighting on this grid, prefer two rounds when feedback is available. Next compare a two-round policy optimized for terminal recovery against this greedy policy at equal search cost. No strong teacher, peak RAM or general semantic comparison here.

## Reproduction

R731 generation 8bfe2812, R732 4cff27ed. AMD EPYC 9V74 CPU 2, uncontrolled clock, single thread, CPython 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0 imported by existing modules. Integer likelihood counts, exact rational expectations and binary64 summaries. Seeds 73201–5, 100 trials per cell per seed, four rotated repetitions, median per trial then mean. Includes batch issuance through rule compilation. Excludes subsequent application, setup and sampling. R732 reads committed R731 policies. A legacy replay initially compared Python tuples with JSON lists. Normalizing the checker output to lists restored exact agreement without changing R729 archives.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
mkdir "$D/731" "$D/732"
taskset -c 2 python scripts/r731.py "$D/731"
taskset -c 2 python scripts/r732.py "$D/732"
python scripts/check_r732.py "$D/732"
python scripts/check_r729.py results/r729
python scripts/r731.py results/r731 --check
python scripts/check_r732.py results/r732
```
