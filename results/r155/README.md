# R155 late adaptation — PASS for exclusion of 70%

[Proof and registered question](../../research/R155.md). Uniform prior over 28578 eligible R154 languages, independent 5% flips, fixed R152 prefix. Upper bounds on expected exact recovery, rounded for display.

|Fixed calls|Remaining adaptive calls|Upper bound|
|---:|---:|---:|
|12|12|86.00%|
|18|6|77.25%|
|21|3|68.75%|

The 21-word prefix cannot reach 70% even granting arbitrary adaptive binary questions for the last three calls. The calculation permits the decoder to know the eligible population. This is a relaxation, not an attainable accuracy claim. It does not constrain other prefixes or the score of an individual finite sample.

The script checked the sum of every distance layer, total targets at each prefix, 32 random received prefixes per length by direct distance counting, monotonicity, and 35 small exhaustive cases against explicit suffix flip enumeration. The saved fractions use integer arithmetic. The taken arrays count retained target and noise combinations by increasing total errors. Each sums to 2^24. CPU diagnostic, no runtime claim.

```sh
OPENBLAS_NUM_THREADS=1 python scripts/r155.py
```
