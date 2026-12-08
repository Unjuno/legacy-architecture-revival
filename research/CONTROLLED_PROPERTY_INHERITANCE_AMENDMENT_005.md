# Controlled property-inheritance study — Amendment 005: H2 budget sample

Registered 2026-12-08 after forced-full resource profile attempt 003 and **before registered data generation, label access, model fitting, or task scoring**. It supersedes only Amendment 003's H2 KB sample counts. The five seeds, per-seed train/dev/confirmation world counts, H1/H3 workload, H2 Q cells, model revisions, hypotheses, and quality thresholds remain unchanged.

## Evidence and reason

With the forced output bounds in Amendment 004, T5 CPU medians were 1.5399 / 4.5612 / 15.4647 seconds for Q=1/4/16 and 46.7134 seconds for a 24-record full-KB extraction. Applying the current H2 sample (20 dev + 50 confirmation KBs per seed; 350 total) yields a measured H2 lower-bound projection of 23,897.7 CPU-seconds before H1/H3 and other paths, so it cannot meet the 21,600-second total cap.

## Revised H2 sample

- Use **5 small development KBs and 5 small confirmation KBs per seed**, each selected without replacement from the permitted 16-entity partition using the Amendment 003 hash-seeded PCG64 sampler; sort chosen world indices.
- Across five seeds this is 25 dev and 25 confirmation KBs, 50 total. For each selected KB, execute Direct D once for each Q={1,4,16} and perform one C full-story extraction. No replacement/oversampling is permitted after outputs are inspected.
- Preserve all registered query rows per selected KB and paired C/D comparisons. The H2 cluster bootstrap resamples KB worlds within seed, then seeds; no query-level pseudoreplication.
- If the frozen paired confidence intervals cannot resolve the 1 pp quality margin or 2× throughput threshold, report H2 `UNCERTAIN`. Do not enlarge the H2 sample or weaken thresholds after seeing results. H1 and H3 continue to use every world in their registered partitions, independently of H2 sample selection.

## Resource bound

Using attempt 003's forced-full medians, this schedule projects 50 × (21.565 CPU-s direct across three Q calls + 46.713 CPU-s extraction) = 3,413.9 H2 CPU-seconds. Add Amendment 003's attempt 002 non-T5 component projection of 8,163.5 CPU-seconds: subtotal 11,577.4, or 17,366.1 with the 1.5× margin. The remaining margin-adjusted headroom is 4,233.9 CPU-seconds. Since the decision rule applies the same 1.5× factor to omitted costs, those paths may consume at most 2,822.6 measured CPU-seconds in aggregate (and less if a path-specific bound needs a larger factor). Generation, independent audit, executor/decoder, inference, replay, and statistics still require measurement or conservative upper bounds. This arithmetic is a pre-data projection, not an executed-study result.

## H / T / D / C / U

- **H:** This smaller H2 sample may allow the five-seed candidate to fit the 21,600 CPU-second budget while retaining independent per-seed H2 evidence.
- **T:** Recompute the frozen budget using attempt 003's forced-full CPU measurements and add bounded costs for all omitted paths before any data generation.
- **D:** Budget gate passes only if the complete projected workload plus 1.5× margin is ≤21,600 CPU seconds and projected/observed peak RSS <12 GiB. The H2 result itself can still be `UNCERTAIN` if 25 KB clusters cannot resolve its quality/speed gates.
- **C:** The small H2 sample has low cluster count and may yield wide intervals; forced-max generation is conservative relative to early-EOS operation.
- **U:** No H2 quality, teacher adequacy, extraction validity, H1/H3, end-to-end benefit, or historical failure cause is established by this amendment.
