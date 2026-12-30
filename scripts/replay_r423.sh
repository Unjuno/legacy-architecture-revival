#!/bin/bash
set -eu
out=${1:?fresh directory required}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -f "$p/worker" "$p/cache"{S,P,B}; rmdir "$p"' EXIT
g++ -std=c++17 -mavx2 -O3 -Wall -Wextra "$d/r423.cpp" -o "$p/worker"
python "$d/r423.py" "$out" "$p"
python scripts/check_r423.py "$out"
