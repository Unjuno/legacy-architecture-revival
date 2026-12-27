#!/bin/bash
set -eu
out=${1:?fresh directory required}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python experiments/faustus_minimal/dfa_reconstruction/r330.py "$out"
python scripts/test_r329.py "$out" --evidence
python scripts/r329_analysis.py "$out" --evidence > "$out/summary.json"
python scripts/r330_paths.py "$out" > "$out/paths.json"
