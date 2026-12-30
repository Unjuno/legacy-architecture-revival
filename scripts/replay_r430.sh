#!/bin/bash
set -eu
out=${1:?fresh directory required}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -rf "$p"' EXIT
g++ -DR430 -std=c++17 -mavx2 -O3 -Wall -Wextra "$d/r427.cpp" -o "$p/worker"
python scripts/r430.py "$out" "$p"
python scripts/check_r429_draws.py "$out"
