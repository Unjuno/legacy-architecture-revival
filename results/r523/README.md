# R523 · Parallel survivor filtering

**PASS for the registered executor contrast.** [Plan](../../research/R523.md)
6b571eca · [code](../../scripts/mask_r523.hpp) 7d1abb3e ·
[raw](blocks.jsonl) · [summary](report.json) · [host](meta.json)

|Fields|Table / mask, independent|Shared upper half|
|---:|---:|---:|
|8|8.51|4.87|
|16|7.96 (6.50–9.17)|2.62|
|32|7.96 (7.43–9.53)|2.77|
|64|10.87 (8.97–11.76)|1.81|

Eight groups per rule. All three primary lower bounds exceed two.
The eight-field scalar table is a weak comparator. Against the
R520 vector tables, filtering gained 2.25× (2.01–2.87) for
independent candidates and 1.12× (1.08–1.36) under stress.
The 64-field stress interval is 1.47–2.03. These descriptive
results temper the much larger independent-input ratios.

At each priority field, generate a 64-bit mask directly from
contiguous candidates using AVX-512 bit tests. Intersect with
survivors only when a preferred candidate exists among them. The
survivors are exactly the candidates with maximal prefix. A
singleton wins immediately. At exhaustion choose the lowest set
bit to resolve ties. A uniform prefix delays elimination. Wider
values require more loads per field. No pre-transposed input or
compiled score table is supplied. No neural inference is timed.
These gains are hardware and layout specific.

Use [R522](../r522/README.md) format, with the mask arm appended
last at each width. Fresh seeds 52301–52331, same host, shared
peak median 2780 KiB. The independent archive audit checks 253952
winner indices. R524 returns to the mixed-size acquisition task.

    g++ -O3 -std=c++17 -mssse3 -mavx512f -mavx512bw -Wall -Wextra -Werror -DR523 scripts/r522.cpp -o /tmp/r523
    python -S scripts/r523.py /tmp/new523 /tmp/r523
    python -S scripts/audit_r523.py 523
