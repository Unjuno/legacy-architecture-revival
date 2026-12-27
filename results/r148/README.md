# R148 component swaps — UNCERTAIN on five-point contrast

[Plan](../../research/R148.md), runner 793dd67. R147 development replay. B and D denote one and eight training panels. T replaces transitions, M replaces acceptance bits. Counts of equivalent languages among 768 and descriptive mean agreement on all length-64 binary strings.

|Intervention|B exact|B agreement|D exact|D agreement|
|---|---:|---:|---:|---:|
|None|0|54.32%|0|61.11%|
|Gold T|75|55.07%|71|63.08%|
|Gold M|0|56.16%|1|57.44%|
|Other T|0|53.95%|0|60.74%|
|Other M|0|50.63%|0|49.78%|
|Classical T|25|53.17%|21|62.52%|
|Classical M|0|56.37%|0|55.76%|
|Empirical M repair|0|71.31%|1|71.06%|

Full gold recovered 768. Intact classical A recovered 224 with 86.77% agreement. D gold T minus gold M paired gains in pp were 10.16 [6.64,14.06], 10.55 [7.03,14.45], 6.64 [3.52,10.16]. The third lower bound misses five. Gold substitutions are diagnostic. A state number may have a different meaning across machines.

**Fixed-transition limit.** Each target is a reachable minimal four-state DFA. An equivalent complete four-state machine must also be reachable and minimal, since deleting unreachable states or merging indistinguishable states would contradict minimality. Matching states reached by the same input then gives a bijection preserving start, transitions and acceptance (otherwise some continuation distinguishes the languages). We checked every start-preserving permutation of the four states. Zero B tables and only one D table matched the target transitions up to renaming. Thus no mask-only repair can recover more than zero B or one D on these rows. Empirical majority reached both ceilings. All D tables were reachable, so reachability alone is insufficient. This bound concerns the frozen tables only.

Independent replay checked 13824 machines, all 16 masks for each empirical repair, short-word equivalence through length eight and backward length-64 counts. Audit arrays contain exact count, strict validity and mean agreement. Contrasts give fractional difference, limits, gains and losses. Xeon Platinum 8573C, Python 3.12.14, integer CPU, one thread, runner 12.23 process seconds. No speed comparison. Next isolate how well the observations recover masks when transitions are correct.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python experiments/faustus_minimal/dfa_reconstruction/r148.py /tmp/new148
OPENBLAS_NUM_THREADS=1 python scripts/check_r148.py /tmp/new148
```
