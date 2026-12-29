#!/bin/bash
set -eu
mkdir -p "$1"
flags=(-O3 -ffp-contract=off -mpopcnt -mssse3 -mavx512f -mavx512bw -std=c++17 -Wall -Wextra -Werror)
g++ "${flags[@]}" scripts/test_r529.cpp -o "$1/test"
"$1/test"
flags+=(-DR516 -DR521 -DR524 -DR525)
g++ "${flags[@]}" scripts/r517.cpp -o "$1/mask"
g++ "${flags[@]}" -DR529 scripts/r517.cpp -o "$1/rows"
if [[ ${2:-} == delta ]]; then
    g++ "${flags[@]}" -DR529 -DR530 scripts/r517.cpp -o "$1/delta"
fi
