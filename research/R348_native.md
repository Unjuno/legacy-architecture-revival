# R348 follow-up · Cost of exact weighted selection

Exploratory, after seeing R348 Python timings. H09 local. On H
traces, a native scorer using the existing prefix errors adds
under 10% to D mean local time for C (smoothed counts).
T. All 1536 H tasks, sorted prefix bank. For each row the weighted
loss is at least the 36-answer error count times the smallest
nonnegative question weight. Stop before this bound reaches or
exceeds the best completed loss, since later ties cannot win.
During scoring stop once accumulated loss reaches that incumbent.
Check every C and M winner against NumPy. One pinned core,
randomized method order, one replay each, include trace conversion
and table checks. No interim stop. Use D's recorded acquisition
and 128-query execution as a proxy common base. Report added cost
and its ratio to that base, not a fresh end-to-end benchmark.
D/U. 10000 block-stratified paired draws, seed 3481, 99% interval
on ratio of means. PASS upper below .10, FAIL lower above .10,
else UNCERTAIN. Invalid or degenerate results void inference.
C. Cross-run load drift, archived in-memory bank, early-stop hit
rate. Calibration and setup costs remain in the main report.
