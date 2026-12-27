# R208 · Changing questions versus changing the decoder

[Protocol eaef73a](../../research/R208.md). H06 **UNCERTAIN**. New synthetic five-state tasks, 5% independent noise, 56 answers each. F keeps the original 1024 candidates from 40 answers. R rebuilds after 48. The first letter chooses the source of the last eight questions and the second chooses the final shortlist.

|Seed|FF|FR|RF|RR|RR minus FR paired 95% interval, pp|
|---|---:|---:|---:|---:|---:|
|20801|119|119|120|120|0 to 2.34|
|20802|122|122|123|122|−2.34 to 2.34|
|20803|122|122|123|123|0 to 2.34|
|Total /384|363|363|366|365| |

At least one question changed on 383 tasks. Holding the refreshed decoder fixed, three failures became successes and one success became a failure (+0.52 pp). All intervals include zero and the registered +1 pp. Target inclusion rose from 374 to 380 but swapping only the decoder under frozen questions changed no correctness decisions. Under refreshed questions the decoder swap cost one success. RF is an exploratory crossed replay, with no measured native construction path. All three gains were possible within the original shortlist. A cheap next control is to reorder the original candidates by current loss and catalogue ID at 48 without rebuilding, to separate tie order from admission.

## Verification and costs

Independent exhaustive NumPy replay checked both shortlist digests for the rebuilt path, every question, noisy answer and native winner. Crossed winners used the same observed labels with alternate losses and product-language equivalence. Inputs were byte-identical and the first 48 responses matched. See [pairs](pairs.jsonl) and [summary](summary.json) for block bootstrap results and gains/losses in that order.

The first same-process restart failed before scoring ([record](aborted/README.md)). Separate processes fixed initialization. Initial fresh timing overlapped frozen validation, so disregard the original timing comparison in summary.json. A separate sequential rerun (RR then FF) matched all non-timing fields. Construction took 11.285 s RR versus 5.259 s FF, medians 28.57 and 12.69 ms per task. One pass per arm, uncontrolled clock and fixed order preclude a general speed claim. Use FF as default. [Sequential stages](sequential.jsonl) include the scan, both probe rounds and any rebuild. Unused tie diagnostic, logging, setup and independent verification are separate. Per-arm sequential.json includes ranges, setup and process peak. No model calls or H1/H2/H3 test.

Xeon Platinum 8573C, GCC 14.2, Python 3.12.14, NumPy 2.3.5, single runner thread, batch one, byte candidates and 64-bit bitsets. Three verifier processes. From repository root with prior results:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r193.cpp" "$d/r186.cpp" -o "$p/search.so"
for arm in frozen fresh; do
  python "$d/r208.py" "$p/run" "$p/search.so" "$arm"
  python scripts/check_r190.py "$p/run/$arm"
done
python scripts/r208_analysis.py "$p/run"
for arm in fresh frozen; do
  python "$d/r208.py" "$p/repeat" "$p/search.so" "$arm"
done
python scripts/r208_timing.py "$p/run" "$p/repeat"
```
