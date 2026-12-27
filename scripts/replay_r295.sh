#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
python "$d/r295.py" "$out"
python scripts/test_r295.py "$out"
python scripts/r295_analysis.py "$out" > "$out/summary.json"
