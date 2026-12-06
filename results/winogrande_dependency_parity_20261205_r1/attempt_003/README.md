# R46 attempt 3

The train-only calculation failed on a stale variable name in the new occurrence counter (`raw` instead of `seq_spans`). The failure happened after parsing but before output serialization. No raw text, IDs, labels, dev/test payload or aggregate result was written. The counter reference is corrected in the runner; rerun the same preregistered audit.
