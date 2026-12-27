# R123 noisy acquisition

**UNCERTAIN** under [the registered screen](../../research/R123.md) frozen at 266e389. Each row has 256 synthetic development targets and 24 questions. The four count columns are exact recoveries in audit array order. Intervals are paired 95% bootstrap differences in percentage points for learned minus first.

|Seed|Flip probability|First|Uniform|Learned|Teacher|Gains / losses|Interval|
|---|---|---|---|---|---|---|---|
|12301|5%|143|144|140|177|13 / 16|−5.47 to 2.73|
|12302|5%|153|156|161|175|21 / 13|−1.17 to 7.81|
|12303|5%|156|158|155|181|16 / 17|−4.69 to 3.91|
|12301|0|233|221|227|247|4 / 10|−5.08 to 0.39|
|12302|0|232|221|229|245|7 / 10|−4.30 to 1.95|
|12303|0|224|217|216|238|7 / 15|−6.64 to 0.39|

The teacher chooses a balanced separator on the best 128 candidates. Its noisy advantage over first was 22–34 cases per seed. The categorical model learned only marginal teacher frequencies at question 13 and used the constrained mode for questions 13–24. Its noisy net changes were −3, +8 and −1. Context loss and later-step distribution shift remain competing explanations. The question proposer is learned. The DFA itself comes from classical minimum mismatch selection. No text generator or direct structure model ran. This differs from R122 in stopping, repeats and decoding.

Noisy median construction times across seeds were 3.37–4.78 ms first, 3.44–4.76 ms learned and 11.03–14.84 ms teacher. The teacher quality gap exceeds one point in each seed. No quality-matched break-even claim. The 4,088-byte counts require 2.18–2.22 s per fit including teacher examples. All arms share a 56,014 by 511 byte table and transpose. Setup took 3.64 s. Whole process CPU 51.94 s, peak RSS 185,480 KiB. See [host log](../r123-host.txt). Single thread, batch one, integer mismatch counts, uncontrolled clock. Audit overlapped part of seed 12303. Timing is descriptive.

The checker replayed 6,144 routes with stable sorting, verified answers, decisions and decoded IDs using the shared R110 catalog. It uses archived training question labels. Each JSONL arm stores chosen ID, elapsed ns and ordered word-ID/answer pairs. Fit files store training IDs and teacher choices. Use R110 dependencies from root with fresh output paths.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python experiments/faustus_minimal/dfa_reconstruction/r123.py /tmp/replay123
python scripts/check_r123.py /tmp/replay123
```
