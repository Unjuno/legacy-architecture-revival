# Choosing the search budget before measuring recovery

[R741 protocol](../../research/R741.md) · [selection](selection.json) · [independent runs](report.json) · [R742 protocol](../../research/R742.md) · [slack audit](../r742/report.json)

After [R739](../r739/README.md), we tested whether it pays to score more independent candidates or spend time discouraging similar probes. We kept the same 4+4 question schedule, R737 training records, terminal scorer and compiled rule executor. The budget is for building a policy. It does not bound label service or graph execution time.

## R741 | Median selection does not reliably enforce the cap

Select the largest affordable count from 12 measured sizes by time alone. The table uses training charged over 1000 independent builds and the historical 7.651 ms cap. Each row aggregates 25 fresh proposal streams. Overruns count streams whose median of three builds, plus the training allocation, exceeded the cap.

|Sampler|Candidates per prefix|Recovery|Median ms|Overruns|
|---|---:|---:|---:|---:|
|Balance|96–236|52.01%|7.36|9|
|Learned|128–192|52.24%|7.42|9|
|Balance with diversity|16–64|51.49%|7.17|7|
|Learned with diversity|32–64|51.96%|7.51|12|

Independent sampling gained 0.52 points for balance (descriptive 95% interval 0.47–0.57). **UNCERTAIN** because gains and time compliance varied by fit. With learned weights the gain was 0.27 points (0.24–0.30), **FAIL** for the required half point in every fit. Independent learned versus independent balance gained 0.23 points descriptively. The cap was imposed during profiling. The realized comparisons do not establish equal time at deployment. With training fully charged neither learned variant fit even at one candidate. Only profile counts were selected for reuse of 1 and 100 builds.

## R742 | Reserve 20% during selection

Apply the 80% threshold to the original R741 timing profiles. Keep the full cap for scoring compliance. Rebuild both count choices on the same 50 new streams per method. These are separate runs from R741.

|Independent sampler|Original → reserved counts|Median ms|Overruns / 50|Exact recovery|
|---|---:|---:|---:|---:|
|Balance|96–236 → 64–128|7.16 → 5.86|15 → 1|52.03% → 51.89%|
|Learned|128–192 → 64–96|7.08 → 5.69|11 → 2|52.23% → 52.05%|

Both **PASS** the pilot thresholds of at most five overruns and at most half a point of mean loss. Balance removed 15 overruns and introduced one. Learned removed ten and introduced one. The mean losses were 0.145 and 0.177 points. Prefer the reserved menu for this workload when overruns matter. The learned advantage is small and needs training reuse. These measurements do not guarantee a deadline on another machine. Next test whether a fixed number of independently scored tuples transfers to a different rule grammar before investing further in sampler tuning.

## Reproduction

Generation dac6522b and aaa0a0ca. AMD EPYC 9V74 CPU 2, uncontrolled clock, single thread, CPython 3.12.14, NumPy 2.3.5 integer scores and binary64 sampling, scikit-learn 1.8.0 imported through prior modules. R741 profiles 74101–5, fresh draws 74201–25. R742 uses committed R741 profiles and draws 74301–50. Both cycle fits 73701–5. Three rotated builds per configuration including preparation, proposal, selection and compilation. Excludes profile search expense from per-build cap, startup, archived input loading and evaluation. Training charges use recorded fit costs. Reuse means distinct policy searches sharing one proposal model, not repeated execution of a single table.

Checkers reconstruct proposals and masks and enumerate recovery on R739's 25 synthetic rate pairs. R741 also reconstructs training counts and verifies selections. R741 array order follows its table above. R742 summary arrays use reserved then original order. Intervals condition on fixed fits and grid. New timings can select different menus.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
mkdir "$D/741" "$D/742"
taskset -c 2 python scripts/r741.py "$D/741"
python scripts/check_r741.py "$D/741"
taskset -c 2 python scripts/r742.py "$D/742"
python scripts/check_r742.py "$D/742"
python scripts/check_r739.py results/r739
python scripts/check_r741.py results/r741
python scripts/check_r742.py results/r742
```
