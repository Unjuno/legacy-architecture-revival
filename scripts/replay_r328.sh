#!/bin/bash
set -eu
out=${1:?fresh directory required}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python experiments/faustus_minimal/dfa_reconstruction/r328.py "$out"
python scripts/test_r328.py "$out"
python scripts/r328_analysis.py "$out" > "$out/summary.json"
python scripts/r328_legality.py "$out" > "$out/legality.json"
