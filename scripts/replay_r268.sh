#!/bin/bash
set -eu
out=${1:?provide a fresh directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -rf "$p"' EXIT
mkdir "$out"
python "$d/r268.py" "$out"
flags=(-O3 -Wall -Wextra -ffp-contract=off)
sources=("$d/r235.c" "$d/r187.c" "$d/dfa5.c")
cc "${flags[@]}" -shared -fPIC "$d/r248.c" "${sources[@]}" -o "$p/bench.so"
cc "${flags[@]}" -DMEASURE -DPEAK_MODELS=128 -c "$d/r248.c" -o "$p/peak.o"
cc "${flags[@]}" "$p/peak.o" "${sources[@]}" -o "$p/peak"
python scripts/test_r248.py "$p/bench.so"
for phase in before after; do
    python "$d/r268.py" "$out/$phase" "$p/bench.so" "$p/peak" 0
done
for phase in after before; do
    python "$d/r268.py" "$out/$phase" "$p/bench.so" "$p/peak" 1
done
for phase in before after; do
    python scripts/r249_analysis.py "$out/$phase" --r268
done
python scripts/r268_changes.py "$out" > "$out/changes.json"
