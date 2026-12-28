#!/bin/bash
set -eu
out=${1:?fresh directory required}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -rf "$p"' EXIT
g++ -DR452_LONG -DR447_ROUTE -std=c++17 -mavx2 -O3 -Wall -Wextra "$d/r444.cpp" -o "$p/worker"
g++ -std=c++17 -O3 -mavx2 -Wall -Wextra "$d/score452.cpp" -o "$p/score"
python scripts/r452.py "$out" "$p/worker" "$p/score"
python scripts/report_r452.py "$out"
