#!/bin/bash
set -eu
out=${1:?fresh directory required}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -f "$p/worker"; rmdir "$p"' EXIT
g++ -std=c++17 -mavx2 -O3 -Wall -Wextra "$d/r419.cpp" -o "$p/worker"
python "$d/r419.py" "$out" "$p/worker"
python scripts/check_r419.py "$out"
python scripts/r419_analysis.py "$out"
python scripts/test_r419.py "$out"
