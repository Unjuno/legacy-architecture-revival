#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -f "$p/bench.so" "$p/direct.c" "$p/search.so" && rmdir "$p"' EXIT
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r225.cpp" -o "$p/search.so"
python "$d/r293.py" "$out" "$p/search.so"
python scripts/check_beam293.py "$out"
python scripts/test_r293.py "$out"
python scripts/r293_analysis.py "$out" > "$out/summary.json"
