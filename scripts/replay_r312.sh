#!/bin/bash
set -eu
out=${1:?fresh directory}
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python experiments/faustus_minimal/dfa_reconstruction/r312.py "$out"
python scripts/test_r312.py "$out"
python scripts/r312_analysis.py "$out" > "$out/summary.json"
