# R177 · A fifth state restores most accuracy, with ambiguous winners

[Plan c2e3609](../../research/R177.md). Exploratory replay of the five-state half of [R176](../r176/README.md). Each task has the same 48 noisy observations as before. D reuses the exhaustive four-state result. F minimizes mismatches over 3705306 minimal five-state languages from 160675 reachable BFS topologies. U chooses the smaller machine when D and F tie. Only F is told the exact state count by design. U knows the range. No new calls or learned generator.

|Block|D %|F %|U %|U minus D pp [95%]|U exact /128|Improved / worse / unchanged|
|---|---:|---:|---:|---|---:|---|
|17601|80.35|94.92|95.23|14.87 [12.14,17.60]|85|108 / 10 / 10|
|17602|79.64|95.89|95.88|16.23 [13.44,19.04]|80|105 / 9 / 14|
|17603|79.18|94.00|94.22|15.04 [12.53,17.60]|84|106 / 13 / 9|

**PASS** for the five-point capacity diagnostic in each paired block. U improved uniform length-68 accuracy from 79.73% to 95.11%. Backward recursion averages agreement at the two successor pairs 68 times, starting from equal acceptance bits. D matches R176 integer path counts within 1e-12. Counts treat differences within 1e-12 as unchanged. Across all finite inputs product traversal found D, F and U equivalent to the target on 0, 252 and 249 tasks respectively. H1, H2 and comparative efficiency H3 NOT_RUN. The larger search space changes both capacity and compute. Reuse precludes independent confirmation.

## Where the 135 U errors came from

On 31 tasks an incorrect language matched more observations than the target. The other 104 losses were ties, including 13 where the four-state choice won on simplicity and 91 where another five-state candidate came first. A perfect selector constrained to minimum mismatch could recover at most 353/384 here. This diagnostic uses hidden answers. Even 95% agreement at one length gives no certificate of correctness. Next test whether querying disagreements among five-state winners beats repeated fixed probes under equal extra calls on fresh languages.

## Audit and cost

The separate decoder consumes only query IDs and response bits. It packs 48 paths into bit sets per terminal state, combines them by accepting mask and counts mismatches. search.txt starts with topology count, language count, setup CPU ticks and ticks per second. Subsequent rows in R176 order contain minimum loss, minimizer count, CPU ticks, ten destinations and mask. tasks.jsonl uses D/F/U order for accuracy and equivalence, D/F/ground truth for losses. The audit regenerates BFS tables and refines partitions independently, checks catalogue counts, membership, scores and downstream metrics on all tasks, and independently rescans all candidates on the first task per block. Optimality and tie counts elsewhere rely on the C++ loop.

Xeon Platinum 8573C, clock uncontrolled, one thread, GCC 14.2, Python 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0. One CPU timing per task. Additional F setup 3.227 s, search 14.639 s total, block medians 35.52–37.64 ms/task, observed range 27.79–151.92 ms. Child peak RSS 156200 KiB. U also requires the previous D acquisition and decoding, see R176. With setup charged over 384 tasks F adds about 46.53 ms/task excluding process I/O, selection and audit. Integer transition payload grows from 9 to 11 bytes for F. This is offline search cost. Deployment latency, whole pipeline peak, power and lifecycle cost were not measured here.

```sh
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -Wall -Wextra -O3 -mpopcnt "$d/r177.cpp" -o "$p/decode"
python "$d/r177.py" "$p/run" "$p/decode"
python scripts/check_r177.py "$p/run"
```

Use a CPU with POPCNT. For audit only, copy search.txt to a fresh directory and pass that directory to the checker.
