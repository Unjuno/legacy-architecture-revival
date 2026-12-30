#!/bin/bash
set -eu
out=${1:?fresh directory required}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -rf "$p"' EXIT
for tool in select459 r444 score452 labels449; do
    g++ -ffp-contract=off -DR461_PREFIX -DR447_ROUTE -std=c++17 -O3 -mavx2 -Wall -Wextra "$d/$tool.cpp" -o "$p/$tool"
done
PYTHONPATH="$d" python scripts/r462.py "$out" "$p"
python scripts/report_r462.py "$out"
PYTHONPATH="$d" python scripts/check_r462.py "$out" "$p/labels449"
