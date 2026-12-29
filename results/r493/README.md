# R493 · Four adaptive comparisons with the first six fixed

[Protocol](../../research/R493.md) 7943b169 · [Search](../../scripts/r491.py)
b0a585d3 · [Host](meta.json) · [Flat audit](audit.json) fa11fb3f

**UNCERTAIN.** The R492 prices give an initial 83.3973% upper
bound. The tightest of 18 proposals (iteration 15) bounds feasible
independent correct adoption by 67.506% (rounded up). The next
price vector repeated. This cannot exclude 60%. The maximizing
policy fails the joint target.

|Replay law|Correct per attempt|Wrong among installed|
|---|---:|---:|
|Independent 5%|71.048%|0.911%|
|Assignment maximizing 99E − C|76.354%|4.183%|
|Assignment minimizing C|72.500%|1.416%|

C and E are correct and wrong per attempt for the specified law.
An infeasible policy can exceed the bound on feasible policies.
Use the R492 objective, uniform targets, 52 paired laws, price
scale 5000 and 11 questions including a tie guard. The first six
questions come from R481. Only the final four strict comparisons
and adoption rule change. Exact finite-model results only.

## Replay

From the repository root with R481 and R492 archives.

```sh
g++ -O3 -std=c++17 -Wall -Wextra -Werror scripts/r488.cpp -o /tmp/r493
g++ -O3 -std=c++17 -Wall -Wextra -Werror scripts/audit_r493.cpp -o /tmp/check493
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/r491.py /tmp/new493 /tmp/r493 four
python -S scripts/check_r489.py /tmp/new493 6 /tmp/check493
```

GCC 14.2.0, Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, Xeon
8573C core 0 reported 2300 MHz unmanaged. Search including R492
parity took 52.55 s once without compilation, imports, final writes
or audit. The recorded revision includes the checker commit made
during collection. Search code was unchanged. The flat checker
precomputes 26^4 suffix masks, enumerates 29,246,464 terminal
histories and reduces sibling pairs bottom-up. It matched the R492
scalar audit byte for byte, then verified all 64 new prefix scores.
Packed replay matched all prefix scores over 98304 cells. Logs,
prices and outcome bytes follow R491. No timing gate, population
interval or claim about real semantic extraction.
