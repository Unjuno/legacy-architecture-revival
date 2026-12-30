# R209 · Reordering captured all three refresh gains

[Registered protocol 61e3a00](../../research/R209.md). H06 **UNCERTAIN**. On 384 new synthetic five-state DFAs, all policies shared 48 noisy answers, used eight more probes and decoded with the same original list and tie order. Only the source of those probes changed. The 56 field retains the original order, order sorts once by 48-answer loss then catalogue ID, and fresh regenerates the 1024 by the same ordering.

|Seed|Original|Reordered|Rebuilt|Reordered minus original, paired 95% pp|
|---|---:|---:|---:|---:|
|20901|125|125|125|−2.34 to 2.34|
|20902|124|124|123|0 to 0|
|20903|116|118|118|0 to 3.91|
|Total /384|365|367|366| |

Reordering gained 20901055, 20903097 and 20903121 and lost 20901013. Rebuilding made the same changes and also lost 20902044. Reordering and rebuilding shared only 156 complete final traces but produced 375 identical tables and agreed on correctness 383 times. The net +0.52 pp over original is concentrated in one block. Sparse switches and a degenerate interval preclude a reliable +1 pp claim. These are distinct tasks from R208.

Prefer the original policy pending replication. Reordering is a low-cost control for any learned probe selector. The next comparison should hold the shortlist and decoder fixed and ask if a learned probe ranking improves over both existing orderings at the same 56 answers, including training cost. No generator, H1, H2 or H3 test here.

## Costs and verification

Summed construction stages took 4.211 s original, 4.243 s reordered and 10.843 s rebuilt. Each includes the shared initial scan and first eight probes once. The rebuilt path also incurs R193 diagnostic bookkeeping and NumPy rescoring against the frozen list. Timers omit common setup, logging, independent validation and outer callback dispatch. Fixed branch order (reorder, rebuild, original), shared caches and a single pass make these descriptive. See [summary](summary.json) for medians and ranges and [metadata](meta.json) for setup and shared peak. This does not measure deployed inference speed.

Independent enumeration verified shortlist digests and the three traces per task. Python tuple sorting checked NumPy ordering through query and source-winner replay. Original-list rescoring and product language equivalence checked final outputs. Per-task scores and traces join by key. Xeon Platinum 8573C, uncontrolled clock, GCC 14.2, Python 3.12.14, NumPy 2.3.5, single runner thread, batch one, byte tables, 64-bit bitsets, three checker processes. From repository root with earlier results:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r193.cpp" "$d/r186.cpp" -o "$p/search.so"
python "$d/r209.py" "$p/run" "$p/search.so"
python scripts/check_r190.py "$p/run"
python scripts/r209_analysis.py "$p/run"
```
