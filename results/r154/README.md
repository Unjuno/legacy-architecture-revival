# R154 reusable prefix — FAIL on speed

[Registration](../../research/R154.md), runner and audit d99a309. Fresh synthetic development. All arms take 24 answers. The reference starts with 12 random questions per task, then adapts. Other columns give the number of fixed R152 questions before adaptive completion. Exact recoveries per 256.

|Seed|Reference|12|18 primary|21|24|18 minus reference pp [95%]|Mean time ratio [95%]|
|---|---:|---:|---:|---:|---:|---|---|
|15401|163|187|169|141|104|2.34 [−3.13,8.20]|0.679 [0.621,0.743]|
|15402|179|193|170|152|116|−3.52 [−8.98,1.95]|0.745 [0.687,0.809]|
|15403|184|193|171|155|111|−5.08 [−10.55,0.39]|0.760 [0.695,0.831]|

Half as many adaptive calls saved 24–32% of mean construction plus execution time. Every lower ratio bound exceeded 0.5. This implementation still updates mismatch buckets on all 24 calls. At 10000 builds with 64 strings each, projected costs including the full 0.301 s archived panel charge are 23.34–25.10 s versus 32.02–33.92 s reference, excluding shared setup. No quality-matched payback claim.

Descriptively the selected 12 prefix gained 88 and lost 41 versus random initialization. Its time ratios ranged from 0.966 to 1.067. This choice needs independent replication before adoption. The 21 prefix is constrained by [R155](../r155/README.md).

Dense replay checked panel selection, answers, questions, decoding, outputs and backward counts for 3840 routes. Same audit conventions as R152. The 3.836 s shared setup timer ends after R128 exclusions. Xeon Platinum 8573C, uncontrolled clock, Python 3.12.14, NumPy 2.3.5, integer online voting, single thread, batch one, rotated single measurements. No separate power or RAM measurement.

```sh
d=experiments/faustus_minimal/dfa_reconstruction
cc -O3 -shared -fPIC $d/r129.c -o /tmp/r154.so
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python $d/r154.py /tmp/r154.so /tmp/new154
OPENBLAS_NUM_THREADS=1 python scripts/check_r154.py /tmp/new154
```
