# R273 · Compiler savings disappear across the whole population

**Preservation PASS, build time FAIL.** The grouped path matched
every reference bank and table. Mean grouped/reference build time
ratio was 1.0015 (paired 97.5% interval 0.9775–1.0250). This excludes
the registered 5% saving. It does not establish a slowdown.

|Route|Uniform length-70 accuracy|Exact /1536|Build ms|Selection stage ms|
|---|---:|---:|---:|---:|
|R250 reference|99.508%|1451|11.597|0.232|
|R272 grouped|99.508%|1451|11.614|0.105|
|First minimum|99.465%|1450|11.507|0.008|

Only 145 tasks required the four extra answers and only 35 still
needed voting. On those 35 the grouped compiler stage averaged
2.084 ms versus 7.584 ms for R250. Direct differed on 16 tasks
overall. Its accuracy on the 35 was 91.802% versus 93.669% compiled.
These are descriptive subsets.

The reference acquisition phase averaged 10.586 ms, 91.3% of total.
Compilation took 2.00%. Even zero compiler time could save at most
that fraction holding all other stages fixed. Measured acquisition
varied by more than the compiler savings between arms. Each route
averaged longer when run first than last despite cyclic balancing.
Keep the reference for general use. Target acquisition next by
separating the initial scan, adaptive questions and final refresh
before selecting another optimization. This limit concerns this
workload and cost breakdown only.

All 4,608 builds passed scalar replay of recorded answers, candidate
losses, any additional adaptive choices, packed banks, serialized
tables and uniform agreement counts. The exposure and output checks
do not independently enumerate the initial catalogue. The 200,000-draw
stratified summary reproduced byte for byte.

## Reproduce

Run `bash scripts/replay_r273.sh /tmp/new-r273` with assertions enabled.
[Protocol e933263](../../research/R273.md) · [raw](runs.jsonl) ·
[summary](summary.json) · [host](meta.json). Runner 13abea1.

Each of 1,536 fresh tasks runs all three builds independently. No
screening for difficulty. The same R263 certified acquisition, R269
deferred ranking and R266 adaptive questions are used in each.
Questions after the initial shortlist occur only for tied minima.
Trace and intermediate evidence are stored once after equality checks.
Times start before initial acquisition and include target replies,
validation and binary model serialization. Stage order is acquisition,
conditional questions and rescoring, compiler or direct choice,
and validation. JSON logging, target sampling, research checks and
native source compilation are excluded. Single-load estimates charge
the measured library and index initialization to each build. The
main comparison amortizes that load across 1,536 builds and charges
the grouped library separately.

One pinned CPU, uncontrolled clock, batch one, Python and NumPy,
GCC -O3 AVX2 POPCNT acquisition and -O3 POPCNT compiler, integer
scoring, cyclic arm order. Peak RSS is for the entire experiment.
No serving, per-arm memory or energy comparison. H1/H2/H3 NOT_RUN.
