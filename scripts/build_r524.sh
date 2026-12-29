#!/bin/bash
set -eu
dest=$1
mkdir -p "$dest"
flags=(-O3 -ffp-contract=off -mpopcnt -mssse3 -mavx512f -mavx512bw -std=c++17 -Wall -Wextra -Werror -DR516 -DR521)
if [[ ${2:-} == strata ]]; then flags+=(-DR525); fi
g++ "${flags[@]}" scripts/r510.cpp -o "$dest/scores"
g++ "${flags[@]}" -DR519 -DR520 scripts/r517.cpp -o "$dest/table"
g++ "${flags[@]}" -DR524 scripts/r517.cpp -o "$dest/mask"
