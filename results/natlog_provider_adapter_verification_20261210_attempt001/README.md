# WHiC provider adapter attempt001

Status: **FAIL_RUNNER_SAMPLE_COUNT_MISMATCH**. The registered nine WordNet cases were queried before the synthetic TF-IDF fit raised `ValueError: Found input variables with inconsistent numbers of samples: [24, 12]`. No benchmark payload was accessed. The wrong number came from an unused/reversed intermediate feature construction. See `failure.json`; the complete license notice for the local WordNet lookups is in `LICENSE_NOTICE.txt`.

The failure is retained. No accuracy, coverage or architecture result follows.
