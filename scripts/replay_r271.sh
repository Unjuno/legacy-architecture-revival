#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python experiments/faustus_minimal/dfa_reconstruction/r271.py "$out"
python scripts/test_r271.py "$out"
python scripts/r271_analysis.py "$out" > "$out/summary.json"
