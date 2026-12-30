#!/bin/bash
set -eu
out=${1:?fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -rf "$p"' EXIT
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r225.cpp" "$d/r240.cpp" -o "$p/lib.so"
python "$d/r248.py" "$p" "$p/lib.so"
flags=(-O3 -Wall -Wextra -ffp-contract=off)
sources=("$d/r235.c" "$d/r187.c" "$d/dfa5.c")
cc "${flags[@]}" -shared -fPIC "$d/r248.c" "${sources[@]}" -o "$p/bench.so"
cc "${flags[@]}" -DMEASURE -c "$d/r248.c" -o "$p/peak.o"
cc "${flags[@]}" "$p/peak.o" "${sources[@]}" -o "$p/peak"
python scripts/test_r248.py "$p/bench.so"
python "$d/r188_deploy.py" "$out" "$p/bench.so" "$p/peak" --r244 "$p"
python "$d/r188_deploy.py" "$out" "$p/bench.so" "$p/peak" --r244-repeat "$p"
python scripts/r237_analysis.py "$out" --r244 "$p"
python scripts/r248_report.py "$out" "$p"
