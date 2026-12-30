# Off-grid uncertainty and the cost of rebuilding features

[R710 protocol](../../research/R710.md) · [report](report.json) · [R711 protocol](../../research/R711.md) · [report](../r711/report.json)

After [R709](../r709/README.md), we held out five error-rate pairs. All arms use the same 32 calibration tasks and 20 queries per episode. Each query supplies eight observations and one unseen execution bag. No verifier at inference. Across 750 independent synthetic episodes the first-choice results were

|Posterior scorer|Exact / 15000|Firing correct / 15000|Mean ms per episode|
|---|---:|---:|---:|
|Fixed noise|7286|11972|1.717|
|Select one regime|7387|12014|1.752|
|Average five|7477|12062|1.741|

R710 FAIL. Selection minus averaging lost 0.60 percentage points (97.5% interval −0.947 to −0.267), within the one-point tolerance. Its time ratio was 1.006 (0.991–1.023), missing the required 0.90. Switching to selection corrected 226 rules and broke 316, with 14,458 unchanged correctness outcomes. For firing the counts were 187, 235 and 14,578. One unseen bag hides many structural errors. Both paths still compute all calibration likelihoods. Median calibration alone took about 0.96 ms. Selecting a regime only reduces query work.

R711 PASS on the same inputs. Keep averaging and change only the encoder. Enumerate all 441 sorted bags over five markers of lengths three through six. Each bag and observed bit indexes a 15 by 4 one-hot contribution to confusion counts. Eight contributions fit in uint8. Every entry matched the reference and all repeated compiled choices and firing outcomes matched the archive. Numeric payload is 52,920 bytes plus a Python index and array overhead. This table grows combinatorially with vocabulary. Peak RAM was not measured.

Across seeds, mean episode times were 1.680–1.915 ms dense and 0.336–0.359 ms cached before setup. Setup took 1.65–2.91 ms once per seed. Dividing setup by measured mean savings and rounding up estimates parity at 2–3 episodes. Charging one build per 150 episodes gave 4.70–5.15× speedup. This warm-process estimate excludes independent audit, simulation and startup. The improvement includes Python loop elimination and narrower counts. No generative calls, no teacher or neural comparison, no H2/H3 decision. Next compare this optimized baseline to a learned structure decoder given identical panels and a common compiled executor.

## Reproduction

R710 generation 89976322, R711 5a203f66. AMD EPYC 9V74 CPU 2, uncontrolled clock, single thread, CPython 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0 imported by R707. Binary64 likelihoods. Three rotated repetitions per episode, median before averaging. R710 records nanoseconds for calibration, scoring through compilation, and fact encoding through execution. R711 records total nanoseconds and reads committed R710 results. Timings vary. Seeds 71001–71005 reconstruct all inputs. R710 checker uses scalar pair membership and beta integrals.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
mkdir "$D/710" "$D/711"
taskset -c 2 python scripts/r710.py "$D/710"
python scripts/check_r710.py "$D/710"
taskset -c 2 python scripts/r711.py "$D/711"
python scripts/check_r711.py "$D/711"
python scripts/check_r709.py results/r709
python scripts/check_r710.py results/r710
python scripts/check_r711.py results/r711
```
