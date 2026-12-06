# R66b result: fixed-program scale screen

**Status: PASS on the preregistered scale-screen gates.** This is evidence about one synthetic, one-step relation-composition program and the R65 v3 teacher-derived marker-passing table. It is not broad evidence for H2, does not test H1 or H3 against a simple neural baseline, and does not establish why earlier historical systems failed.

## Question and design

With the hidden rule program fixed to seed 6530, does the extracted 16-rule table retain answer quality and at least 2× complete-request throughput against its frozen query-marked R-GCN teacher as graph size rises? Fresh data (seed 8666) contained 100 graph clusters at each N={32,64,128,256,512,1024}, 8 balanced queries per cluster. Three fixed teacher seeds (41,53,67) were evaluated. The paired bootstrap resampled graph clusters within size (10,000 draws, seed 8667). Gates were frozen at teacher accuracy ≥95%, student within 1 percentage point of teacher, bootstrap upper 95% bound for teacher-minus-student ≤1 pp, and student throughput ≥2× teacher for every seed-size cell.

## Result

All 18 seed-size cells passed. Student/oracle accuracy was 100% in every cell. Teacher accuracy ranged from 99.625% to 100%. Student-minus-teacher point retention was therefore at least as good as the teacher; paired cluster-bootstrap intervals for teacher-minus-student ranged from [-0.875, 0.000] pp. Complete-request throughput ratios ranged from 3.79× to 12.02× (median 7.46×). The lowest ratio occurred at N=1024 (3.79×, seed 53); every registered cell exceeded 2×.

At N=1024, isolated worker peak RSS including process startup and artifact loading averaged 238,476 KiB for the teacher and 12,288 KiB for the table route (19.4× lower); this was descriptive, non-gating, and measured on this CPU software stack. The three teacher checkpoints total 530,469 bytes; extracted rule JSON is 12,080 bytes (the runtime table itself is 129 bytes per seed in R65 accounting). Training of the teacher checkpoints took 701.61 seconds total. Extraction wall time was not recorded, and energy was not measured.

## Validity and limits

Independent data audit passed; all extracted tables matched the generated oracle; there was no entity overlap with R65 train/dev/confirmation. Independent outcome replay verified 600 clusters / 14,400 prediction rows with zero errors and replayed every saved bootstrap draw. The six-route RSS audit passed with complete seed/route coverage and matching artifact hashes. The adjudicator output is frozen at `evaluation/adjudication.json`.

Throughput was measured on one Linux x86_64 CPU environment with Python 3.12.14, PyTorch 2.6.0+cpu, NumPy 2.3.5, FP32, one thread, batch size 1, and deterministic alternating route order. The CPU is an AMD EPYC 9V74 80-Core Processor with five visible virtual CPUs under KVM; current-frequency and governor files report that cpufreq metadata is unavailable, and no energy meter was available. Thus the ratio is a within-backend, same-host comparison and not a hardware-independent architectural law. The task has only eight queries per synthetic graph and an exact symbolic rule oracle; it avoids language understanding and difficult knowledge acquisition. The positive result shows that this compiled mechanism scales acceptably on this generated family, not that it beats a comparably trained MLP or generalizes to natural data.

## Reproduction and artifacts

See `README.md` for frozen commands and `../../research/R66B_R65_RULE_SCALE_PREREGISTRATION.md` for the protocol. Inputs, raw predictions, per-cell timing samples, bootstrap draws, audits, memory measurements, and checksums are retained in this run directory. Invalid R66 attempts and all R66b verifier/adjudicator failures remain archived separately. No failed attempt was used as performance evidence.

**Next:** preregister an H3 comparison on the same graph task between marker passing and a small direct-input MLP, with equivalent input access, train/dev/confirmation splits, multi-seed uncertainty, and end-to-end request costs. Keep the broader goal ACTIVE.

## Frozen reproduction command

```bash
/tmp/r65env/bin/python scripts/adjudicate_r66b_scale.py \
  --metrics results/r66b_r65_transfer_scale_20261206_r1/evaluation/metrics.json \
  --bootstrap results/r66b_r65_transfer_scale_20261206_r1/evaluation/paired_bootstrap.json \
  --data-audit results/r66b_r65_transfer_scale_20261206_r1/data_audit.json \
  --outcome-audit results/r66b_r65_transfer_scale_20261206_r1/evaluation/independent_verification.json \
  --memory-audit results/r66b_r65_transfer_scale_20261206_r1/memory/independent_verification.json \
  --memory results/r66b_r65_transfer_scale_20261206_r1/memory/measurements.jsonl \
  --report results/r66b_r65_transfer_scale_20261206_r1/evaluation/adjudication.json
```

Accepted raw metrics, predictions, bootstrap, audit reports, memory measurements, and the adjudication are retained alongside their source hashes. The corrected adjudicator and the frozen input hashes are recorded in `AMENDMENT_004_SHA256SUMS.txt` and `AMENDMENT_003_SHA256SUMS.txt`; the successful output was written only after correction commit `501e5dc`.
