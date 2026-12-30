# R168 · Packed answer arrays — UNCERTAIN

[Plan](../../research/R168.md), frozen e61981f. Fresh synthetic development, 768 languages, R167 bounded extraction, 12 fixed plus 16 adaptive calls, 5% independent flips. B stores both orientations as bytes. P packs both and unpacks sixteen selected rows and one requested column per step. Full round trips including padding passed. Both layouts and their isolated replays matched the independently checked transcripts, initial lists, chosen IDs and 64 outputs on every task. Exact recovery 678/768.

|Seed|Exact|Peak KiB B / P|Mean total µs B / P|P/B paired 95%|
|---|---|---|---|---|
|16801|230|186464 / 137560|2223 / 2360|1.062 [0.954,1.181]|
|16802|230|186472 / 137568|2065 / 2322|1.125 [1.019,1.241]|
|16803|218|186468 / 137552|2150 / 2222|1.033 [0.938,1.141]|

Answer storage fell from 57246308 to 7162918 bytes plus unchanged 224056 bytes for panel codes. Linux VmHWM fell about 26% in every isolated block. Imports, catalogue and replay remain substantial. Neither figure measures the deployed four-state machine alone. Only the third time interval clears the 15% overhead gate. Keep B as speed reference and P as a memory option. Next test fusing column unpacking and mismatch accumulation to avoid allocating a full temporary per query.

## Accounting

Preparation built dense data and codes in 3.984 s and packed in 33.7 ms. Offline peak 248092 KiB includes dense arrays and round-trip validation. Archived R152 selection adds 0.301 s once. [Exploratory scenarios](cost.json) add layout conversion, one layout save and one isolated load to N paired mean builds plus N batches at the common mean execution time. Common catalogue and data generation, interpreter startup and evaluation excluded. At 100 tasks P projects 331–368 ms vs B 854–981 ms. At 10000 tasks P projects 22.62–24.01 s vs B 21.22–22.66 s. Save times were single measurements without forced disk synchronization. Cache state, fixed B-first isolated order and host drift preclude a reliable crossover estimate. No energy measurement.

## Replay

Xeon Platinum 8573C, uncontrolled clock, Python 3.12.14, NumPy 2.3.5, GCC 14.2.0, single CPU thread, integer, batch one task. Timings alternate in the paired process. Each total includes simulated acquisition through validation and execution of 64 length-64 strings. Unprefixed raw files share both layouts. B/P-prefixed files use six fresh processes. Audit us matrices give min, median and max for build, execution and total. P/B lists point ratio then paired limits. Include prior inputs through R167. Recreate arrays in temporary storage.

```sh
tmp=$(mktemp -d)
bash scripts/run_r168.sh "$tmp/run"
python scripts/r168_cost.py "$tmp/run" > "$tmp/cost.json"
```
