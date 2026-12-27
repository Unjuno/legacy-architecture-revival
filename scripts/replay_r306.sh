#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -f "$p/scan"; rmdir "$p"' EXIT
g++ -std=c++17 -O3 -mavx2 -mpopcnt "$d/r306.cpp" -o "$p/scan"
python "$d/r306.py" "$out" "$p/scan"
python scripts/test_r304.py results/r304
python scripts/r306_analysis.py "$out" > "$out/summary.json"
