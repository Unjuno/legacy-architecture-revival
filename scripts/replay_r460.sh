#!/bin/bash
set -eu
out=${1:?fresh directory required}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -rf "$p"' EXIT
for tool in select459 r444 score452 labels449; do
    g++ -ffp-contract=off -DR446_RETAIN -DR447_ROUTE -std=c++17 -O3 -mavx2 -Wall -Wextra "$d/$tool.cpp" -o "$p/$tool"
done
PYTHONPATH="$d" python scripts/r459.py "$out" "$p" --retain-four
python scripts/report_r458.py "$out" --retain-four
python scripts/check_r459.py "$out"
python scripts/sensitivity_r460.py "$out"
python scripts/check_r460.py "$out" "$p/labels449"
