# R540 · Uniform spacing loses useful questions

**FAIL.** [Plan](../../research/R540.md) 623d5f41 · [runner](../../scripts/r540.py)
38778f89 · [blocks](blocks.jsonl) · [summary](report.json) · [host](meta.json)

|Max orders per leaf|Accuracy %|Live %|Paired speed|Bytes|
|---|---:|---:|---:|---:|
|Full|99.295|37.93|1|513030|
|4|92.392|25.04|3.45|88450|
|8|97.260|32.29|2.12|163220|
|16|98.941|36.77|1.43|284970|
|Random 8|98.105|34.71|1.92|163220|

Eight midpoint rows lost 2.036 pp (1.787–2.284) and the speed
interval was 1.717–2.272. Of 738 newly wrong decisions, 367
skipped a previously useful question, 349 asked a different live
question and 22 retained the same question code. 71 became correct.
These are observed transitions, not proof of individual causes.
The [R539 replay](regression/report.json) reproduced every output
with 1.451× at one use and 1.009× at eight. No R540 accuracy
independence from R538 is claimed.

## R540–544 measurement and archive conventions

Keep all four answer leaves per graph. The two stored replies and
at most one live reply use the original unthinned simulator. Every
arm uses the same R539 bucket executable and two-answer tree,
including all live vote computation and winner emission. Conditional
on 14 already observed pairs, signs and graph ID. No simulated
network latency. One pinned CPU thread, batch one task of eight
requests, integer voting, AVX-512BW/VL, clock sampled and unmanaged.
Offline graph enumeration, leaf selection and native packing excluded
from timing. Host metadata gives graph build and one Python selection
time per arm in ns. R537 calibration is common and additional.
R538 dependencies and [build flags](../../scripts/build_r539.sh).

Seed-specific jobs store elapsed ns over 4 × 4096 tasks, process
peak KiB (VmHWM), checksum, packing ns, bytes before offsets.
Payload adds 5120 offset bytes. Summary time per task, packing,
peak and speed arrays are min, ranks 5,11,17,max for 21 blocks
or min, ranks 13,21,29,max for 41. Speed is full time divided by
compressed time within block. Accuracy gaps are compressed minus
full, 97.5% paired t intervals over 4096 eight-request means.
Repeated timings are host-specific. Each arm binary contains the
first warmup's question and winner bytes. Later blocks match exactly.
R540 uses R538 task and expected streams. Later archives include
fresh tasks and triples. R538 documents byte layout.

    bash scripts/build_r539.sh /tmp/b540
    OPENBLAS_NUM_THREADS=1 python scripts/r540.py /tmp/new540 /tmp/b540/bucket
    OPENBLAS_NUM_THREADS=1 python scripts/check_r540.py results/r540

The independent audit filters all permutations, reselects rows,
replays all predictions, questions, gold labels and timing summaries.
Use a fresh output directory for each study.
