# R690–691 | Measured reuse and persistent missing knowledge

## R690 — Does the projected choice survive actual workloads?

[Design](../../research/R690.md) · [per-seed report](report.json) · [R689 environment and graphs](../r689/README.md)

Each of six implementations executed 10,000 acquisitions per seed. All 180,000 outputs and trace digests matched independent replay. Masks excluded the union of the previous timed samples. These are new workloads in a previously exhaustively checked synthetic family. They share masks across seeds. One quarter of observations were clean tasks, with a single inverted response at a random position from 1 through 16 on the others.

|Strategy|Seed 69001 seconds|69002|69003|
|---|---:|---:|---:|
|Online|20.809|21.814|22.337|
|10 levels|4.830|4.609|5.151|
|14 levels|2.414|2.572|3.249|
|16 levels|2.960|3.436|4.424|
|Fill 16 levels on demand|2.182|2.174|2.495|
|Full graph|11.412|11.138|8.030|

Primary PASS. Depth 14 won among fixed bounded choices. The on-demand variant stores each computed question on first encounter. It filled 30,497–30,653 slots of a reserved 65,536, reducing computation but retaining the 376,128-byte logical allocation. It won in all three measured workloads, including the 100- and 1,000-task prefixes. Secondary UNCERTAIN because the reductions at 10,000 were 9.59%, 15.45% and 23.23% against the 10% threshold. The approach warrants use on this workload when the cap permits it. No guarantee for other machines or distributions.

Times sum measured setup and individual acquisition intervals including local oracle, trace collection and validation. Full graph totals use the previously measured R685 and R686 offline costs. These totals exclude common task generation, disk output and independent auditing. The logical cap is distinct from RSS (KiB in the report). CPython 3.12.14, Linux CPU 2, uncontrolled clock, one task per call, integer bitsets. No inference speed claim against a neural teacher.

## R691 — What happens when the teacher omits a collision rule?

[Protocol](../../research/R691.md) · [per-batch counts](../r691/run.json) · [audit](../r691/report.json) · [R595 source and semantic scope](../r595/README.md)

The R595 teacher exposes ordered collision suggestions for ten markers, two per shape. Each fault deletes one shape pair from all suggestions. Three demonstrations differ only by marker identifiers. Majority selects a whole ordered knowledge table for the fixed executor. All arms use three offline calls and zero downstream acquisition calls. Equal tables share one compiled replay. This is symbolic imitation with controlled omissions, not an LLM experiment.

PASS for a fault confined to the first context. Three distinct contexts recovered all five tables under the five separate interventions. Repeating the first context or deleting the pair everywhere always produced the smaller table. The audit reconciled totals for 64 R595 fixtures. The table below reports affected batches out of 512 per graph type and missing suggestions across those batches when the fault persists.

|Removed pair|Copies affected|Missing|Dense affected|Missing|
|---|---:|---:|---:|---:|
|Elaboration / Elaboration|207|2060|511|46655|
|Elaboration / Ref|228|2192|511|89531|
|Ref / Ref|184|884|511|44221|
|Constraint / View|211|992|511|86986|
|Elaboration / Filler|173|2904|512|182542|

The last pair emits two labels. Losing it damaged fewer duplicate-rich batches than any other deletion yet lost the most suggestions. Each intervention preserved the order of all surviving proposals. These are changes in proposals, not measured semantic mistakes. A uniformly suppressed rule is indistinguishable from an absent rule given this teacher alone. Use the known R595 table when available. Next test whether a second independent knowledge source can resolve shared omissions without introducing false proposals.

## Reproduction

Run from repository root. R690 uses the standard library and published graphs. R691 uses the R595 environment including NumPy and SciPy. All inputs are synthetic. The R690 workload takes several minutes.

```bash
D=$(mktemp -d)
bash scripts/run_r690.sh "$D/690"
python -S scripts/check_r690.py "$D/690"
mkdir "$D/691"
taskset -c 3 python scripts/r691.py "$D/691/run.json"
python -S scripts/check_r691.py "$D/691"
python -S scripts/check_r689.py results/r689
python -S scripts/check_r690.py results/r690
python -S scripts/check_r691.py results/r691
```
