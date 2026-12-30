# Routing, provenance and active rule acquisition

[R727 protocol](../../research/R727.md) · [routing data](report.json) · [R728 protocol](../../research/R728.md) · [probe data](../r728/report.json)

## R727 | Distributing paths changes the meaning of success

We kept [R726](../r725/README.md)'s 32 marker paths and rule assignments. Only endpoints changed. Each row has 1500 episodes. Counts below use integration-selected rules. Raw axes are concept count, R726 method order, then global firing agreement, occupied-concept agreement, exact evidence agreement and predicted event count. Conditional totals restrict to nonempty target evidence.

|Available concepts|Global|Occupied concepts|Exact evidence|Exact on nonempty targets|
|---:|---:|---:|---:|---:|
|1|1494|1494|680|679 / 1495|
|4|1455|798|680|653 / 1460|
|16|1192|742|718|492 / 1118|
|64|1148|1060|1051|232 / 494|

**PASS** for the routing diagnostic. Among 820 wrong keys, global firing hid 814 evidence failures at one hub and 474 at 16. Reduction 41.46 points (paired 95% interval 38.26–44.70). At 64 concepts 819 of the 1051 exact matches were empty on both sides. No rule was improved by rerouting. Keep nonempty evidence and rule identity separate.

## R728 | Spend four observations on identification

For probe i from 0 through 3, include marker 4 and all markers 0 through 3 except i. Repeat marker (i+1) modulo four. The fixed executor returns one bit for each bag. A self key among markers 0–3 gives one positive, two distinct such markers give two, a pair with marker 4 gives three and the self key for 4 gives zero. The positions distinguish keys within each group. All 15 codes are distinct. Three binary answers give at most eight patterns, so four are necessary and sufficient for noiseless identification in this grammar. This is a hand-designed classical control.

Fresh tasks use uniform key weighting, R721 error rates, common noise draws and tie order. Each method gets four labels. Select the code with fewest mismatches and compile once. Execute on fresh 32-marker graphs with 16 possible endpoints. Same accuracy columns and denominators for every method.

|Probe policy|Clean key / 37500|Noisy key / 37500|Exact nonempty / 29717|All exact / 37500|
|---|---:|---:|---:|---:|
|Random length 3–6|19365|8944|7081|10080|
|Random length 5|21935|9649|7590|10837|
|Designed length 5|37500|13742|10850|14742|

**PASS** on both noisy contrasts. Gains were 12.79 points (97.5% interval 12.21–13.39) and 10.91 (10.34–11.48). Against matched length, 6844 keys improved and 2751 regressed. Nonempty exact evidence gained 3260 cases. The absolute noisy recovery rate was only 36.65%. Four bits leave little redundancy. The generator is a synthetic noisy executor, and no learned model runs downstream. This active setting requires control over label requests. No comparison to passive eight-observation tasks, teacher speed, RAM or real language understanding follows. Next compare adaptive and fixed probes with the same additional label budget under asymmetric errors.

## Replay

R727 generation fade00e9, R728 d5d0b17e. AMD EPYC 9V74 CPU 2, uncontrolled clock, single thread, CPython 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0 imported through existing modules. Integer decisions, binary64 noise draws. No timing test. R727 reads archived R726 episodes and uses routing seeds 72701–5. R728 seeds 72801–5 regenerate bags, orders, draws and graphs. Per task records hold target key, target nonempty bit and per-policy clean code, noisy code, clean selection, noisy selection and exact evidence flag. Checkers use independent multiplicity or direct pair calculations. Bootstrap units and thresholds are in the protocols.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
mkdir "$D/727" "$D/728"
taskset -c 2 python scripts/r727.py "$D/727"
python scripts/check_r727.py "$D/727"
taskset -c 2 python scripts/r728.py "$D/728"
python scripts/check_r728.py "$D/728"
python scripts/check_r727.py results/r727
python scripts/check_r728.py results/r728
```
