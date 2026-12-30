#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -rf "$p"' EXIT
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r225.cpp" "$d/r240.cpp" "$d/check247.cpp" -o "$p/lib.so"
cc -DR199 -DR236 -DR238 -O3 -shared -fPIC "$d/r188.c" "$d/r235.c" "$d/r187.c" "$d/dfa5.c" -o "$p/vote.so"
mkdir "$out"
python "$d/r240.py" "$out/tasks" "$p" --r249
python scripts/test_r239.py "$out/tasks" "$p/lib.so" --r249
python "$d/r249.py" "$out" "$p/lib.so"
flags=(-O3 -Wall -Wextra -ffp-contract=off)
sources=("$d/r235.c" "$d/r187.c" "$d/dfa5.c")
cc "${flags[@]}" -shared -fPIC "$d/r248.c" "${sources[@]}" -o "$p/bench.so"
cc "${flags[@]}" -DMEASURE -c "$d/r248.c" -o "$p/peak.o"
cc "${flags[@]}" "$p/peak.o" "${sources[@]}" -o "$p/peak"
python scripts/test_r248.py "$p/bench.so"
for run in 0 1; do
    python "$d/r249_deploy.py" "$out" "$p/bench.so" "$p/peak" "$run"
done
python scripts/r249_analysis.py "$out"
python scripts/r249_diagnostics.py "$out"
