# R63 train feasibility attempt 002

Status: **FAIL_PREFLIGHT; no models fit.** This is a separate generator implementation/seed attempt; the prior failure remains unchanged. Data SHA-256: `c5691869fbdb635f9823eb87e859bc5d9e6d580de6d43af71f162be7f5ca3f72`; manifest SHA-256: `75a88b4a41e7b672515121eb3ff3ef650b47e811f7b44317ad488e310f70289c`.

The independent row replay matched all 12,000 rows and labels were balanced 6,000/6,000. But `derived_from` appears only as the inferred rule head, never as an observed fact. Other relation source/target directions are unbalanced at 16,000/4,000. These patterns confound relation type, position in the inference schema, and direction, making extraction quality uninterpretable. No model was trained; no dev/confirmation split was generated or accessed. Preserve as a failed train-only preflight.
