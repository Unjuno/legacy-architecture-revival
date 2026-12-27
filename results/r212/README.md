# R212 · Forty passive answers, five ways to build a DFA

[Protocol c5eb514](../../research/R212.md). Synthetic five-state binary machines, 24 panel and 16 random words with independent 5% flips. No adaptive questions. Reuse R181's three frozen 128-hidden-unit MLPs on new topology-disjoint blocks. H08 executable output 384/384, but the joint H08/H09 replacement test **FAIL**. H06 assisted selection **UNCERTAIN**. Keep classical search. No H1–3 or deployed inference speed result.

|Method|Exact /384|Minimal|Mean agreement at length 68|Warm construction total s|
|---|---:|---:|---:|---:|
|Catalogue first minimum|144|384|88.94%|3.780|
|Untrained slot consensus|152|384|90.29%|3.821|
|Zero-input tie scores|155|384|89.79%|3.820|
|Observation-conditioned tie scores|160|384|90.67%|3.864|
|Direct greedy legal slots|0|282|62.89%|0.172|

All produce 11-byte tables. The direct path uses one forward pass and constrained greedy decoding, no search or post-fit. It was about 22 times faster to construct in this harness, yet even the best upper interval endpoint for exact recovery relative to catalogue order was −26.56 pp. The direct table made more observation errors than the catalogue minimum on 382 tasks. Joint compatibility of the predictions is a plausible bottleneck. This experiment cannot isolate training capacity from decoding.

R185 returns the first 1024 minimal tables by mismatch then catalogue order. On 243 tasks multiple candidates tied for first. Consensus maximizes slot agreement with those tied rows. Assisted and zero score the same rows by summed logits for chosen transitions and enabled acceptance bits. The zero arm still uses observations for classical search. Assisted gained 39 and lost 23 versus catalogue order. Supplying observations to the network gained 29 and lost 24 versus zero input ([post hoc audit](diagnostic.jsonl)). Most of the aggregate difference from catalogue order was also present without conditioning the network on this task.

Of 384 truths, 373 were in the shortlist and 274 were eligible for tie breaking. In all 110 ineligible cases the true language incurred strictly more mismatches. Even perfect selection among minimum-loss candidates cannot exceed 274/384 on these data. Two lists had 1024 ties, so additional ties may exist. A useful next control is a prior estimated directly from training slot counts, tested against zero and conditioned logits on fresh data.

|Seed|Direct minus catalogue pp|Catalogue/direct time ratio|Assisted minus catalogue pp|Assisted minus consensus pp|
|---|---:|---:|---:|---:|
|21201|−46.09 to −27.34|15.61–30.81|−3.91 to 13.28|−7.03 to 10.16|
|21202|−50.00 to −30.47|17.18–30.03|−1.56 to 12.50|−4.69 to 10.94|
|21203|−45.31 to −26.56|17.84–27.78|−5.47 to 10.16|−7.03 to 10.16|

Paired central 97.5% bootstrap intervals conditional on one fit per block. [Summary](summary.json) includes raw counts and latency ranges. Independent exhaustive enumeration verified digests, archived exclusions and noisy inputs. Float64 replay of model scores, scalar legality checks, partition refinement and product equivalence verified all outputs. Agreement averages uniformly over binary words of length 68 by dynamic programming. No model is needed after construction.

## Accounting and reproduction

One sequential pass, batch one, fixed order and shared scan. Warm totals charge each search arm its scan and tie work and each conditioned arm its forward pass. Excludes setup, logging, verifier and synthetic data generation. Historical R181 training data creation plus three fits cost 18.812 s combined (48.99 ms per task if charged across these 384 tasks). Loading all fits took 0.023 s, each 290524 parameter bytes. Catalogue setup, preparation and panel took 3.707 s combined. Thus direct costs about 19.007 s including fits and load versus 7.487 s catalogue including setup. No quality-qualified amortization claim. Process peak in [metadata](meta.json) includes all arms. Xeon Platinum 8573C, uncontrolled clock, GCC 14.2, Python 3.12.14, NumPy 2.3.5, float32 forward, float64 assisted scoring, byte tables, one runner thread and three verification processes.

From repository root with prior results and [R181 weights](../r181/README.md):

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r186.cpp" -o "$p/search.so"
python "$d/r212.py" "$p/run" "$p/search.so"
python scripts/check_r190.py "$p/run"
python scripts/r212_analysis.py "$p/run"
python scripts/r212_diagnostic.py "$p/run"
```
