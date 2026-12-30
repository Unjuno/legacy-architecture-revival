# R807–808 | Does a generated dispatch table buy anything?

R806 replay matched byte for byte. Use the [R804 graph construction](../r804/README.md) with eight distinct marker identities. Replace a prefix of low-outdegree starts with high-outdegree starts at fixed graph and target group. Vary mean degree (14, 18) and hub count. The two panels use independent seeds and disjoint counts. No individual probe is an independent replicate.

## R807 · Cost of collecting a symmetric feature

[Plan](../../research/R807.md) 4e5b6968, [summary](summary.json). Seeds 80701–80716, counts 0/2/4/6/8. **FAIL** for 5% savings. Summing outgoing degrees and switching above 64 took 109.53 µs against 110.78 for count dispatch (ratio 0.989, 95% interval 0.954–1.019). Decisions differed only on 128 of 1280 prefixes, at degree 14 without hubs. There the unindexed selected traversal took 95 µs versus 100 for indexed reverse. At degree 18 with eight hubs they took 339 and 115 µs. The extra feature rarely changed a decision where it mattered. Fixed reverse averaged 107.97 µs.

## R808 · Matched offline synthesis

[Plan](../../research/R808.md) 700d4775. Ten training tasks from R807, one per degree and count pair. Each task averages fixed executor timing medians over 16 seeds and two target pools. Each test specification (degree and odd hub count) maps to four slots for 1/3/6/24 probes. All builders receive the same cost measurements.

* Linear interpolates adjacent timing matrices and selects minimum predicted time per slot.
* Assisted regresses 12 costs divided by the training grand mean and applies the same minimum rule.
* Direct regresses four one-hot winning actions and takes per-slot argmax. This outputs a discrete routing table over three permitted executors. No search, repair or training per test specification. The executor, grammar and representation of slots are supplied.

Both neural variants use scikit-learn 1.8.0 MLPRegressor, float64, 16 tanh units, squared error, L-BFGS, alpha 0.01, maximum 500 iterations. Fixed seeds 11/22/33 averaged before decoding. Inputs subtract 16 from degree and divide by 2, subtract 4 from hub count and divide by 4. All three outputs are compiled for all eight test specifications before graph evaluation. Runtime counts outdegrees over 16 and reads the appropriate slot. No GPU or external API.

### Findings

[Held-out results](../r808/summary.json), seeds 80801–80816, counts 1/3/5/7, 1024 workload prefixes. **UNCERTAIN** for direct within 5% of best competing aggregate. Ratio 1.057 (1.037–1.083). It was slower on average, with the interval crossing the permitted slowdown.

Mean µs | Selected | Indexed reverse | Indexed forward | Count | Sum | Linear | Assisted | Direct
---|---:|---:|---:|---:|---:|---:|---:|---:
Cold execution |194.18|105.98|157.16|107.28|108.31|109.25|108.76|112.06

[Decoded policies](../r808/policy.json) show why. Direct chose reverse in all 32 slots, identical decisions to count and sum here. Running reverse directly avoids feature reads and dispatch. Assisted and linear agreed in all slots, switching to indexed forward only at one hub and 24 probes for both degrees. Differences in execution between those two implementations are not evidence of better decisions. For this distribution use fixed indexed reverse.

R807 fixed-arm timed regions cost 3.585 s, shared across methods, excluding fixture creation and checks. Median of five [offline construction runs](../r808/construction.json) in ms for all eight specifications was 13.76 to load and aggregate, 0.081 for linear, 89.99 assisted, 101.08 direct and 0.017 for joint schema validation. Median complete joint fit 208.75 ms including wrapper overhead. Do not add medians as if simultaneous. With fixed reverse both cheaper to construct and faster on average there is no observed payback. These observations do not bound other generators.

### Audit and reproduction

Initial launch passed the hidden width positionally into the loss argument and stopped before any evaluation. Corrected to an explicit keyword. **All six neural fits emitted L-BFGS nonconvergence warnings** (status 2). No retry selection or tuning. Finite predictions passed schema and independent path-language checks. [Audit](../r808/audit.json) reproduced the exact discrete tables, rejected missing tasks, short rows and unknown actions, and blocked MLP prediction across 3072 successful replay calls. Warnings limit interpretation of the neural baselines. Only ten training tasks, coarse cost variation and near-constant decisions. This is evidence about routing under these conditions. General H1/H2/H3, full semantic synthesis, RAM and neural teacher comparisons remain untested here. Next test a converged cost model against constant dispatch on a preregistered mixture including lower origin counts where decisions can change.

CPython 3.12.14, requirements.txt scientific stack, AMD EPYC 9V74 CPU 2, uncontrolled clock/load. One graph workload per call, integer traversal, GC off in timed sections. Acquisition, feature reads, index construction and Boolean reads included. All answers matched stock and independent collision language replay. Five shuffled timings per method, means of workload medians, 10000 paired percentile draws of 16 whole seed clusters per panel. R808 recomputes the minimum competing mean per draw. Raw ns in runs.jsonl, medians and ranges in summary.json. Refit R808 from the archived R807 times to reproduce published decisions. New machine timings can change training targets.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
for i in 807 808; do
  mkdir "$D/$i"
  taskset -c 2 python scripts/r$i.py "$D/$i"
  python scripts/r$i.py "$D/$i" --check
done
python scripts/test_r808.py "$D/808"
```
