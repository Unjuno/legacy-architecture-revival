# R699–701 | Switching compact collision scorers after a noise shift

[Protocol](../../research/R699.md) · [task replay](report.json) · [exact risk](../r700/report.json) · [replication](../r701/report.json)

Reuse the two asymmetric rate estimates from [R696](../r696/README.md) and the R698 bitset executor. The miss-heavy channel has miss and false-alarm probabilities (0.35, 0.05), the alarm-heavy channel (0.05, 0.35). On balanced controls with known firing labels, choose the channel giving the higher likelihood. Both 729-byte ordinal tables are prepared before use. A single binary check still selects between the top two rule proposals. This is controlled synthetic FAUSTUS-style knowledge acquisition, with no test of natural language, unknown regimes or end-to-end neural inference.

## R699 — 500 independent calibration episodes per channel

Each episode has 20 fresh rule tasks. Within each seed we share task evidence between policies and couple error draws across channels. Each row gives exact recoveries out of 10000 after a change.

|New regime|Stale|Agreement|Route 8|Route 32|Route 128|Rebuild 32|Correct table|
|---|---:|---:|---:|---:|---:|---:|---:|
|Miss-heavy|6643|7098|7056|7173|7186|7198|7186|
|Alarm-heavy|4305|5556|6411|6640|6648|6478|6648|

Overall UNCERTAIN. Routing with 32 labels gained 5.30 points [4.22,6.42] and 23.35 [22.15,24.57] over stale scoring. Only the second interval clears the five-point target. Both directions passed the one-point retention test vs the correctly selected fitted table. False-switch rates were 1.8% and 0.4%, but even zero errors could not pass the chosen conservative bound at 500 episodes. This design limitation motivated the separate [R701 protocol](../../research/R701.md). The original decision stands.

Median time to compare both start states was 3.11 and 2.86 µs respectively after counting errors. Rebuilding one ordinal table took 213 and 209 µs. These are local calibration costs excluding control acquisition. Doubling table storage to 1458 payload bytes avoids repeated fitting. Raw ns include counting, both decisions, rebuilding and batch scoring separately. Python 3.12.14, NumPy and scikit-learn as R696, CPU 2, integer features and float64 scores. No peak memory or energy claim.

## R700–701 — Information in the calibration panel

[R700](../../research/R700.md) PASS. Summing the independent binomial masses of all positive and negative error-count pairs gives conditional risks from 0.45% to 1.77% across fits and start states with 32 controls. This calculation assumes known synthetic channel probabilities.

R701 used new streams and 10000 episodes per channel. A wrong decision is a false switch when starting in the correct state and a missed shift when starting in the opposite state. With no ties those outcomes coincide on these paired data. The intervals below are simultaneous conservative bounds in percent.

|32 observations|Miss-heavy error|Alarm-heavy error|Decision|
|---|---:|---:|---|
|Independent|1.43 [0,3.13]|0.79 [0,2.49]|PASS|
|Eight repeated four times|20.87 [19.17,22.57]|8.20 [6.50,9.90]|FAIL|

Repeating a panel four times multiplies both log likelihoods by four, preserving the decision exactly. Use distinct calibration evidence when choosing among known tables. If acquiring clean controls is costly, the measured compute savings alone do not justify this design. Next test a third, previously unseen regime with a reject option before switching.

## Reproduction

From repository root with R696 dependencies and committed rate estimates. Replay unchanged timing records separately from fresh data. Raw task seeds regenerate the observation bags and control streams. The independent R699 auditor scores each candidate by directly enumerating marker pairs.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
mkdir "$D/699" "$D/701"
taskset -c 2 python scripts/r699.py "$D/699"
python scripts/check_r699.py "$D/699"
python scripts/check_r699.py results/r699
python scripts/r700.py results/r700/report.json
taskset -c 2 python scripts/r701.py results/r701
```
