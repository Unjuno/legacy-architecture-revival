# R228 · Native acquisition on new tasks

[Registration 30bddc5](../../research/R228.md) · [raw paths](runs.jsonl) · [summary](summary.json) · [environment](meta.json)

|Route|Calls|Exact /384|Length-68 accuracy|Selection ms|Full warm ms|
|---|---:|---:|---:|---:|---:|
|S stop|40|179|91.10%|—|3.307|
|R uniform|48|211|93.74%|0.158|3.490|
|A active|48|324|98.29%|0.205|3.489|
|L active|56|366|99.54%|0.322|3.784|

**H06 PASS**. On 384 synthetic minimal five-state binary languages with topologies disjoint from R181 training, R222 and R226/227, changing R to A corrected 113 errors and introduced zero. Another eight active observations corrected 42 more without regressions here. Of 18 residual failures, nine targets were absent from the frozen 1,024 candidates. Even perfect selection cannot recover those nine. The other nine require investigating ambiguity and noise. Prefer A at 48 calls. L uses a larger information budget.

|Seed|A minus R exact pp [95%]|A/R warm time [95%]|
|---|---:|---:|
|22801|28.13 [20.31,35.94]|0.943 [0.860,1.036]|
|22802|32.03 [24.22,39.84]|1.096 [1.004,1.198]|
|22803|28.13 [20.31,35.94]|0.976 [0.901,1.055]|

**H02 UNCERTAIN** for the 10% overhead allowance. The middle interval crosses 1.10. The scan dominates warm costs. Its variability can mask the additional selection time. R now evaluates just eight columns with direct native traversal. A caches full responses only for candidates entering the top 16. Independent 5% flips are matched by call. Repeated queries are allowed. Real observation costs and correlated mistakes could change the choice.

R225 combined index setup including library load took 1.201 s once (84,723,248 index bytes). Combined process peak 209,088 KiB. One 11-byte automaton per deployment, zero generator calls. Timings include simulated acquisition, ranking, extension, validation, serialization and 100 predictions. Input generation for evaluation and scoring excluded. Mean of three-run task medians per stage and total separately, so stages need not sum. Raw arrays in ns order initial acquisition, scan, extension, serving including validation, total. Summary task times give min, median and max. SA, RA, AL list gains, losses and unchanged. Single CPU thread, batch one, uncontrolled clock, GCC 14.2.0 AVX2 integer backend. No energy, teacher or H1–3 decision.

## Reproduction from root

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r225.cpp" "$d/r228.cpp" -o "$p/search.so"
python "$d/r228.py" "$p/run" "$p/search.so"
python scripts/test_r228.py "$p/run" "$p/search.so"
python scripts/r228_analysis.py "$p/run"
```

All 384 tasks passed scalar scan and Python policy replay, including exact identity versus product traversal and A/L prefix consistency. Archived analysis repeated byte for byte. Next test whether refreshing candidate membership after additional answers can recover missing targets at an acceptable total cost.
