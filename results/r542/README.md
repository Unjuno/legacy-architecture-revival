# R542 · Six representatives leave accuracy unresolved

**UNCERTAIN.** [Plan](../../research/R542.md) c034375e · code 30da5842 ·
[blocks](blocks.jsonl) · [summary](report.json) · [host](meta.json)

Full accuracy 99.222%, six rows 98.355%. The loss of 0.867 pp
(0.694–1.039) straddles the one-point margin. Speed 2.413×
(2.190–2.595). Payload fell from 513030 to 126900 bytes, median
peak from 4408 to 4032 KiB. Live use fell from 37.70 to 35.10%.
65 gains and 349 losses, including 58 skipped and 257 changed live
questions. Table construction took 252 ms versus 10 ms full.
[R540 conventions](../r540/README.md), [selection](../r541/README.md).

    OPENBLAS_NUM_THREADS=1 python scripts/r540.py /tmp/new542 /tmp/b540/bucket 542
    OPENBLAS_NUM_THREADS=1 python scripts/check_r540.py results/r542
