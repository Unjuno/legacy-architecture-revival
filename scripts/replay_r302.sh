#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -f "$p/bench.so" "$p/direct.c" "$p/search.so" && rmdir "$p"' EXIT
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r225.cpp" "$d/r302.cpp" -o "$p/search.so"
python "$d/r302.py" "$out" "$p/search.so"
python scripts/test_r302.py "$p/search.so"
python scripts/r302_analysis.py "$out" > "$out/summary.json"
