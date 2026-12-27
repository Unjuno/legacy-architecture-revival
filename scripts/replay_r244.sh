#!/bin/bash
set -eu
out=${1:?provide an unused directory}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'rm -rf "$p"' EXIT
flags=(-O3 -Wall -Wextra -ffp-contract=off -DR199 -DR236 -DR238)
sources=("$d/r235.c" "$d/r187.c" "$d/dfa5.c")
cc "${flags[@]}" -shared -fPIC "$d/r188.c" "${sources[@]}" -o "$p/bench.so"
cc "${flags[@]}" -DMEASURE -c "$d/r188.c" -o "$p/peak.o"
cc "${flags[@]}" "$p/peak.o" "${sources[@]}" -o "$p/peak"
mkdir "$out"
python scripts/r244_inputs.py "$p"
for arm in stop tie probe; do
    python "$d/r188_deploy.py" "$out/$arm" "$p/bench.so" "$p/peak" --r244 "$p/$arm"
done
for arm in probe tie stop; do
    python "$d/r188_deploy.py" "$out/$arm" "$p/bench.so" "$p/peak" --r244-repeat "$p/$arm"
done
python scripts/test_r238.py "$p/bench.so"
for arm in stop tie probe; do
    python scripts/r237_analysis.py "$out/$arm" --r244 "$p/$arm"
done
python scripts/r244_limit.py "$out"
