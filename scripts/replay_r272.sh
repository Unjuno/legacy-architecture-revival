#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -rf "$p"' EXIT
g++ -std=c++17 -O3 -mpopcnt -shared -fPIC "$d/r272.cpp" -o "$p/lib.so"
python "$d/r272.py" "$out" "$p/lib.so"
python scripts/test_r272.py "$p/lib.so"
python scripts/r272_analysis.py "$out" > "$out/summary.json"
