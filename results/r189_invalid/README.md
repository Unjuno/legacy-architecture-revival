# Invalid R189 acquisition

The initial implementation generated 56 flips from the length of the R188 question list. The final eight calls raised IndexError inside ctypes, which ignored the Python exceptions. The process returned success but no rows are used for inference. Retained for provenance. Repeat with exactly 64 flips and explicit callback error propagation before scoring.
