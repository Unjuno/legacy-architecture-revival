#!/bin/bash
# Run from repository root. R232 task and prediction files are required.
set -eu
out=${1:?provide an unused output directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -rf "$p"' EXIT
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r225.cpp" "$d/r228.cpp" -o "$p/search.so"
cc -DR199 -O3 -shared -fPIC "$d/r188.c" "$d/dfa5.c" -o "$p/bench.so"
cc -DR199 -O3 -DMEASURE "$d/r188.c" "$d/dfa5.c" -o "$p/peak"
python "$d/r233.py" "$out" "$p"
python scripts/check_r233.py "$out" "$p/search.so"
python scripts/r233_analysis.py "$out"
