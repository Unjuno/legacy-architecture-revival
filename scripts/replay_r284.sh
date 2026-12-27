#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'unlink "$p/lib.so" && unlink "$p/bench.so" && unlink "$p/peak.o" && unlink "$p/peak" && rmdir "$p"' EXIT
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r259.cpp" "$d/r240.cpp" -o "$p/lib.so"
python "$d/r284.py" "$out" "$p/lib.so"
flags=(-O3 -Wall -Wextra -ffp-contract=off)
sources=("$d/r235.c" "$d/r187.c" "$d/dfa5.c")
cc "${flags[@]}" -shared -fPIC "$d/r248.c" "${sources[@]}" -o "$p/bench.so"
cc "${flags[@]}" -DMEASURE -c "$d/r248.c" -o "$p/peak.o"
cc "${flags[@]}" "$p/peak.o" "${sources[@]}" -o "$p/peak"
python scripts/test_r248.py "$p/bench.so"
for n in {40..48}; do
    python "$d/r264.py" "$out/$n" "$p/bench.so" "$p/peak" 0
done
for n in {48..40}; do
    python "$d/r264.py" "$out/$n" "$p/bench.so" "$p/peak" 1
done
for n in {40..48}; do
    python scripts/r249_analysis.py "$out/$n" --r284
done
python scripts/test_r284.py "$out" "$p/lib.so"
python scripts/r284_joint.py "$out" > "$out/joint.json"
