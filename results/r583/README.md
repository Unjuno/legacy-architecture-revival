# R583 · One switch after observing reuse

[Protocol](../../research/R583.md). R582 replay passed with
1,024 selector decisions and 46,080 source transcripts.
Use 256 new eight-chain groups and five cold runs each. At
16 decisions compare the number of expanded nodes with a
threshold. Above it discard the tree and construct a scan
for the remaining 74. No extra questions for selection.

|Policy|Switches|Typical online ms|Mean calls per decision|
|---|---:|---:|---:|
|Scan|0|2.536|14.124|
|Packed duel|0|2.188|11.090|
|Always switch|256|2.713|13.600|
|Hand threshold 128|56|2.138|11.389|
|Fitted threshold 131|45|2.203|11.325|

**FAIL**. Charging 6.543 s of R581 timing labels and 0.012 s
of fitting over 10,000 groups gives 2.858 ms. The 5% time
margin vs packed was −0.780 ms [−0.842, −0.719]. Even with
free acquisition the margin was −0.125 ms [−0.186, −0.063].
The fitted threshold and hand rule disagreed on only 11
groups. The hand rule's apparent 2.3% saving is descriptive.
Keep fixed packed for this repeated workload. The label proxy
scales 90-use scan time to 74 uses and cannot isolate restart
cost. No inference about other horizons.

Paired 97.5% seed t intervals, 16 streams. Typical time averages
per-group medians. See R581 setup and R583 meta.json for versions
and pinned CPU. Each ns range is min, median and max. Reconstruct
hybrid transcripts from the first 16 packed and remaining selected
answers. The audit independently enumerated thresholds, verified
46,080 source transcripts and replayed 1,280 choices.

```sh
export OPENBLAS_NUM_THREADS=1
python scripts/r583.py /tmp/new583
python scripts/check_r583.py /tmp/new583
```
