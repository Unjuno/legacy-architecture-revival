# R543 · Seven representatives clear both margins narrowly

**PASS, exploratory.** [Plan](../../research/R543.md) 2f5be907 · code d82ffb8d ·
[blocks](blocks.jsonl) · [summary](report.json) · [host](meta.json)

Full accuracy 99.289%, compressed 98.679%. Loss 0.610 pp
(0.474–0.746). Speed 2.162× (2.0018–2.262). The time lower
endpoint barely exceeds two. Median task ns fell from 5239 to
2529, peak from 4408 to 4048 KiB, payload from 513030 to
145140 bytes. Live use fell from 37.49 to 35.41%. 50 gains
and 250 losses, including 55 skipped and 161 changed live
questions. Table construction took 247 ms versus 9 ms full.

[R540 conventions](../r540/README.md), [selection](../r541/README.md).
Seven was chosen after seeing six and eight. No multiplicity
adjustment across exploratory studies. See [R544](../r544/README.md)
for a locked repeat.

    OPENBLAS_NUM_THREADS=1 python scripts/r540.py /tmp/new543 /tmp/b540/bucket 543
    OPENBLAS_NUM_THREADS=1 python scripts/check_r540.py results/r543
