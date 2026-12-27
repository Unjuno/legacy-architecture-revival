#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -rf "$p"' EXIT
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r225.cpp" "$d/r240.cpp" -o "$p/lib.so"
cc -DR199 -DR236 -DR238 -O3 -shared -fPIC "$d/r188.c" "$d/r235.c" "$d/r187.c" "$d/dfa5.c" -o "$p/vote.so"
python "$d/r240.py" "$out" "$p"
python scripts/test_r239.py "$out" "$p/lib.so" --r240
python scripts/r240_analysis.py "$out"
