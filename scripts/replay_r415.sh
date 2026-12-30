#!/bin/bash
set -eu
out=${1:?fresh directory required}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python experiments/faustus_minimal/dfa_reconstruction/r415.py "$out"
python scripts/check_r415.py "$out"
