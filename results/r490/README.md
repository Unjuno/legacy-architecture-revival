# R490 · The first eight questions already restrict adoption

[Registration](../../research/R490.md) 45459a7c · [Environment](meta.json)
5d645bd7 · [Certificate](winner.json) · [Audit](audit.json)

**Impossibility PASS with the fixed R481 eight-comparison prefix.**
At most 54.583% of attempts can correctly install a rule under
independent 5% errors if wrong installations must stay within 1%
of adopted rules both there and under every R486 paired channel.
The 60% minimum is impossible for this prefix even with randomized
suffixes. This does not rule out other eleven-question designs.

Use [R489's objective and units](../r489/README.md). Instead of
using one maximum over whole policies to propose prices, sum 256
maxima over local policies, one per eight-answer history. This
allows recombining the best observed branches. Share prices across
all histories. Freeze the 52 R489 assignment laws. The fifth
proposal triggered the registered stopping rule. The certificate
uses independent price 0.15 and nine nonzero assignment prices.
Even if other channels were omitted, feasibility for every channel
implies feasibility for these. LP convergence is unnecessary.

The exact maximum numerator is 26828434408423440 over
49152000000000000. To verify, for each prefix and first probe,
maximize each reply branch over the second probe and both terminal
actions (48 orders or hold per outcome). Sum reply scores before
choosing the first probe. All masses already include prefix
probability. Private randomization averages deterministic scores
and cannot raise the maximum. The maximizing policy itself scores
56.487% correct independently, above the bound for feasible policies
because its conditional error is 1.610%. A separately optimized
assignment raises conditional error to 5.788%. The certificate is
not a deployable recommendation.

## Replay

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/r490.py /tmp/new490
python -S scripts/check_r489.py /tmp/new490
```

Use archived R489 results. Same environment, record format and
independent audit as R489. One offline run took 0.832 s excluding
prior R489 discovery, imports, output and audit. A second run
reproduced winner.json and audit.json byte for byte. The scalar
checker verified every prefix and all masks. No sampling interval,
physical latency, semantic corpus or neural comparison. Next
test whether moving the first free question one slot earlier
removes the obstruction, keeping the cost of prior search separate.
