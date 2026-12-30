# R324 · Where four probes matter

[Preregistration](../../research/R324.md) · [Summary](summary.json) ·
[Raw tasks](tasks.jsonl) · [Environment](meta.json)

Run `bash scripts/replay_r324.sh /tmp/new-r324` from repository root
with R322 dependencies and results. Synthetic pilot, 1536 new
canonical transition tuples after 34017 exclusions. Three seeds
32401–32403, binary minimal five-state targets. Each trace starts
with the same 24 R152 panel probes and 12 random probes. All 48
answers have matched positional flips at 5%. Score each candidate
by mismatch count. Retain the first 1024 within one of the best
score. Split questions minimize absolute vote imbalance among
unused words through length eight with weights 19 for best and
one for adjacent, zero elsewhere. Decode first minimum after 48.
No learned model, early exit or inter-task credits.

Arm | Scan after | Remaining | Covered | Exact language | Accuracy at length 70 | Mean ms
---|---:|---|---:|---:|---:|---:
B | 40 | 8 splits | 1407 | 1274 | 97.91% | 6.489
R | 36 | 4 random then 8 splits | 1375 | 1253 | 97.63% | 6.751
A | 36 | 12 splits | 1375 | 1300 | 98.10% | 7.360

H06 local PASS. With byte-identical banks, A gained 62 and
lost 15 relative to R (+3.06 points, paired 99% interval
+1.63 to +4.56). The intervention changes subsequent questions too.
B and R use the same first 40 answers. Delaying truncation
retained 32 more targets in aggregate and recovered 21 more.

H09 local FAIL. A gained 62 and lost 36 versus B (+1.69 points,
interval 0 to +3.32). Selection failures among covered targets
fell from 133 to 75, offsetting poorer coverage. But A/B time was
1.134 (1.095–1.176). Active work rose by 1.257 ms while the scan
saved 0.364 ms. Prefer B for latency. Next test native weighted
vote reduction against both policies with identical traces before
attributing this penalty to the architecture.

One pinned CPU, clock unmanaged, batch one, GCC -O3 AVX2 integer
scan and NumPy integer selection. One shuffled run per task and
arm. Raw nanoseconds include observation, scan, selection,
validation and 128 scalar predictions. Means also charge index
setup once per 512 tasks. Excludes imports, target and test creation,
logging and independent evaluation. No remote delay, peak RAM or
energy measurement. Task intervals do not capture machine variation.
Independent checks passed on 4608 banks and 589824 predictions
including exact product equivalence. H1–3 and semantic transfer
remain untested here.
