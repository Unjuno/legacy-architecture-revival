#!/bin/bash
set -eu
out=${1:?fresh directory required}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -rf "$p"' EXIT
for tool in r444 score452 labels449; do
    g++ -DR447_ROUTE -std=c++17 -O3 -mavx2 -Wall -Wextra "$d/$tool.cpp" -o "$p/$tool"
done
PYTHONPATH="$d" python scripts/r458.py "$out" "$p"
python scripts/report_r458.py "$out"
python scripts/profile_r458.py "$out" "$p/score452"
