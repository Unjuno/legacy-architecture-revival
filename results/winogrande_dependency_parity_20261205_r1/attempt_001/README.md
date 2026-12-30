# R46 attempt 1

Preserved aggregate-only output from the first parity run. It successfully reproduced R44's 7,241 eligible rows and 7,167/72/2 eligible path categories; R45-style totals were 6,783/369/89 within the same eligible rows. It exposed the metric mismatch.

The diagnostic field `eligible_rows` mistakenly incremented once per option, so it reported 14,482. This does not affect path categories or other comparisons, but makes the report schema misleading. The comparison also reported only boolean parity for span counts and did not break out occurrence totals. The script is corrected before the next run to count option occurrences and per-row eligibility accurately. The corrected run will be the current R46 aggregate profile; this attempt is retained as an implementation correction record.

Source boundary remained train JSONL only; no labels, dev/test payload, text or IDs were saved.
