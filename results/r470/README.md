# R470 · Recovering the reference agenda from comparison outcomes

[Protocol](../../research/R470.md) 188a56a · [Collection](meta.json)
9cbcfac · [Raw](runs.jsonl) · [Audit](summary.json) fa136d8

**H1 UNCERTAIN. H09 FAIL.** Use the known tuple rule when the
attributes and policy are available. The 27-byte lookup payload
offers no speed advantage here. This is an inverse mechanics test
on one supplied policy, not an evaluation of language comprehension.

|Method|Small exact /6144|Wide exact /6144|Median ms /256 wide groups|
|---|---:|---:|---:|
|Existing agenda|6144|6144|5.756|
|Explicit tuple|6144|6144|0.641|
|Raw difference CART|5400|5479|5.396|
|Sign CART table|5484|5656|6.588|
|Signed order induction table|6100|6140|6.544|
|All signs queried, diagnostic|6144|6144|6.434|

Exact means every candidate status matches, including deferrals.
Sign features gained 177 and lost zero wide groups, leaving 5967
unchanged. Mean improvement 2.881 pp, adjusted interval
[0.097,9.375] crosses the 5 pp target. Small groups gained 101
and lost 17. Only 7/24 sign trees recovered the full policy. Nine
satisfied reversal and 17 recognized equality. Imperfect tables
can depend on candidate order. Keep them for diagnostics only.

Signed induction recovered 22/24 policies. Seeds 47009, 47012 and
47020 each left two consistent orders. The fixed tie break picked
the true rule only on 47009. All other fits uniquely identified it.
The induced table lost 44 small and four wide groups. Mean paired
tuple minus twice induced service was −12.476 ms [−13.086,−12.035].
Even the diagnostic perfect table was slow. Python per-comparison
feature extraction and table interpretation differ from native
tuple ordering. The agenda also constructs explanations and supports
other classes. Its service time includes work beyond status output.

## Reproduction and scope

From the repository root on Linux with [recorded versions](meta.json).

```sh
python scripts/verify_faustus_agenda.py
python scripts/verify_faustus_agenda_wiring.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/r470.py /tmp/new470
python scripts/report_r470.py /tmp/new470
```

Both existing checks passed. Reanalysis from runs.jsonl in a fresh
directory reproduced summary.json byte for byte. Single Xeon Platinum
8573C core 0, unmanaged reported 2300 MHz. CPython integer features,
sklearn 1.8.0 float32 training inputs. Seven shuffled service repeats
on wide groups, one small sanity pass. Median of fit medians above.
Paired median speed contrasts and group accuracy differences resampled
over 24 seeds, 20000 draws, two 97.5% intervals. One teacher shared
by all fits. No inference over policy families.

The existing [agenda](../../experiments/faustus_minimal/AGENDA.md)
supplies reference decisions. Candidate triples contain feature count,
recency and focus, all nonnegative integers. All records are valid
and share a reference. Higher count, lower recency then higher focus
wins. Tied leaders defer. A, R and D mean accepted, rejected and
deferred. For each seed 64 distinct ordered pairs provide labels
0 for right, 1 for tie and 2 for left. Small groups can repeat
attributes. Exclude training pairs and reverses from each test group.
Every fourth group forces a top tie. The wider test changes group
size and attribute range together. This study does not separate them.

The raw tree uses left minus right features. The sign tree uses
only directions. Both use the same sequential winner and tie loop.
The sign tree is evaluated offline on all ternary triples in ascending
lexicographic order. Induction searches six permutations times eight
directions. The diagnostic asks the teacher about every sign pattern.
No sklearn calls in service. The audit checks all 48 grammar tables,
answers, held-out pairs and table executions. Median label cost was
0.571 ms, raw fit and extraction 1.838 ms, sign fit and rendering
1.267 ms and signed enumeration 0.287 ms. Times exclude common
synthetic data, conversion of table lists to bytes, interpreter
binding and audit. Payload excludes runtime objects. No total
deployment, memory, neural H2/H3 or R75 semantic claim.

Next use distinguishing pair queries to resolve ambiguous orders
and emit the signed tuple descriptor directly. Compare against the
known rule and exhaustive induction with equal query access. Do
not train a generator for a rule already supplied in production.
