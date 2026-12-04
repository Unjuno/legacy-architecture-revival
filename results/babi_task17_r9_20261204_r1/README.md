# R9 Task 17 run r1 — invalid partial output

Status: **INVALID / NOT VERIFIED**. The run trained the three heads and wrote 300 fact rows and 4,800 query rows, but the runtime probe failed because it passed a structured fact tuple to the paraphrase helper. No runtime measurements or independent verification were produced. The partial outputs are retained without inference use.

Failure details: `runner_attempts.jsonl`. The run did not read the official Task 17 test member.
