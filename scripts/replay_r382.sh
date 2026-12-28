#!/bin/bash
set -eu
out=${1:?fresh directory required}
test ! -e "$out"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
trap 'for f in "$p"/*; do if test -f "$f"; then unlink "$f"; fi; done; rmdir "$p"' EXIT
for a in F N P D; do
    flags=()
    if [[ "$a" == N || "$a" == D ]]; then flags+=(-DR315_NO_PANEL); fi
    if [[ "$a" == P || "$a" == D ]]; then flags+=(-DR382_PACKED); fi
    g++ -std=c++17 -O3 -mavx2 -mpopcnt "${flags[@]}" "$d/r381.cpp" -o "$p/$a"
done
python "$d/r382.py" "$out" "$p"
for a in F N P D; do
    flags=()
    if [[ "$a" == N || "$a" == D ]]; then flags+=(-DR315_NO_PANEL); fi
    if [[ "$a" == P || "$a" == D ]]; then flags+=(-DR382_PACKED); fi
    g++ -std=c++17 -O3 -mavx2 -mpopcnt "${flags[@]}" -I"$d" scripts/check_r382.cpp -o "$p/check$a"
done
python scripts/test_r382.py "$out" "$p" > "$out/audit.json"
python scripts/r382_analysis.py "$out" > "$out/summary.json"
