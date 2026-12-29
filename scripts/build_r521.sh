#!/bin/bash
set -eu
dest=$1
mkdir -p "$dest"
flags=(-O3 -ffp-contract=off -mpopcnt -mssse3 -std=c++17 -Wall -Wextra -Werror -DR516 -DR521)
g++ "${flags[@]}" scripts/r510.cpp -o "$dest/scores"
g++ "${flags[@]}" scripts/r517.cpp -o "$dest/direct"
g++ "${flags[@]}" -DR519 -DR520 scripts/r517.cpp -o "$dest/table"
