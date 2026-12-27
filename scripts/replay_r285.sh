#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'unlink "$p/lib.so" && unlink "$p/bench.so" && unlink "$p/peak.o" && unlink "$p/peak" && rmdir "$p"' EXIT
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r259.cpp" "$d/r285.cpp" -o "$p/lib.so"
python "$d/r285.py" "$out" "$p/lib.so"
flags=(-O3 -Wall -Wextra -ffp-contract=off)
sources=("$d/r235.c" "$d/r187.c" "$d/dfa5.c")
cc "${flags[@]}" -shared -fPIC "$d/r248.c" "${sources[@]}" -o "$p/bench.so"
cc "${flags[@]}" -DMEASURE -DPEAK_MODELS=768 -c "$d/r248.c" -o "$p/peak.o"
cc "${flags[@]}" "$p/peak.o" "${sources[@]}" -o "$p/peak"
python scripts/test_r248.py "$p/bench.so"
for i in 0 1; do
    python "$d/r285.py" "$out" "$p/bench.so" "$p/peak" "$i"
done
python scripts/r249_analysis.py "$out" --r285
python scripts/test_r285.py "$out" "$p/lib.so"
python scripts/r285_cost.py "$out" > "$out/cost.json"
python scripts/r285_mix.py "$out" > "$out/mix.json"
