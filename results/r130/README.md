# R130 transfer to length 64

**UNCERTAIN** under the [registered H06 screen](../../research/R130.md) frozen at fe2cfc9. R123 frequency resolves ties after balancing eight candidates. Eight and teacher use first-index ties over eight and 128 voters respectively. All three use the R129 extractor, 24 binary questions of length at most eight, and the same 5% flip stream per target. Each block contains 256 development targets. Blocks may overlap.

|Seed|Eight|Hybrid|Teacher|Hybrid minus eight in pp [95% CI]|Better / worse / tied|
|---|---:|---:|---:|---|---|
|13001|93.50%|93.22%|93.99%|−0.29 [−1.48,0.87]|43 / 58 / 155|
|13002|92.49%|93.24%|94.22%|+0.74 [−0.39,1.88]|56 / 36 / 164|
|13003|93.32%|94.29%|94.28%|+0.98 [−0.22,2.25]|52 / 38 / 178|

Each cell averages exact uniform agreement at length 64. Starting with one path at the two initial states, each binary symbol extends each path once. Sum counts at pairs with matching acceptance and divide by 2^64. Integer path counts have no units. Intervals reflect variation across targets. The verifier separately counts agreeing suffixes backwards and replays every acquisition via dense stable sorting. All 2304 traces and 147456 timed decisions passed. Both use the shared R110 catalog.

Exact language recovery was 156/160/166 cases for eight, 154/165/175 for hybrid and 166/175/169 for teacher across seeds. High uniform agreement can coexist with frequent language mismatch. The frequency intervention fails to establish a one-point gain. Prefer eight for inexpensive acquisition when occasional errors are acceptable. For exact monitoring even the teacher leaves many failures.

## Costs and scope

Median construction was 1.256 ms for eight, 1.259–1.284 ms for hybrid and 1.874–1.960 ms for teacher (rounded). All deploy the same four-state transition executor with zero generator calls. Median execution for 64 sampled words was 149–151 µs. Mean construction plus that workload was 1.938–1.984, 1.878–1.952 and 2.499–2.704 ms respectively. These descriptive means exclude shared setup (3.078 s), compilation, input generation, evaluation and [R123 training](../r123/README.md) (about 2.2 s per hybrid prior). No equal-quality break-even claim. One thread, batch one, integer transitions, uncontrolled clock, combined peak RSS 163324 KiB, CPU 11.67 s. See [host](../r130-host.txt). Synthetic development only. The prior proposes questions and the classical algorithm selects the structure.

Raw JSONL records include catalog IDs, traces, nanoseconds, outputs and agreeing path counts. Audit arm arrays contain exact hits, mean agreement and median construction and execution µs. Difference arrays contain mean, interval and better/worse counts. Use R110 dependencies and R122–124 and R128 archives.

```sh
cc -O3 -shared -fPIC experiments/faustus_minimal/dfa_reconstruction/r129.c -o /tmp/r130.so
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python experiments/faustus_minimal/dfa_reconstruction/r130.py /tmp/r130.so /tmp/new130
python scripts/check_r130.py /tmp/new130
```
