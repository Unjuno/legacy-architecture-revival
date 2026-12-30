# R164 · Four discriminating questions — PASS

[Protocol](../../research/R164.md), frozen runner a627591. Synthetic development, 768 distinct languages from 20245 eligible. H stops after the R152 panel of 24. R asks four uniform questions. S asks four questions separating the two current leaders, balancing votes over the fixed top sixteen. F uses the same S transcripts and reopens all 56014 catalogue entries for final selection. All answers have independent 5% flips paired by step across routes.

|Seed|In top 16|H|R|S = F|S minus R pp [paired 95%]|
|---|---|---|---|---|---|
|16401|209|111|133|182|19.14 [13.67,24.61]|
|16402|217|102|134|187|20.70 [15.23,26.17]|
|16403|213|93|122|183|23.83 [18.36,29.30]|

All three lower limits exceed five points. S recovered 552/768 versus R 389 and H 306. Against R there were 174 gains, 11 losses and 583 unchanged. Against H there were 251 gains and five losses. Of 216 S errors, 129 targets were absent and 87 present. The R163 bound assumes only the original 24 answers and does not apply here. No generative model or teacher comparison.

## Reopening the catalogue

All 768 observed S and F choices matched, including incorrect choices. [Post hoc enumeration](branches.json) over every four-answer continuation of each observed prefix found 10 disagreements among 12288 paths, one each on 10 prefixes. Counts are unweighted and cannot estimate risk under the flip process. For key 16401005, answering 1,1,0,0 to word IDs 68,5,116,8 yields IDs 13031 and 12836 respectively. Restricting final selection can change the result. The more important constraint here is that excluded candidates have no influence on question choice. Next test refreshing the top sixteen after each observation under the same four-call budget.

## Costs and replay

Median build plus execution of 64 length-64 strings ranged across seeds from 414–422 µs H, 455–472 R, 505–509 S and 1645–2283 F. F scans strided columns. Its overhead depends on layout. S length-64 agreement ranged from 94.66% to 95.59%. Timings include simulated acquisition and validation. External answer latency is unknown. Each additional second of per-answer latency adds four seconds relative to H, equally for R/S/F. Shared setup through R128 exclusions took 3.905 s, archived question selection 0.301 s and packed codes 0.040 s. Code array 224056 bytes, full answer table 28623154 bytes, combined peak process RSS 168392 KiB. No energy or separate arm peak measurement.

Independent dense replay checked 3072 routes, every query, selection, output and exact recovery by canonical ID. Audit us matrices are min, median and max rows for build, execution and total. Contrasts are mean difference, limits, gains and losses. CPU Xeon Platinum 8573C, clock uncontrolled, Python 3.12.14, NumPy 2.3.5, integer CPU, single thread, one task per batch, one rotated measurement per arm. Use prior inputs through R163.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
tmp=$(mktemp -d)
python experiments/faustus_minimal/dfa_reconstruction/r164.py "$tmp/run"
python scripts/check_r164.py "$tmp/run" > "$tmp/audit.json"
python scripts/r164_branches.py "$tmp/run" | diff results/r164/branches.json -
```
