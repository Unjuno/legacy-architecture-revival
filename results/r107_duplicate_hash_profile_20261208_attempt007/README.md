# R107 temporary duplicate-profile estimate — attempt 007

**Status:** prototype-only resource estimate on synthetic noise-only shapes. IDs use temporary fit seed roots 900000+, outside the quarantined `107xxx`/`307xxx` namespaces. No candidate labels, model, or official corpus were created. This is not a final resource gate because the generator remains unreviewed and disabled. Do not reuse these IDs; see the [namespace notice](QUARANTINE_NOTICE.md).

## H / T / D / C / U

- **H:** A varied-topology WL+VF2 scan at the intended aggregate shape (750 records per density, 250 per split) remains within a modest standalone runtime in this process.
- **T:** For each density (160/640 facts), profile 24, 250, and 750 synthetic records with 0% and 10% exact injected copies; run 3 repetitions. Use deterministic temporary IDs under 900000+, not either quarantined seed namespace.
- **D:** At 750 records: no-copy median scans were 1.492 s sparse and 4.049 s dense; with 10% injected copies, 2.133 s and 5.552 s. The latter returned 75 exact duplicates per density. Three repeats; process HWM 81,052 KiB.
- **C:** Graphs contain noise-only facts, not the ten planted witnesses; 10% duplicates are injected exactly. Real witness topology, duplicate buckets, generation, serialization, label extraction, and data validation can change cost.
- **U:** One host/backend, three repeats, synthetic IDs and facts, no model/inference path, no source review. This estimate remains quarantined from architecture or quality claims and is not enough to clear total budget.

The all-pair count at 750 records is 280,875. In these synthetic cells, WL keys were unique at 0% duplicates and maximum bucket size was two at 10%. These fixture outcomes do not estimate real collision frequency.

## Reproduction

```bash
python scripts/profile_r107_duplicate_varied_shapes.py --output /tmp/r107-profile.json --max-n 750 --repeats 3
```

Runner source and raw JSON are hash-bound in this archive. Keep this result as a resource-planning prototype only. Fresh production seed ranges must be set after review and must not be pre-inspected.
