#!/bin/bash
set -eu
out=${1:?provide an unused directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -rf "$p"' EXIT
flags=(-O3 -Wall -Wextra -ffp-contract=off -DR199 -DR236)
sources=("$d/r235.c" "$d/r187.c" "$d/dfa5.c")
cc "${flags[@]}" -shared -fPIC "$d/r188.c" "${sources[@]}" -o "$p/bench.so"
cc "${flags[@]}" -DMEASURE -c "$d/r188.c" -o "$p/peak.o"
cc "${flags[@]}" "$p/peak.o" "${sources[@]}" -o "$p/peak"
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r232.cpp" -o "$p/search.so"
python "$d/r188.py" "$out" "$p/search.so" --r237
python scripts/check_r200_dispatch.py "$p/bench.so" --r237
python scripts/test_r237.py "$p/bench.so"
python "$d/r188_deploy.py" "$out" "$p/bench.so" "$p/peak"
python "$d/r188_deploy.py" "$out" "$p/bench.so" "$p/peak" --r237-repeat
python scripts/check_r188.py "$out"
python scripts/r237_analysis.py "$out"
