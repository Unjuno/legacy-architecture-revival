#!/bin/bash
set -eu
mkdir -p "$1"
flags=(-std=c++17 -O3 -ffp-contract=off -Wall -Wextra -Werror -mavx512f -mavx512bw -mavx512vl -DBUCKET)
g++ "${flags[@]}" scripts/r539.cpp -o "$1/classical"
g++ "${flags[@]}" -DR545 scripts/r539.cpp -o "$1/table"
g++ "${flags[@]}" -DR545 -DLIVE545 scripts/r539.cpp -o "$1/live"
