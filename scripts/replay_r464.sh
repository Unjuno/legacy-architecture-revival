#!/bin/bash
set -eu
out=${1:?fresh directory required}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -rf "$p"' EXIT
g++ -DR461_PREFIX -ffp-contract=off -DR447_ROUTE -std=c++17 -mavx2 -O3 -Wall -Wextra "$d/r444.cpp" -o "$p/worker"
g++ -ffp-contract=off -DR447_ROUTE -std=c++17 -mavx2 -O3 -Wall -Wextra "$d/r464.cpp" -o "$p/pair"
python scripts/r464.py "$out" "$p/worker"
python scripts/report_r463.py "$out"
python scripts/check_r463.py
python scripts/check_r464.py "$out"
