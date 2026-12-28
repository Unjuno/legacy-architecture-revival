#!/bin/bash
set -eu
out=${1:?fresh directory required}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -rf "$p"' EXIT
for tool in r444 score452 labels449; do
    g++ -std=c++17 -O3 -mavx2 -Wall -Wextra "$d/$tool.cpp" -o "$p/$tool"
done
mkdir "$out"
for stage in dev confirm; do
    PYTHONPATH="$d" python scripts/r455.py "$out/$stage" "$p" "$stage"
    python scripts/report_r456.py "$out/$stage" "$stage"
done
python scripts/check_r456.py "$out" "$p/labels449"
