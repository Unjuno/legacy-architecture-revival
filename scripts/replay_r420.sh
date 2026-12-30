#!/bin/bash
set -eu
out=${1:?fresh directory required}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -f "$p/worker" "$p/audit"; rmdir "$p"' EXIT
g++ -std=c++17 -mavx2 -O3 -Wall -Wextra "$d/r420.cpp" -o "$p/worker"
python "$d/r420.py" "$out" "$p/worker"
g++ -O3 -std=c++17 -Wall -Wextra scripts/check_r420.cpp -o "$p/audit"
python scripts/check_r420.py "$out" "$p/audit"
python scripts/r420_boundary.py "$out"
