# R269 · Direct selection remains borderline

**Keep compilation as the reference.** Registered quality PASS was
sensitive to bootstrap simulation error. Cost UNCERTAIN. Both were
required for switching. [Protocol 76f71b6](../../research/R269.md) ·
[summary](summary.json) · [pairs](runs.jsonl) · [metadata](meta.json).

|After four matched questions|Uniform length-70 accuracy|Exact /384|Extra ms|Build ms with shared setup|
|---|---:|---:|---:|---:|
|First minimum|96.934%|236|1.694|25.658|
|R250 compilation|97.154%|234|3.316|27.280|

Direct minus compiled was −0.2207 pp. The registered 10,000-draw
97.5% interval [−0.4977, 0.0519] barely cleared −0.5. Direct improved
16 tasks and hurt 36 with 332 ties. Seed differences were −0.670,
+0.139 and −0.131 pp. In a **post hoc** [stability check](sensitivity.json)
only 7 of 20 additional batches of 10,000 draws cleared the margin.
Their pooled 200,000-draw interval [−0.5023, 0.0542] crosses it.
These are repeated draws from the same data, not new task evidence.

The time ratio was 0.9405 [0.9264, 0.9543]. Mean savings of 5.95%
did not establish the required 5%. Both arms pay 22.375 ms mean
common search and 609.91 ms setup divided by 384. Cold means were
633.98 and 635.60 ms respectively. A further 36.413 s spent screening
rejected cases is reported separately. Of 4,729 attempts the first
128 ties per seed qualified. No teacher bank was built for screening.
A unique minimum would outweigh all 15 alternatives at odds of 19:1.

On 24,576 separate words, teacher, direct and compiled accuracy were
97.144%, 96.965% and 97.062%. After probing 285 banks collapsed to a
single winner. The comparison concerns construction. No serving speed,
arm-specific peak memory or energy claim. H1/H2/H3 NOT_RUN.

## Reproduce

Run `bash scripts/replay_r269.sh /tmp/new-r269` with assertions enabled.
Screening launched at d89ce19. The paired runner and audit used
83d40dc. A pinned CPU, uncontrolled clock, batch one, GCC -O3 AVX2
POPCNT search and integer Python/NumPy compilation. Screen metadata
includes both target sampling and logging. Paired times include validation
and exclude independent replay. Checks reproduced selection order,
initial candidate losses, all four answers, both tables and the three
held-out prediction streams. Reanalysis matched summary.json bytewise.

Next test whether only remaining ties benefit from extra information
by comparing one additional identifying probe with R250 compilation,
charging both routes and reporting effects across the full cohort.
