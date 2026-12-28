#!/bin/bash
set -eu
out=${1:?fresh directory required}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -rf "$p"' EXIT
g++ -DR446_RETAIN -DR447_ROUTE -std=c++17 -mavx2 -O3 -Wall -Wextra "$d/r444.cpp" -o "$p/worker"
g++ -std=c++17 -O3 -mavx2 -Wall -Wextra "$d/labels449.cpp" -o "$p/labels"
PYTHONPATH="$d" python scripts/r450.py "$out" "$p/worker" "$p/labels"
python scripts/report_r450.py "$out"
python scripts/check_r446.py "$out" --specialist
