# R334 · One targeted reply helps, twelve recover more

[Registration](../../research/R334.md) · [Tasks](tasks.jsonl) ·
[Intervals and timings](summary.json) · [Host](meta.json)

Run `bash scripts/replay_r334.sh /tmp/new-r334` with R332 and its
exclusion dependencies. Fresh synthetic blocks 33401–3, 512 tasks
each, excluding 45325 previous canonical transition tuples. Each
path independently scans the same initial 36 noisy answers. Retain
the adjacent mismatch tier from the first 1024 machines. With
eleven more random observations, R uses a final random question
and T balances leader votes over unused questions as in R333.
F freezes the leaders, A rescores the whole retained tier. N uses
R325 native weighted selection for all twelve remaining questions.
Each path uses 48 distinct questions, coupled 5% positional flips
and the same scalar executor on 128 length-70 strings.

Policy | Equivalent /1536 | Word % | Mean ms
---|---:|---:|---:
RF | 787 | 93.00 | 4.797
RA | 787 | 92.97 | 4.756
TF | 907 | 94.29 | 5.056
TA | 907 | 94.30 | 5.092
N | 1302 | 98.07 | 4.251

H06 local PASS. T changed the final question on 786 tasks.
TF gained 134 exact recoveries and lost 14 relative to RF, a
7.81-point increase. The lowest paired 99% lower bound across
blocks was 4.10 points. H09 local UNCERTAIN. Mean time rose
5.4%, but two block ratio upper bounds exceeded 1.10.

H02 local UNCERTAIN under the registered degeneracy rule. TA
changed nine model outputs relative to TF, with zero changes in
exact status. RA changed 20 relative to RF, also with zero changes
in exact status. When the chosen question splits the leaders, at
least one keeps its old minimum loss regardless of the answer.
No trailing candidate can catch it. With no split a trailing
candidate can tie only if every leader misses. Original order
then matters. The independent audit confirmed this condition
for every change. These observations do not prove equivalence.

Prefer N on this workload. It gained 404 and lost nine versus TF
descriptively. Its 1374 banks containing the complete target
machine leave 162 misses at retrieval and 72 at selection.
Next test broadening the retrieval tier only for ambiguous logs
against the same N policy, charging all routing and vote costs.
N changes both policy and backend, so a speed advantage cannot
be attributed to asking more informative questions alone.

One pinned CPU, unmanaged clock, shuffled batch-one runs. GCC
-O3 AVX2 scan, NumPy integer rescoring and C++ integer N votes.
Raw ns. Means charge the measured 172.68 ms index setup per 512
tasks, local observations, scan, selection, format validation
and execution. See summary for single-use charges and ranges.
Exclude imports, compilation, fixtures, evaluation and logging.
Independent checks covered 1536 banks, 7680 query traces and
products and 983040 predictions. No generator, energy, peak RAM,
strong teacher or H1–3 comparison in this cycle.
