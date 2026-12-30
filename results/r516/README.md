# R516 · A smaller neural control

**PASS for exact choice preservation.** [Plan](../../research/R516.md)
dbe8a6ac · [runner](../../scripts/r516.py) 96ccbbc2 · [report](report.json)

For every fit the 353 parameters occupy 1412 bytes as binary32.
All 16632 dense rank entries match R511 (693 reachable feature
tuples × eight candidate counts × three fits). Hence ties and
argmax choices agree for any valid R511 graph under this arithmetic.
The 12288 R509 choices also match directly. Replaying each multiply
and add separately in NumPy gives the native score bins. This does
not imply parity for different compilers, fused operations, other
weights or additional sizes. No retraining or new accuracy evidence.

Each binary contains the input matrix, output weights, hidden bias
and output bias in that order. Each text file records integer score
bins in R511 feature order. JSON records zero-based question indices
in R509 graph order. Accuracy is exact uniform-subset winner
agreement per size. Same machine and Python stack as R517 with
NumPy 2.3.5. No timing gate. The R513 integer implementation is
larger than this control even without the coefficient allowance.

    g++ -O3 -ffp-contract=off -mpopcnt -std=c++17 -Wall -Wextra -Werror -DR516 scripts/r510.cpp -o /tmp/f516
    OPENBLAS_NUM_THREADS=1 python scripts/r516.py /tmp/new516 /tmp/f516
    cmp /tmp/new516/report.json results/r516/report.json
