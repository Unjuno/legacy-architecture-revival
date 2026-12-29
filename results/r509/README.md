# R509 · Should the selector know the candidate count?

**UNCERTAIN at the 1 pp gate.** [Plan](../../research/R509.md)
7c46dfaa · [builder](../../scripts/r509.py) a9475d15 · [independent
check](../../scripts/audit_r509.py) 0233a370 · [results](report.json)
· [runs](runs.jsonl) · [training counts](counts.json) · [host](meta.json)

|One extra question|Training sizes %|Unseen sizes %|
|---|---:|---:|
|None|81.518|80.605|
|Fixed early priority|84.731|83.369|
|Fixed closest balance|84.517|83.836|
|Exact extension split|84.807|84.146|
|Frozen switch|85.717|84.687|
|Conditional mean table|86.322|85.205|
|R507 six-way model|84.463|83.103|
|Multi-size MLP|86.744|86.034|
|Best branch knowing hidden order|95.489|95.489|

Every evaluation graph is new. Training sizes are 2, 6, 16, 64.
Unseen sizes are 4, 12, 32, 128. Average sizes equally within each
graph, then average across 512 graph signatures. Multi-size minus
switch was +1.027 pp (97.5% paired interval +0.614 to +1.431)
and +1.347 pp (+0.869 to +1.810). Both intervals exclude zero.
Neither establishes a full point. At size two the switch slightly
leads (93.70% vs 93.66%). At 64 the MLP leads 85.64% to 83.48%.
The lookup falls back to the switch on 21 graphs. Its advantage
over the switch is descriptive. No held-out graph was used to tune
the switch, which was fixed from R508.

The network emits one question from the 14 missing pairs. It uses
the same eight R504 closure features and log base two of group size.
Compared with R507, training volume and hidden width also change,
so this does not isolate a causal effect of the size feature alone.
One truthful answer and the same R502 balance rule builder produce
a classical eight-byte priority descriptor. No model is used for
subsequent decisions. Probabilities use the [R507](../r507/README.md)
common-winner count over all uniform subsets. The independent audit
checks signed counts for all 1024 training and 512 test graphs,
signature exclusion, answer-conditioned rebuilds and key choices.
Each count row lists no question then the 14 R507 branches.
Raw predictions are zero-based indices into the latter. The four
training count rows per graph and eight test rows follow report order.

Single pinned CPU 0, Xeon 8573C, reported 2300 MHz unmanaged.
Python 3.12.14, NumPy 2.3.5, sklearn 1.8.0, float64, integer counts.
Reweighting archived training programs took 5.916 s, features 0.208 s,
table fitting 0.034 s, neural fits 2.796–3.043 s each (fixed epoch
warnings saved). Test generation took 0.334 s. Median Python selection
per graph and size was 21.92 µs for the switch, 66.98 µs for lookup
and 47.34–47.60 µs for multi-size fits. One shuffled measurement per
input. These exclude shared earlier work, response, rebuild and service.
No amortized speed advantage over the switch. See [R510](../r510/README.md)
for native costs. Only clean synthetic evidence, with the same training
set across fits. No inference about natural text or new field counts.

    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    python scripts/r509.py /tmp/new509
    python scripts/audit_r509.py /tmp/new509
    python scripts/audit_r509.py results/r509 | cmp - results/r509/report.json
