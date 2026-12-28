# R453 · Does the reversal follow the fit?

[Registration](../../research/R453.md) 89afa68 · [Collection](meta.json)
8626f24 · [Analysis](summary.json) 4ea8f0a · [Native log](runs.jsonl)
**Expected pattern PASS, realized pattern UNCERTAIN.** The reversal
follows fit pair 45005 on every input block. This PASS concerns
the sign pattern, including a loss for S. It does not establish
superiority. All nine realized means had the predicted sign but
eight simultaneous intervals included zero.

Expected probe equivalents saved by S per 1000 requests (L minus S).
Rows hold the training pair fixed. Columns change only input draws.

|Fit pair|45201|45217|45233|
|---|---:|---:|---:|
|45001|1.109|1.114|1.105|
|45005|−0.763|−0.767|−0.868|
|45009|0.962|1.018|0.945|

Above the 3% threshold S saved 1.170–1.363 equivalents per 1000
regional requests in all nine cells. Below or at 3%, S lost
34.69–36.59 per 1000 regional requests for pair 45005, compared
with 0.94–2.86 for the other pairs. Even with roughly 6% traffic,
that loss outweighed the shared grid's savings.

Holding L 45005 fixed and substituting S 45001 changes expected
savings to +0.492 through +0.589 per 1000 across blocks. S 45009
also changes the sign (+0.053 through +0.108). Yet S 45005 still
beats L 45009 by 0.025–0.143. Both sides matter. The data do not
identify whether training draws or tree tie breaking caused the
regional variation. Next cross training sets and CART random states
independently on the low-rate branch with the label budget fixed.

## Replay and scope

Run `bash scripts/replay_r453.sh /tmp/fresh-r453` with R452
dependencies. For archived analysis copy runs.jsonl and six NPZs
to a fresh directory and run `python scripts/report_r453.py DIR`.
One Xeon 8573C core, uncontrolled 2300 MHz snapshot, GCC 14.2
-O3 -mavx2, Python 3.12.14 and NumPy 2.3.5. Double rates, byte
actions, scalar requests and transport groups of 250. Same R451
binaries. Single deterministic replay per pair. No timing verdict.

Three R452 blocks of 16 successive R440 PCG64 streams, first seeds
45201, 45217, 45233. Each contains 1280000 requests. All fit pairs
see the same 3840000 requests. The nine cells are dependent.
L is the 2048-leaf tree. S uses a regional tree when early probability
is at most 3%, otherwise the common packed grid. For descriptive
swaps hold each L fixed and compare against each S on identical
inputs. These mix training draws across assets. They do not test
performance under a matched training set.

Log follows R452 with asset ID replacing repeat. Verify diagonal
policy and trace digests and every diagonal expected value against
R452. Off-diagonal archives named block-asset contain all L traces
and expectations plus S rows only for early rates <=3% in input
order. The shared grid path uses the same binary and inputs.
Check identical high-rate traces before reusing diagonal S scores
there. Verify traces by independent prefix replay and stopping
certificates, cross-check R452 scoring every 500th evaluated row.

All contrasts are L minus S probe equivalents per request. Realized
work counts probes plus rounds times the third coordinate divided
by ten. Expected work uses the R431 recurrence. The summary stores
raw signs. For the registered pattern test only, reverse the sign
of asset 45005. Use paired normal intervals with family target 95%
over 18 contrasts, conditional on frozen fits and iid requests.
Threshold strata and swaps are descriptive. R452 diagonals motivated
the pattern. This audit cannot establish population shift, a causal
effect of a particular random seed, CPU speed, or global H1–3.
