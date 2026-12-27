#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -rf "$p"' EXIT
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r256.cpp" "$d/r240.cpp" -o "$p/lib.so"
python "$d/r256.py" "$out" "$p/lib.so"
python scripts/r256_analysis.py "$out"
python scripts/test_r256.py "$out"
