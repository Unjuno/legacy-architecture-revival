#!/bin/bash
set -eu
out=${1:?fresh directory required}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -rf "$p"' EXIT
g++ -DR432 -std=c++17 -mavx2 -O3 -Wall -Wextra "$d/r431.cpp" -o "$p/worker"
python scripts/r432.py "$out" "$p"
