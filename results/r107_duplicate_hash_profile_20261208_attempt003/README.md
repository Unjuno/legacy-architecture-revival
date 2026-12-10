# R107 duplicate-prefilter shape profile — attempt 003

**Status:** exploratory, shape-only. This is not a full split duplicate audit, a registered-data result, or an H1/H2/H3 test. R107 remains `NOT_PREREGISTERED`; no registered graph, label, or model was created.

## Question and method

- **H:** The independent role-colored Weisfeiler–Lehman (WL) prefilter can hash one proposed R107-sized graph cheaply enough to make a 1,500-record split audit plausible on this host.
- **T:** Construct deterministic synthetic records with 80 nodes, 12 marker origins, 16 candidate targets, and 160 or 640 primitive facts. Run the auditor's `_role_wl_hash` with two warmups and seven measured repeats; report median, maximum, process high-water RSS, and a simple 1,500× single-record projection. No generator, label oracle, or registered rows are used.
- **D:** Exploratory only; no preregistered performance threshold exists. Attempt 003 observed medians of 2.368 ms (160 facts) and 3.823 ms (640 facts), corresponding to naive homogeneous projections of 3.55 s and 5.73 s for 1,500 hashes. Process HWM was 36,636 KiB. These are descriptive single-process measurements, not a pass/fail.
- **C:** WL hashing cost depends on topology and implementation/backend. The modular-stride fact pattern is artificial; batch behavior, generator cost, collision buckets, and exact VF2 cost may dominate. Hash equality is only a prefilter, not proof of isomorphism.
- **U:** One host, one Python/NetworkX environment, seven timed repetitions, and synthetic topology. Attempt 003 was not independently reviewed. NetworkX 3.7 emits a directed-WL version-change warning; WL is only used to bucket candidates before exact VF2.

## Measurements

| Shape | Facts | Distinct sources | Directed endpoint pairs | WL median | WL max | 1,500× projection |
|---|---:|---:|---:|---:|---:|---:|
| sparse | 160 | 80 | 159 | 2.368 ms | 3.866 ms | 3.551 s |
| dense | 640 | 80 | 319 | 3.823 ms | 5.076 ms | 5.734 s |

Worst-case pair count for 1,500 items is 1,124,250 if no prefilter separates candidates. The script reports zero exact VF2 calls only under the hypothetical condition that all WL hashes are unique; the worst-case identical-hash bucket still admits the all-pairs count. No realistic bucket occupancy or VF2 runtime was measured. The 1,500× projection is not a mixed-density estimate: the draft specifies 250 sparse and 250 dense graphs per split (500 total), so a 1,500-record collection is only the three-split aggregate. The actual aggregate projection cannot be calculated by simply multiplying one timing by 1,500 because it has two densities.

## Reproduction

From the repository root:

```bash
python scripts/preflight_r107_duplicate_hash_cost.py --output /tmp/r107-wl-report.json
```

The script refuses to overwrite its output. Timings vary; compare status, shape fields, and role-WL keys rather than expecting byte-identical timing values. Python 3.12.14 and NetworkX 3.7 were used for the archived report. Runner source is snapshotted and hash-bound in `source/`.

## Next

Before any registered split generation, measure complete collection-level hashing and realistic exact-VF2 bucket cost on temporary records, then bind those costs into the total resource gate and obtain independent exact-commit review. This archive does not clear those gates.
