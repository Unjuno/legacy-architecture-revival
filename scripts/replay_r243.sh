#!/bin/bash
set -eu
out=${1:?fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p=$(mktemp -d)
trap 'rm -rf "$p"' EXIT
cc -std=c11 -Wall -Wextra -Werror -O3 -shared -fPIC experiments/faustus_minimal/dfa_reconstruction/r243.c -o "$p/lib.so"
python scripts/r243.py "$out" "$p/lib.so"
python scripts/r243_analysis.py "$out"
