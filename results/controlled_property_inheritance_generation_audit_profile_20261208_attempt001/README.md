# Controlled property-inheritance generator/auditor resource profile — attempt 001

**Outcome: `PASS_GENERATOR_AUDIT_PROFILE_ONLY`.** This one-seed, profile-only resource run generated a temporary synthetic workload with the full per-seed amended counts and passed the committed independent auditor. It did not use registered seeds or data, load models, score labels, retain generated examples, or test H1/H2/H3.

## H / T / D / C / U

- **H:** Frozen data generation and independent audit fit within the amended CPU/RSS budget.
- **T:** Using profile-only seed `909090`, generate train/development/confirmation with counts 2,000/200/500, balanced across 16/64-entity scales, then run the independent auditor over all three temporary files.
- **D:** All partitions generate with exact counts, auditor reports zero errors, peak RSS <12 GiB, and costs fit within the 2,822.6 measured CPU-second omitted-path allowance from Amendment 005.
- **C:** One profile seed cannot measure seed-to-seed timing variation; all data are generated with the frozen code and data schema, but outputs are not task results.
- **U:** No model, prediction, task score, end-to-end runtime, extraction quality, H1/H2/H3, or historical-cause claim is measured.

## Measurements

| Phase | Worlds | Process CPU | Wall | JSONL bytes |
|---|---:|---:|---:|---:|
| Train generation | 2,000 | 2.494 s | 2.370 s | 37,420,632 |
| Development generation | 200 | 0.209 s | 0.209 s | 3,952,380 |
| Confirmation generation | 500 | 0.518 s | 0.519 s | 9,822,280 |
| Independent audit, all partitions | 2,700 | 4.900 s | 4.902 s | — |
| **Total** | **2,700** | **8.127 s** | **8.006 s** | **51,195,292** |

The audit passed with zero errors across 162,000 facts and 108,000 queries. Each scale contributed 1,350 worlds. Peak process RSS was 99,828 KiB (~97.5 MiB). The 1.5× adjusted per-seed projection is 12.191 CPU-s; projected over the five seeds it is 60.955 CPU-s. This uses 40.637 measured CPU-s of Amendment 005's 2,822.6 measured CPU-s omitted-path allowance, leaving about 2,782 measured CPU-s for all other omitted routes at the same margin, subject to their own measurements.

Only file byte counts and hashes are retained; temporary JSONL files were deleted. The SHA-256 values bind the profile-only generated files, not any registered experiment data. Runtime was Python 3.12.14 / NumPy 2.3.5 on Linux x86_64.

## Reproduction

From repository root:

```sh
python scripts/profile_controlled_property_generation_audit.py \
  --report results/controlled_property_inheritance_generation_audit_profile_20261208_attempt001/profile.json
```

The profile script refuses to overwrite an existing report. `profile.json` stores phase times, temporary-file sizes/hashes, audit totals, environment, and source hashes. Verify the archive with `sha256sum -c results/controlled_property_inheritance_generation_audit_profile_20261208_attempt001/SHA256SUMS` from the repository root.

**Gate:** generation/audit costs are now bounded for one per-seed-sized synthetic workload. The overall registered-data gate remains closed until H1 decoding and marker execution, H2 full-path serving/parsing, H3 inference, and independent replay/statistics are implemented and measured or conservatively bounded. All H1/H2/H3 task outcomes remain `NOT_RUN`.
