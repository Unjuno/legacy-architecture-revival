#!/bin/bash
set -eu
out=${1:?fresh directory}
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python experiments/faustus_minimal/dfa_reconstruction/r311.py "$out"
python scripts/test_r311.py "$out"
python scripts/r311_analysis.py "$out" > "$out/summary.json"
