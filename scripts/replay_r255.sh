#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -rf "$p"' EXIT
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r225.cpp" "$d/r240.cpp" -o "$p/lib.so"
g++ -O3 -shared -fPIC "$d/check255.cpp" -o "$p/check.so"
python "$d/r255.py" "$out" "$p/lib.so"
python scripts/test_r255.py "$out" "$p/lib.so" "$p/check.so"
python scripts/r255_analysis.py "$out"
