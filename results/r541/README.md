# R541 · Pair statistics protect rare decisions

**UNCERTAIN.** [Plan](../../research/R541.md) 7ce57443 · code 44c3804a ·
[blocks](blocks.jsonl) · [summary](report.json) · [host](meta.json)

|Eight-row selector|Accuracy %|Live %|Paired speed|New errors|
|---|---:|---:|---:|---:|
|Full reference|99.231|37.85|1|0|
|Midpoints|97.037|32.10|2.17|783|
|Random|98.053|34.71|2.14|472|
|First moments|98.099|35.97|2.07|428|
|First and second moments|98.923|36.13|1.92|146|

The primary loss was 0.308 pp (0.197–0.420), speed 1.923×
(1.803–2.313). All capped methods used 163220 bytes. Pair matching
gained 45 correct answers and lost 146. Of those losses, 49
skipped an originally live question and 76 changed to another live
question. Its Python table build took 275 ms versus 11 ms full.

## Selection rule used through R544

For a leaf of n compatible orders, encode each by 14 answers
in {-1,+1} and their 91 distinct pair products. At step k maximize
the dot product of each unused vector with k times the full vector
sum minus n times the already selected sum. This minimizes squared
distance of the new sum to k times the full mean because every
candidate has squared norm 105. Ties take first lexicographic
order. Stop at the cap or n. Sort selected rows back into their
original order. All features are dimensionless. First moments use
only the 14 original signs. This approximates pair statistics,
without guaranteeing accurate conditional winner probabilities.
The audit evaluates the squared error directly.

[R540 conventions](../r540/README.md). No learned model used.

    OPENBLAS_NUM_THREADS=1 python scripts/r540.py /tmp/new541 /tmp/b540/bucket 541
    OPENBLAS_NUM_THREADS=1 python scripts/check_r540.py results/r541
