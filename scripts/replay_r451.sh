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
g++ -std=c++17 -O3 -mavx2 -Wall -Wextra "$d/check_r443.cpp" -o "$p/check"
PYTHONPATH="$d" python scripts/r451.py "$out" "$p/worker" "$p/labels" "$p/check"
python scripts/report_r451.py "$out"
python scripts/check_r451.py "$out"
