# R119 amendment 001

Attempt001 completed route computation but failed before writing metrics because summary aggregation read `elapsed_us_by_budget` from task scope instead of policy scope. This is an aggregation-path correction only; query policy, queries, labels, candidate filter, budget, endpoint and decision thresholds are unchanged. Attempt001's task data and failure log remain preserved. The corrected runner hash requires a separate attempt002 task file and output directory. No R119 metric was observed from attempt001.
