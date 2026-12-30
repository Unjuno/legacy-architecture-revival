# WiC sense-context attempt 001: fail-closed parser stop

**Status:** `NOT_RUN` (fit stopped before model fitting); official test members remain unopened.

The first train/dev parser implementation required exact equality between the target lemma and the indexed whitespace token. The runner stopped at train row 1 (`carry`, token `carries`). This exposed a flawed validation assumption, not a model result. A bounded audit of train/dev data found exact target spelling at the first indexed context in 5,399/5,428 train rows and 635/638 dev rows, but in the second context in 3,590/5,428 train rows and 388/638 dev rows. Example train row 1 indexes the surface token `carries` at zero-based token index 1 in `Sound carries well over water .`, consistent with the secondary GrainWiC description that indices are whitespace-token positions.

No test members were opened. No model was fit. The preregistration and parser have been amended to validate bounds and use the indexed surface token, including inflections. This failure is preserved; the corrected train/dev fit will run under the amended, committed protocol.

Attempt metadata: package SHA-256 `f1a2fb67d903c5b9b1180f1035d4228f7c0254e8f5f868d556235457046bd4b2`; resource inventory read only from ZIP central directory before this attempt. Run environment: Python 3.12.14, NumPy 2.3.5; PyTorch 2.6.0+cpu and Transformers 4.46.3 are installed but no model fit occurred.
