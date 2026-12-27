# R335 · When can late widening be skipped?

[Registration](../../research/R335.md) · [Raw shortlists](tasks.jsonl)
· [Summary](summary.json) · [Coverage](coverage.json) · [Host](meta.json)

Run `bash scripts/replay_r335.sh /tmp/new-r335` with R334 records
and R152 panel. Join by key. Synthetic replay of 33401–3, 512
tasks each. Rebuild the R334 N shortlist and all 48 replies.
The narrow tier asks the same 12 adaptive questions in every arm.
Only final selection changes. Each raw row stores 1024 ordered
machines as initial loss, ten edges and mask (one byte each).

## Exact skip rule

Let d be the final integer mismatch count of the narrow winner.
Let b be the first omitted initial mismatch count. Every omitted
candidate starts with at least b mismatches and accumulates zero
or more. If d ≤ b, none can beat the winner, including ties
because the narrow tier is an ordered prefix. Skip also when
nothing was omitted. Otherwise T scores the full list. This proves
equivalence to W on the fixed log and shortlist. It gives no
guarantee for changing questions or searching beyond 1024.

Policy | Expanded /1536 | Exact | Word % | Total mean ms
---|---:|---:|---:|---:
N narrow | 0 | 1302 | 98.07 | 4.781
W always | 1536 | 1316 | 98.38 | 6.801
T certified | 93 | 1316 | 98.38 | 4.956
R random | 93 | 1302 | 98.07 | 4.999

H09 local PASS. T matched every W model and reduced mean time
by 27.1%. All paired 99% ratio upper bounds were below 0.765.
N remains 0.176 ms cheaper per task. T fixed 16 N failures and
introduced two. H06 local UNCERTAIN. T gained 0.91 points over
matched random routing. The third block interval spanned −0.78
to +0.78 points. There are only 16 groups per block.

Post hoc, 1374 targets were already in the narrow tier, 115 were
among omitted rows and 47 were absent. Only 16 of those 115 won
after late widening. Even unconditional final rescoring cannot
recover the other 99 with this loss and order. Next test allowing
the wider list to influence questions once the narrow tier fails
to explain intermediate replies, keeping the budget at 48.

Single pinned CPU, clock unmanaged, batch one with routing groups
of 32. GCC -O3 AVX2 scan, native integer acquisition, NumPy
integer rescoring. Raw ns, one shuffled measurement per policy.
Charge each path shared observation and acquisition time, setup
per 512 tasks, selection, format checks and 128 scalar predictions.
T and R pay the 49.75 microsecond mean trigger cost. R also pays
group sampling. No import, compilation, logging, test generation,
evaluation, memory or power measurements. Timings depend on this
rescoring implementation. Independent audit checked 1572864 scores,
48 allocations, 6144 language products and 786432 predictions.
No learned calls or H1–3 comparison.
