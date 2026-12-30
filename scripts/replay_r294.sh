#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -f "$p/bench.so" "$p/direct.c" "$p/search.so" && rmdir "$p"' EXIT
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r225.cpp" "$d/r294.cpp" -o "$p/search.so"
python scripts/check_bound294.py "$p/search.so"
python "$d/r294.py" "$out" "$p/search.so"
python scripts/check_beam294.py "$out"
python scripts/test_r294.py "$out"
python scripts/r294_analysis.py "$out" > "$out/summary.json"
python scripts/diagnose_r294.py "$out" > "$out/losses.json"
