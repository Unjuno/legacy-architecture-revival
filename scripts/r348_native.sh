#!/bin/bash
set -eu
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -f "$p/score.so" && rmdir "$p"' EXIT
g++ -std=c++17 -O3 -shared -fPIC "$d/r348_score.cpp" -o "$p/score.so"
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python scripts/r348_native.py "$1" "$p/score.so"
