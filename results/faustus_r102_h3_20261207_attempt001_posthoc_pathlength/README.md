# R102 post-hoc path-length diagnostic attempt 001

Status: **FAILED BEFORE ANALYSIS OUTPUT.** No model scores or diagnostic rows were written. This failed attempt is preserved and not reused.

The initial diagnostic runner loaded only fit-independent development files and then stopped before producing its report because it attempted to convert a gradient-tracking tensor to NumPy. No confirmation file was opened. The correction is in `scripts/analyze_r102_dev_path_length.py`; a rerun uses a new immutable attempt directory.

The failure does not alter R102's registered `NOT_RUN_CONFIRMATION / DEV_SCREEN_FAIL` decision or any gate.
