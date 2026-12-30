# R660–664 | Variable predicate counts and a limit of feature transfer

The [R654–659](../r654/README.md) result suggested that predicting how many predicates to return explained much of the benefit of joint decoding. We removed the three-output cap and then asked whether projecting a dense channel into the lexical inputs teaches the small model anything. The output remains an unordered set of predicate names, usable for membership queries. It omits arguments, order, repeated predicates and rules. We do not claim recovery of a full semantic network or a FAUSTUS implementation.

## What changes when the count is unknown?

[R660 design](../../research/R660.md) · [source hashes](../../research/R660_sources.json) · [per-record scores](run.json) · [audit](report.json)

For source attribution, license (CC BY-NC-SA 4.0) and access see [R638](../r638/README.md). The R646 pools contribute 4,055 English training examples. The enriched WebNLG v1.6 development files for one and four through seven source triples yielded 547 examples. Removing normalized-text or complete-triple duplicates against prior sources left 535, grouped by 207 first subjects. Some triples repeat. R8 used related development data. No official test files were opened. All following comparisons are exploratory.

|Fixed sparse ranking, varying selection|Exact sets|Right size|Micro F1|
|---|---:|---:|---:|
|Rounded sum limited to 1–3|172|194|.744|
|Rounded sum|262|316|.837|
|Threshold .5|276|299|.800|
|All 218 prefix lengths, learned scorer|314|372|.855|
|Multinomial size|322|385|.853|
|Gold size, diagnostic|373|535|.864|

R660 PASS for the registered prefix vs rounded contrast, 65 gains and 13 losses, +9.72 percentage points (95% paired subject interval +6.57 to +13.11). This isolates selection with a fixed representation, not a representation H1 result. Of 52 net gains, 33 occur on singletons. In the 197 rows without a shared training triple the counts are 90 vs 80. The simpler multinomial wins overall on exact sets but gets zero of 23 size-six records right. The prefix scorer gets six.

The 213 multinomial misses partition exactly. Thirty have a predicate outside the 217 available names. Another 132 have all names available but the first gold-sized prefix is wrong. Only 51 could be fixed by changing the count alone. This follows because every prediction is a prefix and an exact set must have the right size. Ranking is the largest remaining constraint under these operations.

## Does the teacher change the compiled model?

[R661 design](../../research/R661.md) · [fits](../r661/runs.json) · [quality](../r661/report.json) · [R662 proof](../../research/R662.md) · [synthetic cases](../r662/report.json)

The MiniLM plus lexical teacher recovers 328 sets. Direct ridge and its projected counterpart each recover 322, with identical predictions on all 535 rows. H2 quality is UNCERTAIN, 14 gains and 20 losses against fusion, −1.12 points (95% interval −3.15 to +0.90). The size decoder was chosen after R660. A 32-unit MLP using the same six lexical score summaries reaches 319, 319 and 322 at the 100-epoch cap. This descriptive H3 comparison concerns the head alone.

R662 PASS. With the same rows, centering, kernel and penalty, substituting the ridge reconstruction into the linear teacher exactly cancels the dense contribution for every input. The five folds and final fit passed dual, score and sequential replay tolerances. All 27 matched rank-deficient cases also passed against an independent primal solve. The 27 unequal-penalty controls include deviations above tolerance. Changing that penalty breaks the guarantee of equality.

## Serving and offline costs

[R663 design](../../research/R663.md) · [summary](../r663/report.json) · [raw processes](../r663/)

|Path|Texts/s|Full batch median ms (range)|Bytes|Max RSS KiB|Speed vs fusion, paired 95%|
|---|---:|---:|---:|---:|---|
|Fusion|22.5|1442 (1214–2312)|151946813|523020|1|
|Direct|3218|10.86 (4.59–17.43)|127755447|257256|142.9× (121.7–171.1)|
|Projected|2844|11.32 (4.72–36.04)|127755447|257132|126.3× (101.4–160.8)|

All nine workers reproduced every offline set. Both sparse processes excluded ONNX. The joint gate remains UNCERTAIN on quality. Timing differences between the two algebraically equivalent sparse programs illustrate system noise. Measurements cover strings through names, with model loading and warmup reported separately. One Intel Xeon Platinum 8573C host, uncontrolled clock, CPU 2, one thread, batch 32 plus final 23, three rotated rounds. Bootstrap batches after median over rounds. See [environment](../r654/README.md) for dependencies. Quantized ONNX CPU with float32 embeddings, float64 ridge. The process peak includes runtime and resident input. These speeds depend on implementation and batch mix.

R661 shared preparation took 6.05 s. Across five folds and final fit, direct solves took 6.22 s, fused solves 6.05 s and projection added 5.75 s to fusion. Count training took 0.051–0.062 s per logistic arm and compilation including replay 0.41–0.44 s. New embedding batches summed to 126.8 worker-seconds across training and development on CPUs 0–3, excluding load. This sum is neither elapsed time nor the entire data cost. Original and short training batches were reused from R638 and R647. The matched projection has no mathematical benefit to amortize over direct training. Energy, maintenance and monetary costs unmeasured. No quality-qualified payback claim.

## Alignment control and decision

[R664 protocol](../../research/R664.md) · [paired audit](../r664/report.json)

Increasing only the projection penalty to 1 changed 40 sets, repairing three and breaking nine. The aligned version got 316 correct against 322 direct and 321, 324, 322 for row-shuffled features. Differences in points with paired 97.5% intervals were −1.12 [−2.74, +0.36] against direct and −1.18 [−2.55, +0.06] against the shuffle mean. FAIL for the required one-point gain over both. This rules out the registered effect here, without establishing harm or a general limit on nonlinear transfer. Use direct training for this sparse baseline. Next test whether reranking a fixed candidate bank on a separate source repairs more of the 132 ranking misses than it breaks. Keep a same-budget lexical reranker and row-shuffled teacher control.

## Replay

From repository root with [R18 dependencies](../../experiments/r18_minilm_h1/requirements.txt), Python 3.12.14, SciPy 1.17.0 and the [R621 model](../r621/README.md) for teacher runs. Full collection needs access to pinned XML. Use fresh directories. Scripts compare record order and decisions to committed references. Keep local data, embeddings and weights private.

```bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
D=$(mktemp -d)
mkdir "$D/cache" "$D/660" "$D/664"
python scripts/r660.py "$D/cache" "$D/660/run.json" "$D/private.npz"
python scripts/check_r660.py "$D/660"
taskset -c 2 python scripts/r637.py "$D/cache" /tmp/r621model "$D/r638" --subject-only
python scripts/encode_r647.py "$D/cache" /tmp/r621model "$D/r647"
bash scripts/encode_r661.sh "$D/cache" /tmp/r621model "$D/r661"
taskset -c 2 python scripts/r661.py "$D/cache" "$D/models" "$D/r661/runs.json"
python scripts/check_r661.py "$D/r661"
bash scripts/run_r663.sh "$D/models" /tmp/r621model "$D/663"
python scripts/check_r663.py "$D/663"
for seed in 0 66401 66402 66403; do
  python scripts/r664.py "$D/cache" "$seed" "$D/664/$seed.json"
done
python scripts/check_r664.py "$D/664"
```

R664 collection ran these independent fits concurrently on CPUs 0–3. Its total times include diagnostic checks. A single-thread replay of all archived decisions and the synthetic grid needs no network or weights.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python scripts/check_r660.py results/r660
python scripts/check_r661.py results/r661
python scripts/r662.py results/r662/report.json
python scripts/check_r663.py results/r663
python scripts/check_r664.py results/r664
```
