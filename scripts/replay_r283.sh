#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'unlink "$p/lib.so" && unlink "$p/ask.so" && unlink "$p/bench.so" && unlink "$p/peak.o" && unlink "$p/peak" && rmdir "$p"' EXIT
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r259.cpp" "$d/r240.cpp" -o "$p/lib.so"
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r275.cpp" -o "$p/ask.so"
python "$d/r283.py" "$out" "$p/lib.so" "$p/ask.so"
flags=(-O3 -Wall -Wextra -ffp-contract=off)
sources=("$d/r235.c" "$d/r187.c" "$d/dfa5.c")
cc "${flags[@]}" -shared -fPIC "$d/r248.c" "${sources[@]}" -o "$p/bench.so"
cc "${flags[@]}" -DMEASURE -c "$d/r248.c" -o "$p/peak.o"
cc "${flags[@]}" "$p/peak.o" "${sources[@]}" -o "$p/peak"
python scripts/test_r248.py "$p/bench.so"
for run in 0 1; do
    python "$d/r264.py" "$out" "$p/bench.so" "$p/peak" "$run"
done
python scripts/r249_analysis.py "$out" --r283
python scripts/r283_cost.py "$out" > "$out/cost.json"
python scripts/r283_share.py "$out" > "$out/share.json"
