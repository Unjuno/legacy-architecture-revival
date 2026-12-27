# R139 shortest separator — development PASS versus fixed 48

[Registration](../../research/R139.md), runner 69569db. Synthetic development, 512 draws per seed. Exact counts, mean adaptive calls, adaptive/fixed mean construction time with paired 95% intervals.

|Seed|Fixed|Probe|Calls|Time ratio|
|---|---:|---:|---:|---|
|13901|510|510|38.60|0.734 [0.698, 0.776]|
|13902|510|510|38.23|0.707 [0.679, 0.734]|
|13903|511|511|38.71|0.702 [0.675, 0.730]|

No paired gains or losses. Each block's exact 95% regression risk upper limit was 0.718%. Both registered gates passed. **No evidence that the probe helped.** Relative to plain gap four on the same prefixes, 1401 probes including 69 rejections cost 2179 additional answers including follow-up, changing zero selected structures. A pass against fixed acquisition does not establish a marginal benefit over plain stopping. Retain plain gap four as the cheaper candidate by call count, fixed 48 as reference. Plain stopping was reconstructed, not separately timed.

## Known failure and a local limit

Key 13803501 remained wrong after call 38. Of 15 alternatives tied four errors behind the leader, catalog order put the truth third overall. The probe baa correctly returned zero, shared by leader and truth. It distinguished seven alternatives. Post hoc, even the widest single probe covered only 11 and missed the truth. For this prefix, breadth-first search over unions of disagreement sets for all 511 permitted words requires **four** probes to distinguish the leader from every tied alternative under noiseless answers. One minimum cover is the empty word, aaaaaa, aaaaab and baabaa. Each edge adds one word, so the first full union has minimum cardinality. This does not guarantee recovery with noisy answers or candidates outside the tie. Next compare coverage-aware verification with plain stopping and equal-count random verification.

Dense replay checked 3072 routes, the archived suffix, stopping, decoder, backward agreement and execution outputs. R137 JSON conventions apply. Probe counts are relative to the plain prefix. Mean builds 7.07–7.28 ms versus 9.85–10.37 ms including simulation and verification. Holding execution time common, projected savings span 25.9–29.1% for one 64-string batch, 6.9–8.7% for 100 and under 0.13% for 10000. Shared setup through R128 exclusions 3.803 s. One thread, batch one, alternating single observations, integer inference, Xeon Platinum 8573C, uncontrolled clock, Python 3.12.14, NumPy 2.3.5. No fit, separate peak RAM or energy measurement. This concerns acquisition only.

```sh
d=experiments/faustus_minimal/dfa_reconstruction
cc -O3 -shared -fPIC $d/r129.c -o /tmp/r139.so
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python $d/r137.py /tmp/r139.so /tmp/new139 --r139
python scripts/check_r137.py /tmp/new139 --r139 > /tmp/new139/audit.json
python scripts/r137_cost.py /tmp/new139 --r139
python scripts/r139_witness.py /tmp/new139
```
