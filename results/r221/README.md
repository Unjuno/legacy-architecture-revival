# R221 · Stop encoding once four paths are available

**H09 PASS for table-to-plan time only** under [registration 224c3f5](../../research/R221.md). On all 43 fresh four-way ties, the early rule preserved optimal noiseless capacity. Each paired timing interval cleared 2×. Do not extrapolate to reconstruction or deployed inference.

|Seed|Tables|R220 rule µs|Early rule µs|Early lookup µs|Rule speedup [95%]|
|---|---:|---:|---:|---:|---:|
|22101|21|3.112|0.510|0.375|6.11 [4.36, 9.06]|
|22102|12|3.051|0.430|0.347|7.10 [4.84, 9.56]|
|22103|10|2.017|0.327|0.255|6.18 [3.44, 8.81]|
|R219 replay|58|4.874|0.603|0.562|8.08 [6.66, 9.78]|

Each distinct binary partition updates the available cuts. Stop when the root has two nonempty branches and the two child questions each separate their branch. Four distinct answer paths exhaust the capacity of two binary answers, so no later word can improve that count. Otherwise scan all 511 words. R220 already stopped when all seven cuts appeared. The new certificate allowed earlier termination on 42 of 43 fresh inputs before the end of the word list. The 256-byte R220 lookup is a secondary control.

The 43 inputs came from 768 fresh five-state tasks with 40 noisy answers. Their common candidate scans took 493.8 ms in total, about 11.48 ms per selected task, orders of magnitude above the microsecond planning savings. Screening all 768 cost 8.86 s in scan stages. Prioritize the initial candidate search for system-level gains. No H1–3 decision.

The concrete plan changed on 32 fresh inputs. A [post hoc diagnostic](noise.jsonl) integrated both future independent 5% flips with minimum path mismatch and catalogue ties. All three plans yielded 25.27 expected exact recoveries out of 43, with the same conditional expectation per task. Only 28 targets were among the four candidates. This is an analytic expectation, not an observed recovery rate.

## Audit and timing

Independent exhaustive replay verified the initial shortlist digests, candidate tables and exclusions. A scalar check enumerated all 511 word predictions per table, rebuilt the first sufficient prefix, verified actual output paths and compared capacity against the R219 exhaustive census. The historical block did not enter the decision. [Round timings](times.jsonl) and [summary](summary.json) include ranges. One warmup then 21 randomized paired rounds per block, each 128 passes over the displayed batch. Reported times are medians of round means per plan. Bootstrap resamples rounds, not machines or tasks. Timing starts at four byte tables and includes encoding and packing three word IDs. No question execution, initial scan or answer latency. Single-thread GCC 14.2, Xeon Platinum 8573C uncontrolled clock, Python 3.12.14, NumPy 2.3.5. [Metadata](meta.json) describes screening, including process peak, not isolated planner RAM.

From root with prior results, run the timing after the three-process verifier exits:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r186.cpp" -o "$p/search.so"
python "$d/r221_inputs.py" "$p/run" "$p/search.so"
python scripts/check_r190.py "$p/run"
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r221.cpp" -o "$p/plan.so"
python "$d/r221.py" "$p/run" "$p/plan.so"
python scripts/check_r221.py "$p/run"
python scripts/r221_noise.py "$p/run"
```
