#!/bin/bash
set -eu
out=${1:?provide a new directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -rf "$p"' EXIT
sources=("$d/r235.c" "$d/r187.c" "$d/dfa5.c")
cc -O3 -Wall -Wextra -ffp-contract=off -shared -fPIC "${sources[@]}" -o "$p/lib.so"
cc -O3 -Wall -Wextra -ffp-contract=off -DPEAK235 "${sources[@]}" -o "$p/peak"
python "$d/r235.py" "$out" "$p/lib.so" "$p/peak"
python scripts/test_r235.py "$p/lib.so"
python scripts/r235_analysis.py "$out"
