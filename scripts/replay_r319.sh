#!/bin/bash
set -eu
out=${1:?fresh directory}
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python experiments/faustus_minimal/dfa_reconstruction/r319.py "$out"
python scripts/test_r319.py "$out"
python scripts/r319_analysis.py "$out" >"$out/summary.json"
