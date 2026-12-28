# R483 · Joint adoption constraint under two noise laws

[Protocol](../../research/R483.md) d1744855 · [Optimizer](../../scripts/r483.py)
05ba65b0 · [Exact replay](summary.json) b6d147aa

**UNCERTAIN under the registered bound.** The lowest upper bound
was 60.9133% at μ = 0.10. No witness met the two margins. The
separate [R484 refinement](../r484/README.md) resolves feasibility.

|μ|Independent correct / attempts|Independent wrong / installed|Uniform pair correct / attempts|Uniform pair wrong / installed|
|---|---:|---:|---:|---:|
|0.05, 0.10|52.52%|0.814%|62.5%|1.818%|
|0.15 to 0.30 tested|42.02%|0.661%|50%|1.370%|
|0.40|26.26%|0.480%|31.25%|0.885%|

Use the R480 uniform 48-rule model, nine strict comparisons and
one deterministic tie check. I denotes independent 5% reversals.
P gives 75% clean and divides 25% equally among 45 pairs. Each
slot has the same 5% reversal probability. Let C and E be correct
and wrong joint probabilities per attempt, with subscripts I or P.
Conditional error <=1% requires 99E <= C for both channels.

For feasible policies C_I <= 2C_I − 99E_I − 99μE_P + μ because
99E_P <= C_P <= 1. Maximize the right-hand side over all policies.
The leaf reward before the additive constant is the R480 price-one
reward minus a nonnegative penalty. A terminal candidate with
positive reward must already have been the unique positive R480
candidate. Thus its 53136 retained multisets suffice. A target
disagreeing in one strict slot matches the pair containing that
slot and the tie. Two disagreements require exactly that pair.
Zero disagreements match the clean component only. Their integer
weights are respectively 1, 1 and 135 over 180. These weights
depend on counts, preserving R480's multiset recursion. Under P
and I no answer ordering improves the likelihood for a fixed path.

```sh
taskset -c 0 python -S scripts/r483.py /tmp/new483
python -S scripts/report_r483.py /tmp/new483
```

Uses R480 leaves. Filenames index 20μ. Python 3.12.14 arbitrary
precision integers and fractions, same machine as R482. All seven
exported objectives matched independent packed execution on every
order and reversal mask. Counts index I and P then correct, wrong,
held. Outcome byte convention follows R480. No timing inference.
