# INVALID · No decision

At 8dafd552 the sampler accepted a count argument but still allocated
512 orders. Each half contains 256 observations, while the report
divided by 512. Disregard all statistics and status fields here.
The raw records are retained for audit. R552 repeats the fixed
protocol and seeds with shape and per-half count checks. No tuning.
R551 requested 512 and was unaffected.
