# R120 independent draws and R121 replay

R120 used commit f474463. Each of three random streams sampled 512 distinct targets from the same grammar. The 1,536 development rows represent 1,523 distinct structures. Repeated targets share query seeds. Analyze each block separately. No test split or trained generator was used.

At 24 calls the active policy recovered 1,522 languages versus 692 random. There were 830 gains, zero losses, 692 shared successes and 14 shared errors. Unique candidates increased from 482 to 1,509. Paired gains in percentage points with 95% intervals were 54.49 [50.20,58.79], 55.08 [50.78,59.38] and 52.54 [48.24,56.84]. All pass the registered acquisition criterion. At 32 calls active recovered every sampled target. This assumes noiseless membership access and coverage by the finite grammar.

Q24 median cumulative times were 15.41–17.28 ms active and 0.50–0.60 ms random. These include intermediate gold checks and table lookups, exclude random permutation setup and cannot establish deployment speed. The run consumed 45.46 CPU s and 166,164 KiB peak RSS. Grammar setup was included without a separate timer. Clock and thread controls were unrecorded. The verifier's protocol filename was corrected after scoring and chosen IDs are now checked. It shares R110 grammar and equivalence code.

Reproduce from repository root with a fresh output directory and installed R110 dependencies.

```sh
p=experiments/faustus_minimal/dfa_reconstruction/r120_adaptive_membership_replication.py
python "$p" build --out replay/tasks.json
python "$p" run --data replay/tasks.json --out-dir replay/run
python scripts/verify_r120_adaptive_membership_replication.py --data replay/tasks.json --summary replay/run/summary.json --routes replay/run/routes.json --out replay/audit.json
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python experiments/faustus_minimal/dfa_reconstruction/r121.py replay/run/routes.json replay/replay.json
```

## R121 exploratory replay

Both runs matched every recorded question and decoded structure. The first ran alongside verification. The second ran separately with the same command and isolated.json as output. On Xeon Platinum 8573C with Python 3.12, NumPy, batch one, integer counts and uncontrolled frequency, the separate run reduced block median acquisition time from 19.77–20.26 to 0.92–1.23 ms. Both use simulated DFA execution. The faster selector uses the shared 56,014 by 511 byte matrix (28,623,154 bytes) in addition to packed filters. This is a construction speedup over the same active algorithm. No generator calls or learned teacher comparison occurred. The protocol and code were committed after measurement. Raw times are in ns. Below are median paired ratios with task bootstrap 95% intervals, setup CPU seconds and total CPU seconds.

- r121 [(11.95, [10.01, 14.85]), (14.58, [12.27, 23.38]), (17.66, [12.64, 22.29])] 6.412329929999999 69.340808443
- isolated [(14.71, [12.01, 18.37]), (18.48, [14.18, 21.72]), (18.54, [15.27, 22.05])] 4.159522909 41.90169105
