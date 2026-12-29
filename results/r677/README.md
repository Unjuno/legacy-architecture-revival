# R677–680 | How observation access changes voting-rule construction

Synthetic extension of [R673–676](../r671/README.md). A mask identifies five relevant positions among d binary inputs. At least three active relevant positions give a positive label. Every recovered rule executes by AND, population count and comparison. No learned component at execution. These experiments measure **construction**, not speed against a neural inference teacher.

## R677 — Four exact passive constructors

[Protocol](../../research/R677.md) · [raw processes](.) · [audit](report.json)

All four implementations returned the independent first consistent mask for every task. In the factored version each column marks the rules containing a given slot. As active slots arrive, maintain bitsets for at least one, two and three votes. Update in descending order so each slot counts once. For a positive label intersect surviving rules with the three-vote bitset. For a negative label intersect with its complement. This avoids an input-domain table. With fixed arity five the number of candidate rules grows as the binomial coefficient d choose 5. For that many rules the factored index stores d bits per rule before padding and identifiers, versus 2^d bits in the packed index.

|Width 16, 4368 rules|Logical bytes including IDs|Max RSS KiB|Build ms|Selection µs|Projected µs at 10000 tasks|
|---|---:|---:|---:|---:|---:|
|Boolean scan|286269984|305368|1359.2|29.9|165.8|
|Packed rows|35791392|65788|1629.7|19.8|188.1|
|On demand|74272|21952|14.1|463.4|464.8|
|Factored|17472|21316|2.63|135.5|135.8|

Times are medians across three runs, each selection time a median across 128 tasks. Projections add each run's setup divided by reuse count before aggregation. Logical bytes omit Python overhead and temporary arrays. RSS includes the whole process. Width 14 was primary. Packed vs scan projected speed ratios were 0.96, 1.29 and 1.21 with smaller peak RSS. **FAIL** for twofold speed. The more favorable R676 comparison used a different enumeration baseline. Hardware, allocator and implementation matter.

## R678 — Active versus passive acquisition

[Protocol and query bound](../../research/R678.md) · [all chosen queries](../r678/) · [audit](../r678/report.json)

|Width|All active rules recovered|Calls min / median / max|Passive unique /384|Passive exact /384|
|---|---:|---:|---:|---:|
|10|252|8 / 10 / 12|377|378|
|12|792|8 / 12 / 14|364|370|
|14|2002|10 / 13 / 16|367|375|
|16|4368|10 / 14 / 16|366|375|

**PASS** for the active bound. A pivot identifies two known vote totals. Group testing then isolates the other four slots without enumerating candidate rules. The passive tasks instead present 32 random distinct inputs. For a uniform rule prior and inputs sampled independently of the rule, every consistent rule gives the same observation likelihood. At width 16 the mean conditional best exact probability over observed tasks was 97.55%. This is an expectation over compatible teachers, not a cap on observed sample accuracy. Chosen queries require a cooperative oracle. The access difference precludes attributing the accuracy gap solely to computation.

## R679 — Learned generation under passive width transfer

[Protocol](../../research/R679.md) · [proposals and failure log](../r679/) · [audit](../r679/report.json)

|Width|Direct learned|Learned 4|Learned 16|Hand 16|Random 16|Exact search|
|---|---:|---:|---:|---:|---:|---:|
|10|159|291|357|354|16|378|
|12|126|246|323|324|7|370|
|14|89|205|302|297|2|375|
|16|77|194|289|288|2|375|

Each column counts correct structures out of 384. Width ten training uses three and seven relevant slots. The original R673 feature function assumed a ten-row constant column and failed on width 12 before writing any seed. It now uses the observed width. At width 16, 93 of the learned shortlist's 95 misses excluded the answer entirely. Of the 95 misses, 86 occurred on uniquely identifiable tasks. Generalization on the remaining 65504 inputs was 94.78%, computed by enumerating disagreement under renamed slots and subtracting observed errors. Learned versus hand shortlists gained nine and lost eight, +0.26 points [−1.82,+2.34], H08 **UNCERTAIN** at the two-point threshold. H09 **FAIL**. At 100 tasks the learned method was 0.20–0.26 times as fast as factored selection and lost 21.88–23.44 points. These are three paired seed projections including training or setup. Random proposal pool setup is excluded from its descriptive timings.

## R680 — Robust chosen queries

[Design and recurrence](../../research/R680.md) · [all responses summarized by rule and flip ordinal](../r680/run.json) · [replay](../r680/report.json)

Ordering the bisections by subsequent query cost reduced worst clean depth at width 16 from 16 to 14. A clean binary decision tree needs at least 13 calls in the worst case because 4096 leaves cannot distinguish 4368 rules. Repeat every query twice until disagreement, spend one more call to resolve it, then stop repeating. Under at most one arbitrary response error the worst observed count was 29. **PASS** on all 144144 schedules. These include a no-error control and flips scheduled after stopping. Of 109652 protected schedules that actually flipped an answer, all recovered the rule. Without protection all 54826 actually flipped schedules failed. The two denominators differ because protection changes path length. The independent replay replaces the oracle and repetition logic while sharing the ordered search. This cannot handle persistent mislabeling of a query.

**Decision.** Prefer the factored method for the tested passive width-16 budget, or ordered active queries when the interface and error assumptions hold. Next test persistent input-specific errors, for which repeated identical queries cannot certify answers. No power, monetary or external service costs measured. No claim about natural-language reasoning.

## Reproduction

Use [R660 dependencies](../r660/README.md) with Python 3.12.14. No corpus or model downloads. Intel Xeon Platinum 8573C, uncontrolled clock, CPU 2, single thread, batch one. NumPy uint16 rules, Boolean rows, Python integer bitsets, float64 logistic head. Each R677 process compiles once, warms once then measures each task once. R679 uses in-process randomized arm order. R678 timings include local oracle and query logging. R680 counts calls. Seeds, intervals and stopping criteria are in the linked protocols. Later checks use the committed prior archives.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
bash scripts/run_r677.sh "$D/677"
python scripts/check_r677.py "$D/677"
mkdir "$D/678" "$D/679" "$D/680"
taskset -c 2 python scripts/r678.py "$D/678"
python scripts/check_r678.py "$D/678"
taskset -c 2 python scripts/r679.py "$D/679"
python scripts/check_r679.py "$D/679"
taskset -c 2 python -S scripts/r680.py "$D/680/run.json"
python -S scripts/check_r680.py "$D/680"
# Offline archive checks
for j in 677 678 679 680; do python scripts/check_r$j.py results/r$j; done
```
