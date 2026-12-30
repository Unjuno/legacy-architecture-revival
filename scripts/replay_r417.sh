#!/bin/bash
set -eu
out=${1:?fresh directory required}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python experiments/faustus_minimal/dfa_reconstruction/r417.py "$out"
python scripts/check_r417.py "$out"
python scripts/r417_analysis.py "$out"
