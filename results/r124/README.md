# R124 noisy candidate context

Both registered contrasts are **UNCERTAIN**. [Protocol](../../research/R124.md) and runner were frozen at 0c10a25. All five arms used the same 24 calls per synthetic task and the same flips by step. Each row contains 256 tasks. Counts are exact languages recovered.

|Seed|Flips / 6144|First|Frequency|Eight|Hybrid|Teacher|
|---|---:|---:|---:|---:|---:|---:|
|12401|306|143|153|164|165|163|
|12402|278|159|160|171|182|182|
|12403|309|145|146|174|170|174|

Hybrid balances votes over eight candidates before breaking ties with the learned R123 frequency. Eight uses first-index ties. Both only consider words separating the first two candidates. Teacher balances 128. All allow repeats after 12 initial questions. The executable DFA comes from classical minimum mismatch decoding.

|Seed|Hybrid minus frequency, pp [97.5% CI]|Hybrid minus eight, pp [97.5% CI]|
|---|---|---|
|12401|4.69 [−1.17,10.55]|0.39 [−3.52,4.69]|
|12402|8.59 [3.13,14.45]|4.30 [0.39,8.59]|
|12403|9.38 [3.91,14.84]|−1.56 [−6.64,3.13]|

Context gained 12, 22 and 24 cases over frequency alone. Learned tie breaking gained 1, 11 and lost 4 against eight. The first block misses the context threshold. The second block prevents rejecting a five-point tie-breaking gain. The classical eight arm was within one case of teacher in two blocks but lost 11 in the other. These data give no consistent case for a learned tie breaker.

Batch-one construction medians were 8.94–9.29 ms for eight, 9.30–9.46 ms hybrid and 10.71–10.80 ms teacher. Shrinking the vote set retains repeated selection over 56,014 losses. Profile that shared cost before attributing timing to the algorithm. One thread, integer losses, simulated oracle included, clock uncontrolled. Setup 3.88 s, whole process 34.17 CPU s and 186,156 KiB peak RSS. [Host](../r124-host.txt). The frequency arms reuse [R123](../r123/README.md) counts costing 4088 bytes and about 2.2 s per fit. Deployment calls no generator. No test data, H2 or H3 claim.

Replay used stable sorting and Bernoulli variance to check 3840 routes against shared R110 tables. Each JSONL arm stores chosen ID, elapsed ns and ordered question/answer pairs. In audit.json each arm stores correct count and median ms. Contrasts store gains, losses, mean difference and interval endpoints. Run with R110 dependencies and archived R122/R123 inputs from root.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python experiments/faustus_minimal/dfa_reconstruction/r124.py /tmp/replay124
python scripts/check_r124.py /tmp/replay124
```
