# R214 · Functional consensus cannot resolve a symmetric pair

[Protocol 06cffff](../../research/R214.md). **H06 UNCERTAIN**. Agreement on long words rose 0.38 pp versus structural consensus while exact recovery fell 1.04 pp. Neither point estimate meets its registered requirement. Keep structural consensus as the default for exact reconstruction.

|Selector|Exact /384|Length-68 accuracy|Warm construction s|
|---|---:|---:|---:|
|Catalogue first|170|90.75%|3.937|
|Structural consensus|174|91.56%|3.932|
|Short functional|166|91.47%|3.925|
|Long functional|170|91.94%|4.081|
|Neural tie scores|166|90.54%|3.972|
|Zero input tie scores|171|90.41%|3.921|
|Direct neural|0|63.10%|0.184|

New synthetic five-state tasks, 40 noisy observations and the same [R212 controls](../r212/README.md). Functional selectors score each minimum-loss candidate by the total number of agreements with all tied candidates over 256 unlabelled words. Short uses every eight-bit word. Long samples 68-bit words with replacement. Evaluation uses independent product-state recursion for the full uniform length-68 distribution and product reachability for exact equivalence. Both selectors emit a single 11-byte table. Long changed 119 structural decisions, improving length-68 accuracy on 66 tasks and reducing it on 49. Nine exact gains were offset by 13 reversals.

|Seed|Accuracy change pp, 97.5% interval|Exact change pp, 97.5% interval|
|---|---:|---:|
|21401|+0.27 [−0.86, 1.36]|0 [−4.69, 4.69]|
|21402|+0.21 [−1.01, 1.45]|−1.56 [−7.03, 3.13]|
|21403|+0.65 [−0.14, 1.43]|−1.56 [−6.25, 2.34]|

Paired within-block bootstrap. The length distribution is known during selection. No extrapolation to different distributions or H1–3 decision.

## A limit on the intervention

[Post hoc check](ties.json). With exactly two candidates and equal weights, each gets full self-agreement and the same mutual agreement. This holds for every probe set, including exhaustive inputs, and for slot matches. Catalogue order therefore decides all 69 pairs. The truth was in 52 pairs but only 25 were solved. Increasing the number of unlabelled probes cannot resolve the other 27 eligible pairs under this rule. The 152 singletons also cannot change. Only 163 tasks allowed a different winner through symmetric agreement. Of those, 97 contained the truth among tied candidates, structural consensus solved 19 and long solved 15. No set filled the 1024 cap.

Next compare one labelled distinguishing word with one random word on fresh two-way ties, keeping the same noise and decoder. Report the all-task benefit separately from the eligible-pair effect.

## Audit and reproduction

Independent NumPy replay regenerated every score using signed vote products, verified shortlist digests, winners and language outcomes. Summary replay matched byte for byte. [Stage sums](summary.json) include the shared scan for each search method and probe generation and evaluation for functional selectors. Fixed order, one pass, no logging, setup, training or verification in warm totals. See [metadata](meta.json) for common setup and process peak and [R212](../r212/README.md) for archived training. Single runner thread, batch one, Xeon Platinum 8573C, uncontrolled clock, GCC 14.2, byte tables, int32 vote scores, float64 evaluation, Python 3.12.14, NumPy 2.3.5, three checker processes.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r186.cpp" "$d/r214.cpp" -o "$p/search.so"
python "$d/r214.py" "$p/run" "$p/search.so"
python scripts/check_r190.py "$p/run"
python scripts/r214_analysis.py "$p/run"
python scripts/r214_ties.py "$p/run"
```
